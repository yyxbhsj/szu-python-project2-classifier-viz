import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


SPECIES = ("setosa", "versicolor", "virginica")
# 每个观测类别一种高饱和颜色（用于散点和图例）……
POINT_COLORS = ("#3b6ea5", "#c9672c", "#2f7d5d")
# ……再为预测区域取同一色相的浅色调。
REGION_COLORS = ("#d7e4f1", "#f8dfcc", "#d3e8db")
INK = "#2b2b2b"          # 坐标轴文字、区域轮廓线
PROB_CMAP = "viridis"    # 感知均匀的色图，从暗到亮对应 0..1


def plot_regions(ax, xx, yy, region, X, y):
    ax.contourf(xx, yy, region, levels=[-0.5, 0.5, 1.5, 2.5],
                colors=REGION_COLORS,alpha=0.75,antialiased=True,
                # 获胜类别改变处描出清晰轮廓：这就是决策边界。
                zorder=1)
    ax.contour(xx, yy, region, levels=[0.5, 1.5],
               colors=INK, linewidths=0.9, zorder=2)
    # 实测花朵叠在最上层，每个类别画一次散点，图例才会准确。
    for k, name in enumerate(SPECIES):
        mask = y == k
        if not np.any(mask):
            continue
        ax.scatter(X[mask, 0], X[mask, 1], s=26, c=POINT_COLORS[k],
                   edgecolors="white", linewidths=0.5, label=name, zorder=3)
    ax.set_xlabel("Petal length $x_3$ (cm)")
    ax.set_ylabel("Petal width $x_4$ (cm)")
    ax.set_xlim(xx.min(), xx.max())
    ax.set_ylim(yy.min(), yy.max())
    ax.set_title("Predicted class regions and observed species")
    ax.legend(title="Observed species", loc="upper left", fontsize=8,
              title_fontsize=8, framealpha=0.95)


def plot_probabilities(axes, xx, yy, probabilities, class_names):
    levels = np.linspace(0.0, 1.0, 11)  # 所有面板共用同一组层级 -> 可直接比较
    for k, name in enumerate(class_names):
        ax = axes[k]
        p = probabilities[..., k]
        im = ax.contourf(xx, yy, p, levels=levels, cmap=PROB_CMAP,
                         vmin=0.0, vmax=1.0, zorder=1)
        # 0.5 等值线标出该类别成为最可能类别的参考位置。
        ax.contour(xx, yy, p, levels=[0.5], colors="white",
                   linewidths=0.9, linestyles="--", zorder=2)
        ax.set_title(f"P({name})", fontsize=10)
        ax.set_xlabel("Petal length $x_3$ (cm)")
        ax.set_ylabel("Petal width $x_4$ (cm)")
        ax.set_xlim(xx.min(), xx.max())
        ax.set_ylim(yy.min(), yy.max())
        cbar = ax.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
        cbar.set_ticks([0.0, 0.5, 1.0])
        cbar.set_label("Predicted probability", fontsize=8)
        cbar.ax.tick_params(labelsize=8)


def plot_boundary_3d(ax, model, X, y):
    w = model.coef_[0]
    b = model.intercept_[0]
    # 该模型预测类别 [1, 2] = [versicolor, virginica]；P(virginica)
    # 随 s 增大，因此 s = 0 恰好就是 0.5 概率面。
    x2 = np.linspace(X[:, 0].min() - 0.1, X[:, 0].max() + 0.1, 40)
    x3 = np.linspace(X[:, 1].min() - 0.2, X[:, 1].max() + 0.2, 40)
    X2, X3 = np.meshgrid(x2, x3)
    X4 = -(w[0] * X2 + w[1] * X3 + b) / w[2]
    ax.plot_surface(X2, X3, X4, color="#8d99a6", alpha=0.35,
                    linewidth=0, antialiased=True, shade=False)
    # 观测花朵：每个类别一种颜色（这里的 y 为 1 或 2）。
    for k, name in enumerate(SPECIES[1:], start=1):
        mask = y == k
        ax.scatter(X[mask, 0], X[mask, 1], X[mask, 2], s=18,
                   c=POINT_COLORS[k], edgecolors="white", linewidths=0.4,
                   depthshade=False, label=name)
    ax.set_xlabel("Sepal width $x_2$ (cm)", labelpad=6)
    ax.set_ylabel("Petal length $x_3$ (cm)", labelpad=6)
    ax.set_zlabel("Petal width $x_4$ (cm)", labelpad=6)
    # 把盒子收紧到花朵周围，让平面看起来像一张薄片。
    ax.set_xlim(x2.min(), x2.max())
    ax.set_ylim(x3.min(), x3.max())
    ax.set_zlim(X[:, 2].min() - 0.1, X[:, 2].max() + 0.1)
    ax.set_box_aspect((1.15, 1.0, 0.85))  # 盒子更紧凑 -> 图更大、更好读
    ax.tick_params(labelsize=9)
    ax.view_init(elev=18, azim=-60)
    handles = [Line2D([], [], marker="o", linestyle="", markersize=6,
                      markerfacecolor=POINT_COLORS[k], markeredgecolor="white",
                      label=SPECIES[k]) for k in (1, 2)]
    handles.append(Patch(facecolor="#8d99a6", alpha=0.5,
                         label="P(virginica) = 0.5"))
    ax.legend(handles=handles, loc="upper left", fontsize=8, framealpha=0.9)
    ax.set_title("0.5 decision plane in $(x_2, x_3, x_4)$ space", fontsize=10)


