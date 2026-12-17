"""Score every photo in a folder with the fixed model.

    python score_photos.py --photos data/photos --calib calib.json \
                           --model model/mnist_cnn_v1.pt --out results

Photo names (set by runExperiment.m / the human session):
    R08_T2.jpg       robot, radius 8 mm, block 2
    R08_T2_A2.jpg    robot, re-run (attempt 2)
    H_Dogyun_1.jpg   human writer "Dogyun", sample 1
Digits must be laid out 0-4 on the top row and 5-9 on the bottom row.

Outputs in --out:
    results_digits.csv   one row per digit (pred, correct, p_true, ...)
    scoring_errors.csv   photos that could not be split into 10 digits
    debug/<photo>.jpg    top-down view with boxes, prediction and p_true,
                         plus the 28x28 images the model actually saw
"""
import argparse
import glob
import json
import os
import re

import cv2
import numpy as np
import pandas as pd

from common import load_model, normalize_digit, predict, warp_board, ink_mask, find_digits, imread, imwrite

ROBOT = re.compile(r"^R(\d+)_T(\d+)(?:_A(\d+))?$")
HUMAN = re.compile(r"^H_([A-Za-z0-9]+)_(\d+)$")


def parse_name(stem):
    m = ROBOT.match(stem)
    if m:
        return {"source": "robot", "radius_mm": int(m.group(1)), "block": int(m.group(2)),
                "attempt": int(m.group(3) or 1),
                "trialID": f"R{int(m.group(1)):02d}_T{int(m.group(2))}", "writer": ""}
    m = HUMAN.match(stem)
    if m:
        return {"source": "human", "radius_mm": np.nan, "block": np.nan, "attempt": 1,
                "trialID": "", "writer": m.group(1)}
    return None


def debug_image(board, stats, digits28, probs, labels):
    vis = board.copy()
    for st, p, d in zip(stats, probs, labels):
        x, y, w, h = st[0], st[1], st[2], st[3]
        pred = int(p.argmax())
        ok = pred == d
        color = (0, 160, 0) if ok else (0, 0, 255)
        cv2.rectangle(vis, (x, y), (x + w, y + h), color, 2)
        cv2.putText(vis, f"{d}->{pred} {p[d]:.2f}", (x, max(15, y - 6)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    strip = np.hstack([cv2.resize((im * 255).astype(np.uint8), (84, 84),
                                  interpolation=cv2.INTER_NEAREST) for im in digits28])
    strip = cv2.cvtColor(strip, cv2.COLOR_GRAY2BGR)
    if strip.shape[1] != vis.shape[1]:
        strip = cv2.resize(strip, (vis.shape[1], int(84 * vis.shape[1] / strip.shape[1])))
    return np.vstack([vis, strip])


def score_folder(photos_dir, calib, model, out_dir):
    os.makedirs(os.path.join(out_dir, "debug"), exist_ok=True)
    rows, errors = [], []
    files = sorted(glob.glob(os.path.join(photos_dir, "*.jpg")) +
                   glob.glob(os.path.join(photos_dir, "*.jpeg")) +
                   glob.glob(os.path.join(photos_dir, "*.png")))
    for path in files:
        stem = os.path.splitext(os.path.basename(path))[0]
        info = parse_name(stem)
        if info is None:
            continue                                   # CALIB.jpg etc.
        img = imread(path)
        if img is None:
            errors.append({"photo": stem, "reason": "unreadable file"})
            continue
        cfile = os.path.join(photos_dir, "corners", stem + ".json")
        if os.path.exists(cfile):                      # hand-held: per-photo corners
            with open(cfile) as f:
                board = warp_board(img, json.load(f))
        elif calib.get("per_photo"):
            errors.append({"photo": stem, "reason": "no corners clicked - run calibrate_camera.py on the folder"})
            print(f"  !! {stem}: no corners clicked yet")
            continue
        else:
            board = warp_board(img, calib)
        mask = ink_mask(board)
        try:
            masks, stats = find_digits(mask)
        except ValueError as e:
            errors.append({"photo": stem, "reason": str(e)})
            imwrite(os.path.join(out_dir, "debug", stem + "_FAILED.jpg"),
                        np.hstack([board, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)]))
            print(f"  !! {stem}: {e}")
            continue

        digits28 = np.stack([normalize_digit(m) for m in masks])
        probs = predict(model, digits28)
        labels = list(range(10))
        for d, p in zip(labels, probs):
            order = np.argsort(p)[::-1]
            rows.append({"photo": stem, **info, "digit": d, "pred": int(order[0]),
                         "correct": int(order[0] == d), "p_true": float(p[d]),
                         "p_max": float(p[order[0]]), "second_pred": int(order[1]),
                         "margin": float(p[order[0]] - p[order[1]])})
        imwrite(os.path.join(out_dir, "debug", stem + ".jpg"),
                    debug_image(board, stats, digits28, probs, labels))
        acc = np.mean([r["correct"] for r in rows[-10:]])
        print(f"  {stem}: accuracy {acc:.0%}, mean p_true {np.mean(probs[range(10), labels]):.3f}")

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out_dir, "results_digits.csv"), index=False)
    pd.DataFrame(errors, columns=["photo", "reason"]).to_csv(
        os.path.join(out_dir, "scoring_errors.csv"), index=False)
    print(f"Scored {df['photo'].nunique() if len(df) else 0} photos, "
          f"{len(errors)} failed -> {out_dir}/")
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--photos", default="data/photos")
    ap.add_argument("--calib", default="calib.json")
    ap.add_argument("--model", default="model/mnist_cnn_v1.pt")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    with open(args.calib) as f:
        calib = json.load(f)
    score_folder(args.photos, calib, load_model(args.model), args.out)
