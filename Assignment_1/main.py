import numpy as np
import scipy
from PIL import Image
import argparse

def circular_convolve(h, x):
    # Length of the input signals
    l = len(h)
    x_circular = np.concatenate((x[(-l+1):],x,x[:(l-1)]),axis=0)
    y_circular = np.convolve(x_circular, h, mode='valid')
    return y_circular

# Wavelets
h_wavelets = {
    'db2':np.array([1,1])/ np.sqrt(2),
    'db4': np.array([0.6830127, 1.1830127, 0.3169873, -0.1830127])/ np.sqrt(2),
    'db6':np.array([0.47046721, 1.14111692, 0.650365, -0.19093442, -0.12083221, 0.0498175])/ np.sqrt(2),
}
g_wavelets = {
    'db2':np.array([1,-1])/ np.sqrt(2),
    'db4': np.array([0.1830127, 0.3169873, -1.1830127, 0.6830127])/ np.sqrt(2),
    'db6': np.array([-0.0498175, -0.12083221, 0.19093442, 0.650365, -1.14111692, 0.47046721])/ np.sqrt(2),
}

# Reverse wavelet
def reverse_wavelet(w):
    # return np.concatenate((w[1:][::-1],w[:1]))
    return w[::-1]

# One-level Haar wavelet decomposition for 1D signal
def wavedec(x, wavelet = 'db2', conv = circular_convolve):     
    if len(x) % 2 == 1:         
        x = np.append(x, [0], axis = 0)
    n = len(x)
    h_rev = reverse_wavelet(h_wavelets[wavelet])
    g_rev = reverse_wavelet(g_wavelets[wavelet])
    c = np.zeros(n)     
    c[:int(len(x)/2)] = conv(h_rev,x)[1:(n):2]
    c[int(len(x)/2):] = conv(g_rev,x)[1:(n):2]
    return c

# One-level Haar wavelet reconstruction for 1D signal 
def waverec(c, wavelet = 'db2', conv = circular_convolve):
    tap = int(wavelet[-1])
    h = h_wavelets[wavelet]  
    g = g_wavelets[wavelet]
    n = len(c)
    d = np.zeros(n)
    d[0::2] = c[0:int(n/2)]
    # y = np.convolve(h,d,mode='full')
    y = conv(h,d)
    d[0::2] = c[int(n/2):]     
    # y = y + np.convolve(g,d,mode='full')
    y = y + conv(g,d)
    shift = tap-2
    y = y[shift:(n+shift)]
    return y

