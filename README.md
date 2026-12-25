# project 2 · 分类器决策几何的可视化

本项目用 **Matplotlib** 把课程 `main.py` 已经拟合好的 Iris 分类器“画”出来：展示逻辑回归与随机森林在二维特征空间中的决策区域和逐类概率，再画三维的 `P(virginica) = 0.5` 决策平面与三维探针概率，最后回放保存下来的 301 组训练状态。**不训练任何新模型**，只负责把模型给出的 `region`、`probabilities` 和 `(W, b)` 变成可读的图。

本仓库的实现文件是 [`tasks.py`](tasks.py) 和 [`extension.py`](extension.py)。`tasks.py` 完成了课程 starter 的四个必做 TODO 和任务四的可选钩子，`extension.py` 是任务四的自选扩展（同一张固定探针网格上的学习过程回放）。

| TODO | 内容 |
| --- | --- |
| TODO A | `plot_regions`：预测类别区域（`contourf`）、决策边界（`contour`）与观测花散点 |
| TODO B | `plot_probabilities`：每个类别一个概率面板，共用 0–1 级别，各自带色标 |
| TODO C | `plot_boundary_3d`：由二分类 logistic 的系数解出 0.5 决策平面，叠加观测点 |
| TODO D | `plot_probability_3d`：用三维探针网格展示 `P(virginica)`，颜色刻度固定 0–1 |
| Optional `draw_frame` | 由一组 `(W, b)` 算出一帧 120×160 类别区域，复用 `plot_regions` |

## 结果

- **任务一**：在相同切分（105 训练 / 45 验证）和相同特征上，逻辑回归验证准确率 **41/45 = 91.1%**，随机森林 **43/45 = 95.6%**。逻辑回归的边界是一条斜直线；随机森林是轴对齐的阶梯状区域，两者的错误都集中在 versicolor / virginica 重叠带。
- **任务二、三**：二分类逻辑回归只用 versicolor 和 virginica 的 100 朵非 setosa 花，在原始厘米坐标 `(x₂, x₃, x₄)` 上拟合。拟合系数 `w₂ = −0.607、w₃ = 2.795、w₄ = 2.437`，`b = −15.980`，所以 `P(virginica) = 0.5` 的平面为
  `−0.607x₂ + 2.795x₃ + 2.437x₄ − 15.980 = 0`；在 `(x₂, x₃) = (3.00, 5.00)` 处解出 `x₄ ≈ 1.57 cm`，与讲义第 52 页的示例一致。任务三用 9×13×9 = 1053 个探针按 `P(virginica)` 着色，观测花另用两类颜色区分。
- **任务四**：`data/learning_states.npz` 存有 301 组 `(W, b)`（`W` 形状 `301×2×3`，`b` 形状 `301×3`），`learning_history.csv` 记录逐 epoch 准确率。固定探针网格、只换 `(W, b)` 的回放中，第 0 / 15 / 300 轮验证准确率为 **26.7% / 68.9% / 91.1%**，第 125 轮最高 **95.6%**；训练准确率到 97.1%，验证准确率之后略有回落。回放生成并排的三时刻区域图、训练/验证准确率曲线和 61 帧 GIF。

## 目录

```
tasks.py                  # 本项目的实现（四个必做 TODO + 可选 draw_frame，含中文注释）
extension.py              # 任务四扩展：状态回放、准确率曲线、GIF（中文注释）
requirements.txt          # 依赖列表
report/main.tex           # 实验报告 LaTeX 源文件（XeLaTeX 编译）
report/main.pdf           # 实验报告 PDF（6 页：封面 + 正文 4 页 + 批阅页）
report/figures/*.png      # 报告里嵌入的 7 张图
```

与 project1 一样，仓库只放自己写的实现和报告；课程提供的 `main.py`、`data/learning_states.npz`、`data/learning_history.csv` 不随仓库分发，生成的 `outputs/` 也不提交。README、报告和源码注释用中文；为了与课程讲义及报告插图一致，图内的坐标轴、图例、标题和 `SAVED ...` 等程序输出保留英文。

