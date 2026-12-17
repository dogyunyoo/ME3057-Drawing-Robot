"""Camera calibration.

HAND-HELD phone (no tripod): put ALL 4 tape marks in every photo, then
    python calibrate_camera.py data/photos --width_mm 240 --height_mm 120
and click the 4 marks on each photo once.

TRIPOD: one reference photo (camera must not move after).

Put 4 tape marks on the board around the drawing area and measure the
distance between them with a tape measure. Then:

    python calibrate_camera.py data/photos/CALIB.jpg --width_mm 600 --height_mm 300

Click the 4 marks in this order: top-left, top-right, bottom-right,
bottom-left. Press any key when done. Saves calib.json and a
top-down check image (calib_check.jpg) - straight lines should look straight.

No mouse? Pass the pixel coordinates directly:
    python calibrate_camera.py CALIB.jpg --width_mm 600 --height_mm 300 \
        --corners 412,300 3610,318 3590,1880 430,1860
"""
import argparse
import json

import cv2
import numpy as np

from common import warp_board, imread, imwrite


def click_corners(img):
    scale = 1200 / max(img.shape[:2])
    view = cv2.resize(img, None, fx=scale, fy=scale)
    pts = []
    names = ["top-left", "top-right", "bottom-right", "bottom-left"]

    def on_click(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN and len(pts) < 4:
            pts.append([x / scale, y / scale])
            cv2.circle(view, (x, y), 6, (0, 0, 255), -1)
            cv2.putText(view, names[len(pts) - 1], (x + 8, y - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            cv2.imshow("calibrate", view)

    cv2.imshow("calibrate", view)
    cv2.setMouseCallback("calibrate", on_click)
    print("Click: " + ", ".join(names) + " - then press any key")
    while len(pts) < 4:
        cv2.waitKey(50)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
    return pts


def calibrate_folder(folder, width_mm, height_mm, px_per_mm, redo=False):
    """Hand-held mode: click the 4 tape marks on EVERY photo in the folder.
    Saves <folder>/corners/<photo>.json; score_photos.py uses these per-photo
    corners automatically. Photos already clicked are skipped (use --redo)."""
    import glob, os
    cdir = os.path.join(folder, "corners")
    os.makedirs(cdir, exist_ok=True)
    files = sorted(glob.glob(os.path.join(folder, "*.jpg")) +
                   glob.glob(os.path.join(folder, "*.jpeg")) +
                   glob.glob(os.path.join(folder, "*.png")))
    for path in files:
        stem = os.path.splitext(os.path.basename(path))[0]
        out = os.path.join(cdir, stem + ".json")
        if os.path.exists(out) and not redo:
            continue
        img = imread(path)
        if img is None:
            print(f"  !! cannot read {path}")
            continue
        print(f"\n{stem}:")
        corners = click_corners(img)
        calib = {"reference_photo": path, "corners_px": corners,
                 "width_mm": width_mm, "height_mm": height_mm,
                 "px_per_mm": px_per_mm, "image_size": [img.shape[1], img.shape[0]]}
        with open(out, "w") as f:
            json.dump(calib, f, indent=2)
        imwrite(os.path.join(cdir, stem + "_check.jpg"), warp_board(img, calib))
        print(f"  saved {out}")
    # also write a default calib.json so score_photos.py has the sizes
    with open("calib.json", "w") as f:
        json.dump({"corners_px": [[0, 0], [1, 0], [1, 1], [0, 1]], "width_mm": width_mm,
                   "height_mm": height_mm, "px_per_mm": px_per_mm,
                   "per_photo": True}, f, indent=2)
    print("Done. Check corners/*_check.jpg - the board should look flat and square.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("photo", help="CALIB.jpg (tripod) or the photos FOLDER (hand-held)")
    ap.add_argument("--width_mm", type=float, required=True, help="distance TL->TR marks")
    ap.add_argument("--height_mm", type=float, required=True, help="distance TL->BL marks")
    ap.add_argument("--px_per_mm", type=float, default=4.0)
    ap.add_argument("--corners", nargs=4, help="x,y x,y x,y x,y (TL TR BR BL)")
    ap.add_argument("--out", default="calib.json")
    ap.add_argument("--redo", action="store_true", help="hand-held: re-click all photos")
    args = ap.parse_args()

    import os
    if os.path.isdir(args.photo):
        calibrate_folder(args.photo, args.width_mm, args.height_mm, args.px_per_mm, args.redo)
        raise SystemExit

    img = imread(args.photo)
    if img is None:
        raise SystemExit(f"Cannot read {args.photo}")
    if args.corners:
        corners = [[float(v) for v in c.split(",")] for c in args.corners]
    else:
        corners = click_corners(img)

    calib = {"reference_photo": args.photo, "corners_px": corners,
             "width_mm": args.width_mm, "height_mm": args.height_mm,
             "px_per_mm": args.px_per_mm, "image_size": [img.shape[1], img.shape[0]]}
    with open(args.out, "w") as f:
        json.dump(calib, f, indent=2)
    imwrite("calib_check.jpg", warp_board(img, calib))
    print(f"Saved {args.out} and calib_check.jpg")