def plot_probability_3d(ax, model, X, y):
    n2, n3, n4 = 9, 13, 9
    g2 = np.linspace(X[:, 0].min() - 0.1, X[:, 0].max() + 0.1, n2)
    g3 = np.linspace(X[:, 1].min() - 0.2, X[:, 1].max() + 0.2, n3)
    g4 = np.linspace(X[:, 2].min() - 0.1, X[:, 2].max() + 0.1, n4)
    G2, G3, G4 = np.meshgrid(g2, g3, g4, indexing="ij")
    # 每个三维位置一行，正是 predict_proba 需要的布局。
    probes = np.c_[G2.ravel(), G3.ravel(), G4.ravel()]
    proba = model.predict_proba(probes)
    assert [int(c) for c in model.classes_] == [1, 2], "binary model expected"
    # classes_ = [1, 2] = [versicolor, virginica]，所以 virginica 是第 1 列。
    q = proba[:, 1]
    sc = ax.scatter(G2.ravel(), G3.ravel(), G4.ravel(), c=q,
                    cmap=PROB_CMAP, vmin=0.0, vmax=1.0, s=7, alpha=0.55,
                    linewidths=0, depthshade=False)
    # 观测花朵用更大、不透明的标记叠在最上层。
    for k, name in enumerate(SPECIES[1:], start=1):
        mask = y == k
        ax.scatter(X[mask, 0], X[mask, 1], X[mask, 2], s=22,
                   c=POINT_COLORS[k], edgecolors="white", linewidths=0.4,
                   depthshade=False, label=f"{name} (observed)")
    ax.set_xlabel("Sepal width $x_2$ (cm)", labelpad=6)
    ax.set_ylabel("Petal length $x_3$ (cm)", labelpad=6)
    ax.set_zlabel("Petal width $x_4$ (cm)", labelpad=6)
    ax.set_box_aspect((1.15, 1.0, 0.85))  # 与边界视图相同的盒子比例
    ax.tick_params(labelsize=9)
    ax.view_init(elev=16, azim=-56)
    cbar = ax.figure.colorbar(sc, ax=ax, shrink=0.6, pad=0.08)
    cbar.set_label("P(virginica at probe)", fontsize=9)
    cbar.set_ticks([0.0, 0.5, 1.0])
    ax.legend(loc="upper left", fontsize=8, framealpha=0.9)
    ax.set_title("P(virginica) sampled on a 3-D probe grid", fontsize=10)


def draw_frame(ax, state, grid, shape, X, y):
    if isinstance(state, dict):
        W, b = state["W"], state["b"]
        epoch = state.get("epoch")
    else:  # 普通的 (W, b) 元组
        W, b = state
        epoch = None
    logits = np.asarray(grid) @ W + b  # (n, 3) 得分，每类一列
    region = logits.argmax(axis=1).reshape(shape)
    # 重建厘米坐标轴：extension.py 的探针恰好铺满花朵包围盒
    # 的大小，因此由形状和这个包围盒即可还原 xx 与 yy。
    xx, yy = np.meshgrid(np.linspace(X[:, 0].min(), X[:, 0].max(), shape[1]),
                         np.linspace(X[:, 1].min(), X[:, 1].max(), shape[0]))
    ax.clear()
    plot_regions(ax, xx, yy, region, X, y)
    if epoch is not None:
        ax.set_title(f"Epoch {epoch} · decision regions")
    return region
