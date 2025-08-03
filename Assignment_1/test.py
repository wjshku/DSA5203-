from main import *


if __name__ == "__main__":
    # Code for testing.
    # Please modify the img_path to the path stored image and the level of wavelet decomposition.
    # Feel free to revise the codes for your convenience
    # If you have any question, please send email to e0983565@u.nus.edu for help
    # As the hw_1.pdf mentioned, you can also write the test codes on other .py file.

    parser = argparse.ArgumentParser(description="wavelet")
    parser.add_argument("--img_path",  type=str, default='./test.png',  help='The test image path')
    parser.add_argument("--level", type=int, default=4, help="The level of wavelet decomposition")
    parser.add_argument("--tap", type=int, default=2, help="The tap of the wavelet filter")
    parser.add_argument("--save_pth", type=str, default='./recovery.png', help="The save path of reconstructed image ")
    opt = parser.parse_args()

    img_path = opt.img_path # The test image path
    level = opt.level # The level of wavelet decomposition
    tap = opt.tap # The tap of the wavelet filter
    save_pth = opt.save_pth

    img = np.array(Image.open(img_path).convert('L'))
    dwt2d_coef = dwt2d(img,level, tap)
    np.save('./dwt2d_coeff.npy', dwt2d_coef)
    norm_coef = dwt2d_coef.clip(-200,600)
    norm_coef = (norm_coef - (norm_coef).min())/(norm_coef.max() - (norm_coef).min()) * 255
    norm_coef = Image.fromarray(np.array(norm_coef, dtype='uint8'), mode='L')
    norm_coef.save('./dwt2d.png')
    recovery = idwt2d(dwt2d_coef, level, tap)
    recovery = Image.fromarray(recovery, mode='L')
    recovery.save(save_pth)
    