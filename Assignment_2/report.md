# DSA5203 Assignment 2
Junshi Wang, A0297351X

## Introduction
• Introduce Image Rectification
Image rectification is the process of correcting perspective distortions in an image caused by an affine transformation, often due to viewpoint changes. It is widely used in document scanning, digital photography, and computer vision applications to align objects with known geometric structures. The goal is to transform a skewed or tilted image into a front-facing, properly aligned version where rectangular objects appear with straight edges, either horizontally or vertically.
• Define the goal and task  
In this project, I implemented an image rectification algorithm. This algorithm is mainly designed and applicable for an image with one prodominant object of rectangular boundary. The background of this image is monochrome (only one color). This is a simplified task of the general rectification problem.

## Methodology
1. General idea
I adopt the first approach proposed in the assignment description. And the image rectification process consists of the following key steps:
    - Edge Detection – Extract edges from the image with canny edge detector.
    - Contour Detection – Identify and process object boundaries based on the detected edges.
    - Filter Out Quadrilateral – Approximate contours and select a four-point shape that reflects object of interest as accurate as possible.
    - Homography Estimation and Warping – Compute the transformation and warp the image.

2. Edge Detection
The first step is to detect all the existing edges. To start, convert the image to grayscale since color information is not needed for canny edge detector. Then apply Gaussian filter or other low pass filter. The purpose is to smooth the edges. To identify a large rectangular object, we don't need too much details. And some small scale details may actually affect edge detection (For instance, lines become detached). Finally, the Canny edge detection algorithm is applied to identify strong edges within the image, helping isolate meaningful object boundaries.	
3. Contour Detection and Selection
With the edges identified, the next step is to extract closed contours that could correspond to objects of interest. Since raw edge detection can produce fragmented contours, morphological closing is applied first to connect broken edges, expand the shape and ensure that contours are continuous. This will produce better performance than directly applying findContours, especially when the thickness of object may lead to difficulty in correctly identifying a quadrilateral contour. 

4. Filter out Quadrilateral
Among the detected contours, the goal is to identify a four-sided polygon, which represents the desired quadrilateral. The Douglas-Peucker approximation algorithm is used to simplify contours and retain only essential points. If a contour is found with exactly four vertices, it is classified as a quadrilateral. To ensure accuracy, the largest quadrilateral by area is selected as the primary object of interest (otherwise we will wrongly select the frame of painting). Once identified, the quadrilateral's corner points must be arranged in a consistent order to facilitate transformation. The points are reordered based on spatial relationships, ensuring a counter-clockwise order.

5. Homography Estimation and Warping
With a well-defined quadrilateral, a perspective transformation is applied to warp it into a rectified, front-facing view. The target dimensions for the rectified output are determined by calculating the maximum width and height of the quadrilateral. The source quadrilateral is then mapped to a destination rectangle centered on the new canvas (same size as original one) using a homography matrix, which ensures that the transformation accurately preserves geometric proportions. The final rectified image is produced through a perspective warp operation, yielding a properly aligned version of the object.

## Implementation Tricks
1. Edge Threshold Tuning: In canny edge detection, we need to pick suitable lower and upper threshold. The pixels with gradient intensity below the lower threshold will be discarded and that surpass upper threshold will be identified as strong edge. The edges are finalized by connect normal edges to strong edges. If we decrease lower threshold, there will be less noise. If we increase higher threshold, less edges will be detected. I have chosen (50, 150), and through experiment, the performance of algorithm is not very sensitive to this paramter. 
2. Contour Selection Improvements: Dilation and Erosion. I tried this because it seems when the object has slightly irregular contour, for intance, a thick book, it is hard to approximate it with quadrilateral. Dilation and erosion can help with shape enhancement, and contour detection. This has made my algorithm more robust.
3. Contour approximation tuning: The final step in contour approximation is to approximate the contour with a quadrilateral. We need to choose a reasonable eplison, the hyperparameter determing how much difference is allowed in the approximation. Epsilon is often chosen as a percentage of arc length. The larger epsilon, the less details we can capture. As a rule of thumb, it is suggested to be between 0.02 and 0.05. For smaller epsilon, the algorithm sometimes fails to detect a quadrilateral and gives instead a more irregular shape. Therefore I have chosen 0.05 * arcLength to be the epsilon.

## Performance Evaluation
Here I present the output of two test images. They are both rectified very well.

<div style="display: flex; justify-content: space-around;">
  <div>
    <h4>Result_test1</h4>
    <img src="assets/Result_test1.jpg" width="300">
  </div>
  <div>
    <h4>Result_test2</h4>
    <img src="assets/Result_test2.jpg" width="300">
  </div>
</div>


I have also experimented this algorithm on out of sample images downloaded from online or taken by myself. It seems that the algorithm works very well on single rectangular object under monochrome background, as shown below. 
<div style="display: flex; justify-content: space-around;">
  <div>
    <h4>Test Image 3</h4>
    <img src="assets/test4.jpg" width="300">
  </div>

  <div>
    <h4>Result of test3</h4>
    <img src="assets/Result_test4.jpg" width="300">
  </div>
</div>



However, its accuracy will drop when encountering a much more complicated shape like in test image 4, where the thickness of book will make contour detection hard.

<div style="display: flex; justify-content: space-around;">
  <div>
    <h4>Test Image 4</h4>
    <img src="assets/test5.jpg" width="300">
  </div>
  <div>
    <h4>Result of test4</h4>
    <img src="assets/Result_test5.jpg" width="300">
  </div>
</div>

Note how the corners on different surface of the book was mismatched and detected as a complete contour. This is not the case for test image 3 where there is much less confusion.

<div style="display: flex; justify-content: space-around;">
  <div>
    <h4>Contour Plot of Test Image 3</h4>
    <img src="assets/17436924323841.jpg" width="300">
  </div>
  <div>
    <h4>Contour Plot of Test Image 4</h4>
    <img src="assets/17436923933096.jpg" width="300">
  </div>
</div>



## Conclusion
To summarize, I have implemented the image rectification algorithm. The algorithm is based on the idea of edge detection, contour identification and homography transformation. This algorithm can be applied to any image that satisfies the following requirement. It has a predominant object with rectangular shape with monochrome background (so as for the contour detection to work smoothly).

Future direction of the project may involve its extension to complex scenarios. Of course, this algorithm can still be applied on more complex use case with some modification, such as adjusting the parameter for contour approximation. But more advanced techniques are required to solve these problem with higher accuracy.