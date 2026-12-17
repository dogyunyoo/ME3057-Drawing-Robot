"""Shared pieces: the CNN, digit normalization, and photo -> digit crops.

Every image the model sees (MNIST training digits, robot photos, human
photos) goes through the SAME normalize_digit() so stroke thickness,
size and centering are identical. That removes marker width and camera
distance as hidden variables.
"""
import os

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from skimage.morphology import skeletonize

MNIST_MEAN, MNIST_STD = 0.1307, 0.3081
WORK_SIZE = 200          # px, longest side while normalizing stroke width
STROKE_RADIUS = 10       # px at WORK_SIZE  -> stroke ~10% of digit height (MNIST-like)


class SmallCNN(nn.Module):
    """Two conv layers + two FC layers. ~99% on MNIST after a few epochs."""

    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 32, 3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
        self.drop = nn.Dropout(0.25)
        self.fc1 = nn.Linear(64 * 7 * 7, 128)
        self.fc2 = nn.Linear(128, 10)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), 2)
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        x = self.drop(torch.flatten(x, 1))
        x = self.drop(F.relu(self.fc1(x)))
        return self.fc2(x)


def load_model(path):
    model = SmallCNN()
    model.load_state_dict(torch.load(path, map_location="cpu"))
    model.eval()
    return model


def normalize_digit(mask):
    """Binary ink mask (any size, ink > 0) -> 28x28 float32 in [0, 1].

    crop -> scale to WORK_SIZE -> skeleton (1 px) -> re-thicken to a fixed
    stroke -> blur -> scale to 20 px box -> paste in 28x28 -> center of mass.
    """
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return np.zeros((28, 28), np.float32)
    crop = (mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1] > 0).astype(np.float32)
    h, w = crop.shape
    s = WORK_SIZE / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    big = cv2.resize(crop, (nw, nh), interpolation=cv2.INTER_LINEAR) > 0.5
    pad = STROKE_RADIUS + 4
    big = np.pad(big, pad)
    skel = skeletonize(big).astype(np.uint8) * 255
    k = 2 * STROKE_RADIUS + 1
    thick = cv2.dilate(skel, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    thick = cv2.GaussianBlur(thick, (5, 5), 0)

    ys, xs = np.nonzero(thick)
    thick = thick[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32)
    h, w = thick.shape
    s = 20.0 / max(h, w)
    nh, nw = max(1, round(h * s)), max(1, round(w * s))
    small = cv2.resize(thick, (nw, nh), interpolation=cv2.INTER_AREA)

    canvas = np.zeros((28, 28), np.float32)
    y0, x0 = (28 - nh) // 2, (28 - nw) // 2
    canvas[y0:y0 + nh, x0:x0 + nw] = small
    m = cv2.moments(canvas)
    if m["m00"] > 0:
        cx, cy = m["m10"] / m["m00"], m["m01"] / m["m00"]
        shift = np.float32([[1, 0, 14 - cx], [0, 1, 14 - cy]])
        canvas = cv2.warpAffine(canvas, shift, (28, 28))
    return np.clip(canvas / 255.0, 0, 1).astype(np.float32)


def to_tensor(batch28):
    """(N, 28, 28) in [0,1] -> normalized tensor (N, 1, 28, 28)."""
    x = torch.from_numpy(np.asarray(batch28, np.float32)).unsqueeze(1)
    return (x - MNIST_MEAN) / MNIST_STD


@torch.no_grad()
def predict(model, batch28):
    """Returns softmax probabilities, shape (N, 10)."""
    return torch.softmax(model(to_tensor(batch28)), dim=1).numpy()


# ---------------------------------------------------------------- photos ---

def warp_board(img, calib):
    """Perspective-correct a photo using the 4 clicked corners in calib.

    Output is a top-down image with calib['px_per_mm'] pixels per mm, so
    distances in the output are real board distances (no auto-alignment).
    """
    ppm = calib["px_per_mm"]
    W = int(round(calib["width_mm"] * ppm))
    H = int(round(calib["height_mm"] * ppm))
    src = np.float32(calib["corners_px"])                 # TL, TR, BR, BL
    dst = np.float32([[0, 0], [W - 1, 0], [W - 1, H - 1], [0, H - 1]])
    Hm = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(img, Hm, (W, H))


def ink_mask(board_bgr, margin_px=10, dark_frac=0.6):
    """Dark marker ink on a light board -> binary mask (255 = ink)."""
    gray = cv2.cvtColor(board_bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    block = max(31, (min(gray.shape) // 8) | 1)          # odd block size
    mask = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                 cv2.THRESH_BINARY_INV, block, 15)
    # Also require truly dark pixels: black marker is far darker than the
    # grey ghosting left by erasing, which the adaptive threshold alone picks up.
    dark = (gray < dark_frac * np.median(gray)).astype(np.uint8) * 255
    mask = cv2.bitwise_and(mask, dark)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    if margin_px > 0:                                     # ignore tape corners / edges
        mask[:margin_px, :] = 0
        mask[-margin_px:, :] = 0
        mask[:, :margin_px] = 0
        mask[:, -margin_px:] = 0
    return mask


def find_digits(mask, n_rows=2, n_cols=5, merge_frac=0.03):
    """Find the 10 digit blobs and order them row by row (0-4 top, 5-9 bottom).

    Strokes of one digit can be separate pieces (pen lifts), so the mask is
    dilated before labelling to merge them. Returns a list of 10 masks (each
    the ORIGINAL, undilated ink inside that digit's region) or raises
    ValueError with a reason.
    """
    n = n_rows * n_cols
    k = max(3, int(merge_frac * mask.shape[1]) | 1)
    merged = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    count, labels, stats, cents = cv2.connectedComponentsWithStats(merged)
    comps = sorted(range(1, count), key=lambda i: stats[i, cv2.CC_STAT_AREA], reverse=True)
    if len(comps) < n:
        raise ValueError(f"found {len(comps)} blobs, expected {n}")
    comps = comps[:n]
    if stats[comps[-1], cv2.CC_STAT_AREA] < 0.1 * stats[comps[0], cv2.CC_STAT_AREA]:
        raise ValueError("a digit blob is tiny (broken digit or stray mark?)")

    by_y = sorted(comps, key=lambda i: cents[i][1])
    rows = [by_y[r * n_cols:(r + 1) * n_cols] for r in range(n_rows)]
    ordered = [i for row in rows for i in sorted(row, key=lambda i: cents[i][0])]

    out = []
    for i in ordered:
        region = labels == i
        out.append(np.where(region, mask, 0).astype(np.uint8))
    return out, [stats[i] for i in ordered]


# ------------------------------------------------- Unicode-safe file I/O ---
# cv2.imread / cv2.imwrite fail silently on Windows when the path contains
# non-ASCII characters (e.g. Korean folder names). Use these instead.

def imread(path):
    data = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None


def imwrite(path, img):
    ext = os.path.splitext(path)[1] or ".jpg"
    ok, buf = cv2.imencode(ext, img)
    if ok:
        buf.tofile(path)
    return ok
