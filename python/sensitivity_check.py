"""Calibrate the AI metric BEFORE trusting it (no robot needed).

Takes MNIST test digits, makes them more and more angular on purpose
(polygon simplification = a stand-in for a larger radius), and checks that
accuracy and p_true go DOWN as the damage goes UP. If they stay flat, the
metric is too insensitive to judge the robot.

    python sensitivity_check.py --model model/mnist_cnn_v1.pt --n 1000

Outputs: results/sensitivity.csv, results/sensitivity.png,
         results/sensitivity_examples.png (what each level looks like)
"""
import argparse
import os

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from torchvision import datasets

from common import load_model, normalize_digit, predict

LEVELS = [0.0, 0.01, 0.02, 0.04, 0.06, 0.08, 0.10]   # epsilon as fraction of digit size


def simplify(img28, eps_frac, up=10):
    """Replace each outline by a polygon with tolerance eps_frac * size."""
    big = cv2.resize(img28, None, fx=up, fy=up, interpolation=cv2.INTER_LINEAR)
    mask = (big > 76).astype(np.uint8) * 255
    if eps_frac == 0:
        return mask
    contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = np.zeros_like(mask)
    if hier is None:
        return out
    eps = eps_frac * max(mask.shape)
    approx = [cv2.approxPolyDP(c, eps, True) for c in contours]
    for c, h in zip(approx, hier[0]):            # outer shapes first
        if h[3] == -1:
            cv2.drawContours(out, [c], -1, 255, thickness=cv2.FILLED)
    for c, h in zip(approx, hier[0]):            # then cut the holes (0, 4, 6, 8, 9)
        if h[3] != -1:
            cv2.drawContours(out, [c], -1, 0, thickness=cv2.FILLED)
    return out


def run(model, images, labels, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rows, examples = [], []
    for lev in LEVELS:
        masks = [simplify(im, lev) for im in images]
        x = np.stack([normalize_digit(m) for m in masks])
        p = predict(model, x)
        pred = p.argmax(1)
        p_true = p[np.arange(len(labels)), labels]
        rows.append({"level": lev, "accuracy": (pred == labels).mean(),
                     "mean_p_true": p_true.mean(), "p10_p_true": np.percentile(p_true, 10)})
        examples.append(x[:8])
        print(f"level {lev:.2f}: accuracy {rows[-1]['accuracy']:.3f}, "
              f"mean p_true {rows[-1]['mean_p_true']:.3f}")
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(out_dir, "sensitivity.csv"), index=False)

    monotone = all(np.diff(df["mean_p_true"]) <= 0.005)
    print("p_true decreases with damage:", "YES" if monotone else
          "NO - check examples before trusting the metric")

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(df["level"], df["accuracy"], "o-", label="Accuracy")
    ax.plot(df["level"], df["mean_p_true"], "s-", label="Mean p_true")
    ax.set_xlabel("Simplification level (fraction of digit size)")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.02)
    ax.set_title("AI metric sensitivity check (MNIST test digits)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "sensitivity.png"), dpi=200)

    grid = np.vstack([np.hstack(row) for row in examples])
    plt.imsave(os.path.join(out_dir, "sensitivity_examples.png"), grid, cmap="gray")
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="model/mnist_cnn_v1.pt")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    te = datasets.MNIST("data/mnist", train=False, download=True)
    imgs = te.data.numpy()[:args.n]
    labs = te.targets.numpy()[:args.n]
    run(load_model(args.model), imgs, labs, args.out)
