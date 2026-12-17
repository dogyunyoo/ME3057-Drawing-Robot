"""Train the fixed digit classifier ONCE and save it.

    python train_mnist.py                # ~5-10 min on a laptop CPU
    python train_mnist.py --epochs 6

Outputs (keep these unchanged for the whole experiment):
    model/mnist_cnn_v1.pt     weights
    model/mnist_cnn_v1.json   seed, epochs, versions, test accuracy

MNIST is downloaded by torchvision (not stored in the repo). Every digit
is passed through common.normalize_digit() first, the same step used for
the robot and human photos, so training and test images look alike.
"""
import argparse
import json
import os
import platform
import time

import numpy as np
import torch
import torch.nn as nn
from torchvision import datasets, transforms

from common import SmallCNN, normalize_digit, MNIST_MEAN, MNIST_STD

SEED = 3057


def normalize_set(images_uint8, cache_file):
    if os.path.exists(cache_file):
        return np.load(cache_file)["x"]
    out = np.zeros((len(images_uint8), 28, 28), np.float32)
    t0 = time.time()
    for i, im in enumerate(images_uint8):
        out[i] = normalize_digit((im > 76).astype(np.uint8) * 255)
        if (i + 1) % 10000 == 0:
            print(f"  normalized {i + 1}/{len(images_uint8)} ({time.time() - t0:.0f} s)")
    np.savez_compressed(cache_file, x=out)
    return out


def load_mnist_normalized(root="data/mnist"):
    tr = datasets.MNIST(root, train=True, download=True)
    te = datasets.MNIST(root, train=False, download=True)
    print("Normalizing MNIST strokes (one time, cached)...")
    xtr = normalize_set(tr.data.numpy(), os.path.join(root, "train_norm.npz"))
    xte = normalize_set(te.data.numpy(), os.path.join(root, "test_norm.npz"))
    return xtr, tr.targets.numpy(), xte, te.targets.numpy()


def train(xtr, ytr, xte, yte, epochs=4, out_path="model/mnist_cnn_v1.pt", note="MNIST"):
    torch.manual_seed(SEED)
    np.random.seed(SEED)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    def as_tensor(x):
        return (torch.from_numpy(x).unsqueeze(1) - MNIST_MEAN) / MNIST_STD

    ds_tr = torch.utils.data.TensorDataset(as_tensor(xtr), torch.from_numpy(ytr).long())
    dl_tr = torch.utils.data.DataLoader(ds_tr, batch_size=128, shuffle=True)
    augment = transforms.RandomAffine(degrees=10, translate=(0.08, 0.08), scale=(0.9, 1.1),
                                      fill=-MNIST_MEAN / MNIST_STD)

    model = SmallCNN()
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    loss_fn = nn.CrossEntropyLoss()
    for ep in range(epochs):
        model.train()
        total = 0.0
        for xb, yb in dl_tr:
            xb = augment(xb)
            opt.zero_grad()
            loss = loss_fn(model(xb), yb)
            loss.backward()
            opt.step()
            total += loss.item() * len(xb)
        acc = evaluate(model, xte, yte)
        print(f"epoch {ep + 1}/{epochs}  loss {total / len(ds_tr):.4f}  test acc {acc:.4f}")

    torch.save(model.state_dict(), out_path)
    meta = {"data": note, "seed": SEED, "epochs": epochs, "test_accuracy": round(acc, 4),
            "n_train": int(len(xtr)), "n_test": int(len(xte)),
            "torch": torch.__version__, "python": platform.python_version(),
            "created": time.strftime("%Y-%m-%d %H:%M")}
    with open(out_path.replace(".pt", ".json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Saved {out_path}  (test accuracy {acc:.4f})")
    return model


@torch.no_grad()
def evaluate(model, x, y):
    model.eval()
    xt = (torch.from_numpy(x).unsqueeze(1) - MNIST_MEAN) / MNIST_STD
    pred = torch.cat([model(xt[i:i + 2000]).argmax(1) for i in range(0, len(xt), 2000)])
    return (pred.numpy() == y).mean()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=4)
    ap.add_argument("--out", default="model/mnist_cnn_v1.pt")
    args = ap.parse_args()
    xtr, ytr, xte, yte = load_mnist_normalized()
    train(xtr, ytr, xte, yte, epochs=args.epochs, out_path=args.out)