def wavedec_multilevel(x, wavelet = 'db2', conv = circular_convolve, level = 1):  
    coeffs = []
    current_signal = x.copy()
    for _ in range(level):
        if len(current_signal) % 2 == 1:
            current_signal = np.append(current_signal, [0])
        w = wavedec(current_signal, wavelet, conv)
        approx, detail = w[:(len(w)//2)], w[(len(w)//2):]
        coeffs.insert(0, detail)
        current_signal = approx
    coeffs.insert(0, current_signal)
    return coeffs

def waverec_multilevel(coeffs, wavelet = 'db2', conv = circular_convolve):
    approx = coeffs[0]
    for level in range(1,len(coeffs)):
        detail = coeffs[level]
        w = np.concatenate([approx, detail])
        approx = waverec(w, wavelet, conv)
    return approx

def dwt2d(im, lvl, tap):
    # Computing 2D discrete Haar wavelet transform of a given ndarray im.
    # Parameters: 
    #   im: ndarray.    An array representing image
    #   lvl: integer.   An integer representing the level of wavelet decomposition
    #   tap: integer.   An integer representing the tap of the wavelet filter
    #  Returns:
    #   out: ndarray.   An array representing  wavelet coefficients with lvl level. It has the same shape as im

    # ----
    # Insert your code here
    # ----
    coeffs = []
    current_image = np.array(im,dtype='float32').copy()
    wavelet = f'db{tap}'
    conv = circular_convolve
    for _ in range(lvl):
        # LL means columnwise L, rowwise L
        # HL means columnwise H, rowwise L
        # Apply 1D DWT to rows
        L_H = np.apply_along_axis(lambda x: wavedec(x, wavelet, conv), axis=1, arr=current_image)
        # Split row-transformed result into LL/LH
        LL_HL = (L_H[:, :current_image.shape[1] // 2])
        LH_HH = (L_H[:, current_image.shape[1] // 2:])
        
        # Apply 1D DWT to columns
        LL_HL = np.apply_along_axis(lambda x: wavedec(x, wavelet, conv), axis=0, arr=LL_HL)
        LH_HH = np.apply_along_axis(lambda x: wavedec(x, wavelet, conv), axis=0, arr=LH_HH)
        
        # Split LL into final LL, HL and HH into final HH, HL
        LL = LL_HL[:LL_HL.shape[0] // 2, :]
        HL = LL_HL[LL_HL.shape[0] // 2:, :]
        LH = LH_HH[:LH_HH.shape[0] // 2, :]
        HH = LH_HH[LH_HH.shape[0] // 2:, :]

        # Store coefficients
        coeffs.append((LH, HL, HH))
        current_image = LL  # Update for next level
    coeffs.append(LL)

    def assemble_dwt(coeffs):
        LL = coeffs[-1]
        for i in range(len(coeffs)-2, -1, -1):
            (LH, HL, HH) = coeffs[i]
            LL = np.vstack((np.hstack((LL, LH)), np.hstack((HL, HH))))
        return LL

    dwt2d_coef = assemble_dwt(coeffs)
    return dwt2d_coef
 
def idwt2d(im, lvl, tap):
    # Computing an image in the form of ndarray from the ndarray coef which represents its DWT coefficients.
    # Parameters: 
    #   coef: ndarray   An array representing 2D Haar wavelet coefficients
    #   lvl: integer.   An integer representing the level of wavelet decomposition
    #   tap: integer.   An integer representing the tap of the wavelet filter
    #  Returns:
    #   out: ndarray.   An array representing the image reconstructed from its  wavelet coefficients.

    # ----
    # Insert your code here
    # ----
    def dessemble_dwt(dwt2d_coef, level):
        coeffs = []
        img = dwt2d_coef
        for _ in range(level):
            half = img.shape[0] // 2
            LL = img[:half, :half]
            LH = img[:half, half:]
            HL = img[half:, :half]
            HH = img[half:, half:]
            coeffs.append((LH, HL, HH))
            img = LL
        coeffs.append(img)
        return coeffs
    coeffs = dessemble_dwt(im, lvl)
    wavelet = f'db{tap}'
    conv = circular_convolve
    current_image = coeffs[-1]  # Start with LL from last level
    for l in reversed(range(lvl)):
        LH, HL, HH = coeffs[l]
        # Reconstruct columns
        LL_HL = np.apply_along_axis(lambda x: waverec(x, wavelet, conv), axis=0, arr=np.vstack([current_image, HL]))
        LH_HH = np.apply_along_axis(lambda x: waverec(x, wavelet, conv), axis=0, arr=np.vstack([LH, HH]))

        # Reconstruct rows
        current_image = np.apply_along_axis(lambda x: waverec(x, wavelet, conv), axis=1, arr=np.hstack([LL_HL, LH_HH]))

    return np.array(current_image, dtype='uint8')


if __name__ == "__main__":
    # Code for testing.
    # Please modify the img_path to the path stored image and the level of wavelet decomposition.
    # Feel free to revise the codes for your convenience
    # If you have any question, please send email to e0983565@u.nus.edu for help
    # As the hw_1.pdf mentioned, you can also write the test codes on other .py file.

    parser = argparse.ArgumentParser(description="wavelet")
    parser.add_argument("--img_path",  type=str, default='./test.png',  help='The test image path')
    parser.add_argument("--level", type=int, default=2, help="The level of wavelet decomposition")
    parser.add_argument("--tap", type=int, default=2, help="The tap of the wavelet filter")
    parser.add_argument("--save_pth", type=str, default='./recovery.png', help="The save path of reconstructed image ")
    opt = parser.parse_args()

    img_path = opt.img_path # The test image path
    level = opt.level # The level of wavelet decomposition
    tap = opt.tap # The tap of the wavelet filter
    save_pth = opt.save_pth

    img = np.array(Image.open(img_path).convert('L'))
    haar2d_coef = dwt2d(img,level, tap)
    recovery =  Image.fromarray(idwt2d(haar2d_coef, level, tap), mode='L')
    recovery.save(save_pth)
    np.save('./haar2_coeff.npy', haar2d_coef)
    
    