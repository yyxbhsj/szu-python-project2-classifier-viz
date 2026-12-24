"""任务四 · 自选扩展：回放保存下来的分类器状态。

这张图要回答的问题
------------------
*拟合好的边界是一下子出现的，还是在学习过程中不断旋转、平移？*
``data/learning_states.npz`` 保存了一个线性（softmax）分类器在 301 个训练
epoch 中每一轮的权重与偏置，所以同一张探针网格可以用每个保存的 ``(W, b)``
重新打分——既不用重新训练，也不用重新拟合标准化器；每次只换参数，
输入的坐标始终是同一套标准化后的特征。

输出（与六张必做图写在同一个 outputs/ 目录）
---------------------------------------------
``outputs/learning_replay.png``   三个关键轮次（0、15、300）的区域图
``outputs/accuracy_history.png``  训练/验证准确率随 epoch 变化的曲线
``outputs/learning_replay.gif``   同一段回放的动画

运行方式：``python extension.py``（或 ``python extension.py --out DIR``）。
"""

from pathlib import Path
import argparse

import numpy as np
import matplotlib
matplotlib.use("Agg")                      # 无界面模式：只写文件，不弹窗口
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from tasks import draw_frame

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SHAPE = (120, 160)                         # 与二维图相同的网格分辨率
KEY_EPOCHS = (0, 15, 300)                  # 起点、早期进展、收敛状态


def load_setup():
    """重建与 ``main.py`` 完全相同的训练/验证切分和标准化器。"""
    iris = load_iris()
    X, y = iris.data[:, 2:4], iris.target           # 花瓣长、花瓣宽
    train, val = train_test_split(np.arange(len(y)), test_size=0.3,
                                  stratify=y, random_state=42)
    scaler = StandardScaler().fit(X[train])         # 只在 105 朵训练花上拟合
    return X, y, train, val, scaler


def load_states():
    """读取保存的 301 组 (W, b) 以及每个 epoch 的准确率历史。"""
    npz = np.load(DATA / "learning_states.npz")
    hist = np.genfromtxt(DATA / "learning_history.csv", delimiter=",", names=True)
    return npz["weights"], npz["biases"], hist


def probe_grid(X):
    """在厘米单位的花瓣包围盒上铺规则网格（返回原始坐标与展平的探针）。"""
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
    std = scaler.transform(raw)                    # 保存的状态所要求的标准化单位

    # ---- 1. 三个关键轮次并排展示 ---------------------------------------- #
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

    # ---- 2. 准确率曲线 ------------------------------------------------ #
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

    # ---- 3. 回放动画 -------------------------------------------------- #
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