## 环境

```
Python 3.13.9
numpy 2.3.5
matplotlib 3.10.6
scikit-learn 1.7.2
Pillow 12.0.0（生成 GIF 时由 matplotlib 的 PillowWriter 使用）
```

安装依赖（`requirements.txt` 与课程 starter 一致）：

```bash
pip install -r requirements.txt
```

## 如何复现

课程数据与骨架不随本仓库分发。复现时：

1. 取课程提供的 project 2 starter 工程（含 `main.py`、`data/`、`requirements.txt`）；
2. 用本仓库的 `tasks.py` 覆盖 starter 里的同名文件，把 `extension.py` 放到 starter 根目录（它按自身位置读取同级的 `data/`）；
3. 在 starter 根目录依次运行：

```bash
python main.py --completed
python extension.py
```

`main.py --completed` 退出码为 0，在 `outputs/` 生成任务一的三类区域图、概率图（两个模型共 4 张）以及三维平面、三维概率共 6 张必做图，并打印 `Unfinished plotting calls: 0`。终端先输出两个模型的验证准确率：

```
logistic validation accuracy 0.9111111111111111
forest validation accuracy 0.9555555555555556
```

`extension.py` 退出码为 0，在同一个 `outputs/` 追加 `learning_replay.png`、`accuracy_history.png`、`learning_replay.gif` 三个文件，并汇报 `Epochs 0/15/300` 的验证准确率与最佳轮次。两条命令的随机性只来自 `main.py` 固定的 `random_state=42`（以及回放使用的同一套切分与标准化器），重跑结果一致。

## 实现要点（易错处）

- **两套坐标不能混。** 任务一和回放使用只在 105 朵训练花上拟合的 `StandardScaler`，输入是标准化后的花瓣长 `x₃`、花瓣宽 `x₄`；任务二、三按讲义要求直接用原始厘米 `(x₂, x₃, x₄)` 拟合全部 100 朵非 setosa 花，不能再标准化一次。
- **类别顺序从 `model.classes_` 读。** 三分类的 `classes_ = [0, 1, 2]`；二分类是 `[1, 2]`（versicolor、virginica），所以 `P(virginica)` 是 `predict_proba` 的**第 1 列（下标 1）**，不是习惯上的最后一列。
- **概率面板必须可比。** 三个类别的概率面板共用 `0.0–1.0` 的 levels 和同一个色图，每个面板各带一条有标题的色标；三分类里 `p = 0.5` 的等值线只是参考线，类别边界是 `argmax` 的平票线（取 `region` 的 0.5、1.5 层级）。
- **三维平面由系数解出。** 二分类 `coef_` 形状是 `(1, 3)`，取 `[0]` 得到 `(w₂, w₃, w₄)`；在 `x₂, x₃` 网格上令 `s = 0`，得 `x₄ = −(w₂x₂ + w₃x₃ + b) / w₄` 再交给 `plot_surface`。观测花只画 versicolor 与 virginica（不含 setosa）。
- **回放只换 `(W, b)`。** `learning_states.npz` 里的 `W` 是在标准化后的花瓣坐标上训练的，必须用与 `main.py` 相同的 105/45 切分和 `StandardScaler` 变换探针；花的坐标不动，每帧由 `grid @ W + b` 得出新的 `region`。探针范围取花朵坐标的最小包围盒（`120×160` 的网格，与 `main.py` 固定边距的网格分辨率相同、范围略不同）。

## 报告

实验报告见 [`report/main.pdf`](report/main.pdf)（共 6 页：封面 + 正文 4 页 + 批阅页；正文少于 5 页，本人实现部分用红色标出）。LaTeX 源文件为 [`report/main.tex`](report/main.tex)，图片在 `report/figures/`，用 **XeLaTeX** 编译。
