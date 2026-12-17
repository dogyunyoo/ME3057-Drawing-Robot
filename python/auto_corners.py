"""Find the 4 inner corners of the blue tape frame automatically.

Used for the 12 main-test photos (taken by hand, so every photo needs its
own corners). Writes data/photos/corners/<photo>.json in the format that
score_photos.py reads. Check corners/<photo>_check.jpg afterwards.

    python auto_corners.py data/photos --width_mm 273 --height_mm 193.5

If a photo fails (tape cut off, odd lighting), click its corners instead:
    python calibrate_camera.py data/photos --width_mm 273 --height_mm 193.5
"""
import argparse, glob, json, os
import cv2
import numpy as np
from common import imread, imwrite, warp_board


def inner_corners(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    blue = cv2.inRange(hsv, (95, 80, 40), (135, 255, 255))
    blue = cv2.morphologyEx(blue, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, _, _ = cv2.connectedComponentsWithStats(255 - blue)
    h, w = blue.shape
    region = (lab == lab[h // 2, w // 2]).astype(np.uint8) * 255   # white area inside the tape
    cnts, _ = cv2.findContours(region, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnt = max(cnts, key=cv2.contourArea)
    ap = cv2.approxPolyDP(cnt, 0.02 * cv2.arcLength(cnt, True), True).reshape(-1, 2)
    s, d = ap.sum(1), np.diff(ap, axis=1).ravel()
    return [ap[s.argmin()], ap[d.argmin()], ap[s.argmax()], ap[d.argmax()]]   # TL TR BR BL


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--width_mm", type=float, required=True)
    ap.add_argument("--height_mm", type=float, required=True)
    ap.add_argument("--px_per_mm", type=float, default=4.0)
    a = ap.parse_args()
    cdir = os.path.join(a.folder, "corners"); os.makedirs(cdir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(a.folder, "*.jpg"))):
        stem = os.path.splitext(os.path.basename(path))[0]
        img = imread(path)
        try:
            c = [[float(x), float(y)] for x, y in inner_corners(img)]
        except Exception as e:
            print(f"  !! {stem}: {e}"); continue
        calib = {"reference_photo": path, "corners_px": c, "width_mm": a.width_mm,
                 "height_mm": a.height_mm, "px_per_mm": a.px_per_mm}
        json.dump(calib, open(os.path.join(cdir, stem + ".json"), "w"), indent=2)
        imwrite(os.path.join(cdir, stem + "_check.jpg"), warp_board(img, calib))
        print(f"  {stem}: {c}")
