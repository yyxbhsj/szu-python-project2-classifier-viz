"""Task #4 · extension: replaying the saved classifier states.

Question this figure answers
----------------------------
*Does the fitted boundary appear all at once, or does it rotate and shift while
the classifier learns?*  ``data/learning_states.npz`` stores the weights and
biases of one linear (softmax) classifier after each of 301 training epochs, so
the same probe grid can be re-scored with every saved ``(W, b)`` pair — no
retraining and no re-fitting of the scaler.

Outputs (written next to the six required figures)
--------------------------------------------------
``outputs/learning_replay.png``   one region map per saved epoch (0, 15, 300)
``outputs/accuracy_history.png``  training/validation accuracy against epoch
``outputs/learning_replay.gif``   the same replay as an animation

Run with ``python extension.py`` (or ``python extension.py --out DIR``).
"""

from pathlib import Path
import argparse

import numpy as np
import matplotlib
matplotlib.use("Agg")                      # headless: write files, never open a window
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from tasks import draw_frame

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SHAPE = (120, 160)                         # same grid resolution as the 2-D figures
KEY_EPOCHS = (0, 15, 300)                  # start, early progress, converged


def load_setup():
    """Rebuild exactly the split and scaler used by ``main.py``."""
    iris = load_iris()
    X, y = iris.data[:, 2:4], iris.target           # petal length, petal width
    train, val = train_test_split(np.arange(len(y)), test_size=0.3,
                                  stratify=y, random_state=42)
    scaler = StandardScaler().fit(X[train])         # fitted on the 105 training rows
    return X, y, train, val, scaler


def load_states():
    """Read the 301 saved (W, b) pairs and the per-epoch accuracy history."""
    npz = np.load(DATA / "learning_states.npz")
    hist = np.genfromtxt(DATA / "learning_history.csv", delimiter=",", names=True)
    return npz["weights"], npz["biases"], hist


def probe_grid(X):
    """Regular grid over the petal bounding box, in centimetres and standardised."""
    xx, yy = np.meshgrid(np.linspace(X[:, 0].min(), X[:, 0].max(), SHAPE[1]),
                         np.linspace(X[:, 1].min(), X[:, 1].max(), SHAPE[0]))
    return xx, yy, np.c_[xx.ravel(), yy.ravel()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "outputs")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    X, y, train, val, scaler = load_setup()
    weights, biases, hist = load_states()
    xx, yy, raw = probe_grid(X)
    std = scaler.transform(raw)                    # the units the saved states expect

    # ---- 1. three key epochs side by side -------------------------------- #
    fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3), layout="constrained")
    for ax, epoch in zip(axes, KEY_EPOCHS):
        state = {"W": weights[epoch], "b": biases[epoch], "epoch": epoch}
        draw_frame(ax, state, std, xx.shape, X, y)
        tr, va = hist["train_accuracy"][epoch], hist["val_accuracy"][epoch]
        ax.set_title(f"Epoch {epoch} · train {tr:.1%} · validation {va:.1%}",
                     fontsize=9)
    fig.suptitle("Task #4 · the same probe grid, re-scored with three saved states")
    fig.savefig(args.out / "learning_replay.png", dpi=160)
    plt.close(fig)
    print("SAVED learning_replay")

    # ---- 2. accuracy curves ---------------------------------------------- #
    epoch = hist["epoch"]
    tr_acc, va_acc = hist["train_accuracy"], hist["val_accuracy"]
    fig, ax = plt.subplots(figsize=(7.6, 4.4), layout="constrained")
    ax.plot(epoch, tr_acc, color="#2f6fb0", lw=1.6, label="Training (105 flowers)")
    ax.plot(epoch, va_acc, color="#c9672c", lw=1.6, ls="--",
            label="Validation (45 flowers)")
    for e in KEY_EPOCHS:
        ax.scatter([epoch[e]], [va_acc[e]], s=42, color="#c9672c",
                   edgecolor="white", zorder=4)
        ax.annotate(f"{va_acc[e]:.1%}", (epoch[e], va_acc[e]),
                    textcoords="offset points", xytext=(6, -12), fontsize=8,
                    color="#7a3d18")
    best = int(np.argmax(va_acc))
    ax.set_xlabel("Epoch (one pass over the training flowers)")
    ax.set_ylabel("Accuracy")
    ax.set_ylim(0.15, 1.03)
    ax.grid(alpha=0.3, lw=0.6)
    ax.legend(loc="lower right", fontsize=9)
    ax.set_title(f"Accuracy of the saved states · best validation "
                 f"{va_acc[best]:.1%} at epoch {best}")
    fig.savefig(args.out / "accuracy_history.png", dpi=160)
    plt.close(fig)
    print("SAVED accuracy_history")

    # ---- 3. animation of the replay -------------------------------------- #
    fig, ax = plt.subplots(figsize=(6.2, 4.6), layout="constrained")

    def frame(e):
        state = {"W": weights[e], "b": biases[e], "epoch": e}
        draw_frame(ax, state, std, xx.shape, X, y)
        ax.set_title(f"Epoch {e} · validation {va_acc[e]:.1%}", fontsize=9)
        return []

    anim = FuncAnimation(fig, frame, frames=range(0, 301, 5), interval=150,
                         blit=False)
    anim.save(args.out / "learning_replay.gif", writer=PillowWriter(fps=8))
    plt.close(fig)
    print("SAVED learning_replay.gif")

    print(f"Epochs {KEY_EPOCHS[0]}/{KEY_EPOCHS[1]}/{KEY_EPOCHS[2]}: "
          f"validation {[f'{va_acc[e]:.1%}' for e in KEY_EPOCHS]}, "
          f"best {va_acc[best]:.1%} at epoch {best}")


if __name__ == "__main__":
    main()
