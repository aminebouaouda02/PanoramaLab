from pathlib import Path
from time import perf_counter
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent
SAMPLES = [ROOT / "samples" / f"a{i}.png" for i in range(1, 4)]


def read(path):
    img = cv.imdecode(np.fromfile(path, np.uint8), cv.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Cannot read {Path(path).name}")
    scale = min(1, 1400 / max(img.shape[:2]))
    return cv.resize(img, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)


def stitch(images):
    start = perf_counter()
    if not 2 <= len(images) <= 8:
        raise ValueError("Choose 2 to 8 overlapping photos in sequence.")
    sift = cv.SIFT_create(nfeatures=3500)
    features = [sift.detectAndCompute(cv.cvtColor(im, cv.COLOR_BGR2GRAY), None)
                for im in images]
    transforms = [np.eye(3)]
    views = {}
    counts = []
    for i in range(1, len(images)):
        ka, da = features[i-1]
        kb, db = features[i]
        error = f"Photos {i} and {i+1} need more overlap or detail."
        if min(len(ka), len(kb)) < 8:
            raise ValueError(error)
        pairs = cv.BFMatcher().knnMatch(db, da, k=2)
        good = [a for a, b in pairs if a.distance < .75*b.distance]
        if len(good) < 8:
            raise ValueError(error)
        src = np.float32([kb[m.queryIdx].pt for m in good])
        dst = np.float32([ka[m.trainIdx].pt for m in good])
        H, mask = cv.findHomography(src, dst, cv.RANSAC, 4)
        if H is None or mask.sum() < max(8, .25*len(good)):
            raise ValueError(error)
        transforms.append(transforms[-1] @ H)
        counts.append((len(good), int(mask.sum())))
        if i == 1:
            views["Keypoints"] = cv.drawKeypoints(images[0], ka, None, (90,230,255))
            for name, flags in [("Matches", None), ("Inliers", mask.ravel().tolist())]:
                views[name] = cv.drawMatches(images[i], kb, images[i-1], ka, good,
                    None, matchesMask=flags, flags=2, matchColor=(155,240,70))

    center = np.linalg.inv(transforms[len(images)//2])
    transforms = [center @ h for h in transforms]
    corners = []
    for im, H in zip(images, transforms):
        h, w = im.shape[:2]
        pts = np.array([[0,0,1],[w,0,1],[w,h,1],[0,h,1]]) @ H.T
        if pts[:,2].min() <= 0 <= pts[:,2].max():
            raise ValueError("Unstable alignment. Try a narrower view.")
        corners.extend(pts[:,:2] / pts[:,2:])
    left, top = np.floor(np.min(corners, axis=0))
    width, height = map(int, np.ceil(np.max(corners, axis=0)) - [left, top])
    if width*height > 12000000 or max(width,height) > 20000:
        raise ValueError("Panorama too large. Try fewer images.")
    shift = np.array([[1,0,-left],[0,1,-top],[0,0,1]])
    total = np.zeros((height,width,3), np.float32)
    weights = np.zeros((height,width), np.float32)
    for i, (im, H) in enumerate(zip(images, transforms)):
        warp = cv.warpPerspective(im, shift @ H, (width,height))
        valid = cv.warpPerspective(np.ones(im.shape[:2], np.uint8), shift @ H,
                                   (width,height), flags=cv.INTER_NEAREST)
        weight = cv.distanceTransform(np.pad(valid, 1), cv.DIST_L2, 3)[1:-1,1:-1]
        total += warp * weight[:,:,None]
        weights += weight
        if i == 0:
            views["Warp"] = warp
    total /= np.maximum(weights[:,:,None], 1e-6)
    full = total.clip(0,255).astype(np.uint8)
    views["Full blend"] = full
    # Shrink the edge with the largest fraction of uncovered pixels.
    y, x, b, r = 0, 0, height, width
    while b-y > 2 and r-x > 2:
        area = weights[y:b,x:r]
        gaps = [np.mean(edge == 0) for edge in (area[0], area[-1], area[:,0], area[:,-1])]
        if not max(gaps):
            break
        edge = np.argmax(gaps)
        y += int(edge == 0)
        b -= int(edge == 1)
        x += int(edge == 2)
        r -= int(edge == 3)
    views["Panorama"] = full[y:b,x:r]
    matches, inliers = np.sum(counts, axis=0)
    return views, f"{matches} matches    /    {inliers} inliers    /    {perf_counter()-start:.2f} s"


if __name__ == "__main__":
    views, stats = stitch(list(map(read, SAMPLES)))
    print(stats, views["Panorama"].shape)
    (ROOT / "results").mkdir(exist_ok=True)
    for name in ("Panorama", "Full blend"):
        cv.imwrite(str(ROOT / "results" / (name + ".jpg")), views[name])
