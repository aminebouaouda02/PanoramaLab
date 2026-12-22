# PanoramaLab

PanoramaLab combines overlapping photographs into a panorama and lets you inspect how OpenCV aligns them. This example uses three views of a cathedral interior.

![PanoramaLab showing the three inputs and cropped panorama](screenshots/panorama.png)

## Run on Windows

1. Extract the ZIP. Install Python 3.11 with the Python launcher if needed.
2. To reproduce the example, double-click **DownloadDemo.cmd** once. This downloads three source photos from OpenCV Extra. Skip this step to use your own photos.
3. Double-click **Start.cmd**. The first launch needs internet access to install dependencies.
4. Use the loaded demo or click **Open photos**. Click **Stitch**, inspect the tabs and select **Save panorama** to export a PNG or JPEG.

Open photos accepts 2–8 overlapping JPG or PNG files. Number files 01, 02, 03 in shooting order because selection is sorted by filename. Rotate from one position with roughly 40% overlap. Avoid moving subjects and extreme changes in viewpoint.

## How it works

Each input is resized to at most 1400 pixels on its longest edge. SIFT extracts features. A nearest-neighbor ratio test filters ambiguous matches. RANSAC estimates a homography for each adjacent pair. The transforms map all photos into the middle image's coordinate system. Distance-weighted feather blending softens seams. An automatic crop trims uncovered edges and can remove useful content.

Keypoints and Warp show the first image. Matches and Inliers show the first pair. Statistics cover all adjacent pairs. Full blend shows the uncropped mosaic. Wide fields of view and nearby objects can cause distortion or ghosting.

## Results

Across the two adjacent photo pairs, RANSAC retained **1,962 of 2,156 matches (91.0%)**. This measures geometric agreement between matches. The first pair is shown below. Click any screenshot to inspect it at full size.

| SIFT keypoints on the first photo | Candidate matches after the ratio test |
| --- | --- |
| ![Yellow circles marking distinctive details](screenshots/keypoints.png) | ![Green lines connecting candidate matches](screenshots/matches.png) |
| **Inliers retained by RANSAC** | **First photo warped into the shared frame** |
| ![Geometrically consistent matches](screenshots/inliers.png) | ![Warped image with uncovered canvas](screenshots/warp.png) |

### Before and after cropping

The full blend preserves the outer arches. The crop removes the black edges and some detail near the margins.

| Full blend | [Exported panorama, 932 × 767](screenshots/result.png) |
| --- | --- |
| ![Uncropped mosaic](screenshots/full-blend.png) | ![Final cropped cathedral panorama](screenshots/result.png) |

## Demo sources

Local test images from [OpenCV Extra stitching test data](https://github.com/opencv/opencv_extra/tree/4.x/testdata/stitching). For a fresh checkout, download [a1.png](https://raw.githubusercontent.com/opencv/opencv_extra/4.x/testdata/stitching/a1.png), [a2.png](https://raw.githubusercontent.com/opencv/opencv_extra/4.x/testdata/stitching/a2.png) and [a3.png](https://raw.githubusercontent.com/opencv/opencv_extra/4.x/testdata/stitching/a3.png) into samples/. Photo redistribution rights have not been verified. Samples and generated results are excluded from Git.

Run `.\.venv\Scripts\python.exe stitching.py` to regenerate the two JPEG previews in results/ without the GUI.
