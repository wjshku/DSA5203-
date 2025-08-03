import numpy as np
import cv2

def imrect(img):
# Perform Image rectification on an 3D array im.
# Parameters: im1: numpy.ndarray, an array with H*W*C representing image.(H,W is the image size and C is the channel)
# Returns: out: numpy.ndarray, rectified image。
    img = np.uint8(img*255) # Convert back to use cv2.cvtColor

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian Blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Apply Canny edge detection
    edges = cv2.Canny(blurred, 50, 150)

    # Apply morphological closing (dilation → erosion) to close gaps
    kernel = np.ones((5, 5), np.uint8)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
    
    # Find contours
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Find the largest quadrilateral
    largest_quad = None
    for cnt in contours:
        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.04 * peri, True)
        if len(approx) == 4:
            if largest_quad is None or cv2.contourArea(approx) > cv2.contourArea(largest_quad):
                largest_quad = approx
    
    if largest_quad is None:
        return None
    
    # Order points consistently
    def order_points(pts):
        rect = np.zeros((4, 2), dtype="float32")
        # s = pts.sum(axis=1)
        # rect[0] = pts[np.argmin(s)]  # top-left
        # rect[2] = pts[np.argmax(s)]  # bottom-right
        # diff = np.diff(pts, axis=1)
        # rect[1] = pts[np.argmin(diff)]  # top-right
        # rect[3] = pts[np.argmax(diff)]  # bottom-left
        rect[0] = pts[0]            # top-left
        rect[3] = pts[1]            # bottom-left
        rect[2] = pts[2]            # bottom-right
        rect[1] = pts[3]            # top-right
        return rect
    
    src_pts = order_points(largest_quad.reshape(4, 2))
    
    # Calculate destination rectangle dimensions
    (tl, tr, br, bl) = src_pts
    widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    maxWidth = max(int(widthA), int(widthB))
    
    heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    maxHeight = max(int(heightA), int(heightB))
    
    output_width, output_height = img.shape[1], img.shape[0]
    center_x, center_y = output_width // 2, output_height // 2

    # Destination points with centering
    dst_pts = np.array([
        [center_x - maxWidth//2, center_y - maxHeight//2],  # top-left
        [center_x + maxWidth//2, center_y - maxHeight//2],  # top-right
        [center_x + maxWidth//2, center_y + maxHeight//2],  # bottom-right
        [center_x - maxWidth//2, center_y + maxHeight//2]   # bottom-left
    ], dtype="float32")
    
    # Compute perspective transform and apply it
    M = cv2.getPerspectiveTransform(src_pts, dst_pts)
    out = cv2.warpPerspective(img, M, (output_width, output_height))
    return (out/255)
 

if __name__ == "__main__":

    # This is the code for generating the rectified output
    # If you have any question about code, please send email to e0444157@u.nus.edu
    # fell free to modify any part of this code for convenience.
    img_names = ['./data/test1.jpg', './data/test2.jpg']
    for name in img_names:
        image = np.array(cv2.imread(name, -1), dtype=np.float32)/255.
        # image = cv2.imread(name, -1)
        rectificated = imrect(image)
        if rectificated is not None:
            print(f'Image: {name} rectified')
            cv2.imwrite('./data/Result_'+name[7:],np.uint8(np.clip(np.around(rectificated*255,decimals=0),0,255)))
        else:
            print(f'Image: {name} Failed')