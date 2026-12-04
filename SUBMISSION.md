# 提交说明 · Project 2（分类器决策几何的可视化）

代码、9 张图、报告（**课程指定模板**排版的 pdf + Overleaf 源）都已完成，并且**互相一致**：报告里嵌的图
就是用本包这份 `tasks.py` 跑出来的（我在同一环境重跑过两遍，9 个输出与报告中的图逐字节相同）。

报告的 LaTeX 源基于课程模板 <https://github.com/ChaoFan996/Experiment-Report-Template-SZU>
（`\documentclass[a4paper,12pt]{article}` + 封面 + 批阅页原样保留），用 **XeLaTeX** 编译。

交之前 **没有必须填的空了**：姓名、学号、仓库链接都已写入并重新导出了 PDF，见第一节。

---

## 一、个人信息与链接（已填好）

| # | 位置 | 内容 | 状态 |
| --- | --- | --- | --- |
| 1 | `report.pdf` 封面 | 课程 Python程序设计、项目二：分类器决策几何的可视化、学院 人工智能学院、指导教师 舒婷、报告人 游鸿华 / 2025681035 | ✅ 已填 |
| 2 | 报告正文末段（红色） | https://github.com/yyxbhsj/szu-python-project2-classifier-viz | ✅ 已填 |
| 3 | `report-latex/main.tex` + `main.pdf` | 同上 | ✅ 已填，已用 XeLaTeX 重编译 |

> 封面「专业」「实验时间」两栏留空，按你所在专业填一下即可（只影响封面，不影响页数）。

> 仓库是 **public**：报告里的链接要给助教点开，私有仓库对方打不开。若你想改成 private，
> 到仓库 Settings → General → Danger Zone 改可见性，同时把报告里的链接换成别的交付方式（例如附件）。

各文件的提交范围由 `.gitignore` 控制：`.venv/`、`__pycache__/`、`.idea/`、`task-sources/`、
`tasks_zh.py`、`tasks_original.py` 都不会进入仓库和压缩包。

---

## 二、逐条对照「项目提交要求」

| 要求 | 本包中的位置 | 状态 |
| --- | --- | --- |
| 完成四个必做任务 + 一个自选扩展 | `tasks.py`（5 个函数全部实现）、`extension.py` | ✅ |
| 6 张必需图 + Task #4 输出 | `outputs/`（共 9 个文件） | ✅ |
| README，能照着复现 | `README.md` 开头「Submitted solution — reproduce in three steps」 | ✅ |
| 报告 **少于 5 页**（不含封面），否则 <6 分 | `report.pdf`：封面 1 页 + **正文 4 页** + 批阅页 1 页 = 共 6 页 | ✅ |
| 每页有漂亮插图，且**本人部分用红色高亮**，否则 <6 分 | 正文 5 张图；Implementations、Discussion 末段用红色 `\mine{}` 标出本人实现与交付 | ✅ |
| 注释/说明充分，否则 <6 分 | `tasks.py` 有 20 余处行内注释说明「为什么这样做」 | ⚠️ 见第三节 |
| 代码放 GitHub 并在报告里给链接 | https://github.com/yyxbhsj/szu-python-project2-classifier-viz（31 个文件，含 `report-latex.zip`） | ✅ |
| 用 Overleaf + 课程模板写报告 | `report-latex/`（模板 main.tex）+ 根目录 `project2-overleaf.zip`（直接上传 Overleaf，编译器选 XeLaTeX） | ✅ |

评分构成（课程给出）：**代码 30 + 报告 70**，另有面试系数。报告 70 分里被点名的六件事——
轴/单位/颜色、评估设置、模型对比、重叠或错误讨论、两个 3D 视图、本人贡献——报告里各有一节对应。

---

## 三、关于 `tasks.py` 的注释（唯一需要你决定的一点）

现在这份 `tasks.py` 是你 2026/12/4 21:10 自己改的版本：我把它的逻辑和我原来的版本逐行比过，
**功能完全等价**（同一环境重跑，9 个输出哈希全对），但**所有 docstring 被删掉了**，只剩行内注释：

```
# Task #2, slides 50–52 — binary decision plane
def plot_boundary_3d(ax, model, X, y):
    ax...
```

提交要求写了「Sufficient annotations and comments, otherwise Your Score < 6 Points」。
行内注释其实已经能说明「为什么」，但如果你担心这一项，有两个低成本选择：

1. 给你自己的 `tasks.py` 每个函数补一段 2–3 行的说明（**任务 / 为什么这样做 / 参数 / 返回**）。这类说明我本地留了一份中文稿（不随包提交），需要的话我按它补进去，改完重跑一次确认 9 个输出哈希不变；
2. 什么都不动，只在报告第五节「体会」里保留「图与代码分离」那段话（现在已经在了）。

要我做第 1 种，说一声即可；我会重跑一次确认 9 个输出哈希不变。

---

## 四、复现（三条命令）

在**本文件夹内**执行（`main.py` 默认写 `./outputs`）：

```bash
python -m pip install -r requirements.txt   # numpy / matplotlib / scikit-learn / Pillow
python main.py --completed                  # 6 张必做图 -> outputs/
python extension.py                         # Task #4 的 3 个文件 -> outputs/
```

已验证：`main.py --completed` 退出码 0、打印 `Unfinished plotting calls: 0`；
`extension.py` 打印 `Epochs 0/15/300: validation ['26.7%', '68.9%', '91.1%'], best 95.6% at epoch 125`。
环境：Python 3.13、matplotlib 3.10.6、scikit-learn 1.7.2、numpy 2.3.5。两条命令都是确定性的
（唯一的随机源是 `main.py` 里固定的 `random_state=42`）。

`report.pdf` 由 `report-latex/main.tex` 用 XeLaTeX 编译得到（本机命令：`xelatex main.tex` 连跑两遍，
第二遍是为了批阅页的 tikz 框线定位）。`build_report.py` 是早先排 Word 版用的脚本，**不在提交范围内**，
交作业时不需要跑它。

---

## 五、包里有什么、没有什么

**有**（只放任务要求的东西）：`main.py`、`tasks.py`（提交版，四个必做函数 + `draw_frame`）、
`extension.py`、`requirements.txt`、`README.md`、`data/`（扩展要用的 301 组权重与准确率历史）、
`outputs/`（9 个交付文件）、`report.pdf`（模板排版）、`report-latex/`（模板 `main.tex` + `figures/`，
Overleaf 用 XeLaTeX 编译）、`.gitignore`。

**没有**（都不在提交范围内）：`tasks_zh.py`（中文详解版，学习用）、`tasks_original.py`（课程原始占位版本，对照用）、
`report.docx`（早先的 Word 草稿，排版不是课程模板，正式提交只认 `report.pdf`）、`build_report.py`（排 Word 用的脚本）、
`.venv/`（10.5 MB 本地虚拟环境）、`.idea/`、`__pycache__/`、`task-sources/`（课程讲义 PDF）、`项目提交要求.png`。
这些文件仍留在本地 `project2/` 目录里，不影响包内任何命令运行。

**GitHub 仓库**比本包多一个 `report-latex.zip`（Overleaf 直传包），其余内容相同：
<https://github.com/yyxbhsj/szu-python-project2-classifier-viz>。
把它整包传到 Overleaf 后，编译器选 **XeLaTeX**，编译出来就是 `main.pdf` 那 4 页。

---

## 六、自检记录（我这边跑出来的数）

- 报告 4 页；9 个输出文件齐全；`outputs/` 里没有任何多余文件。
- Task #1（留出 45 朵）：逻辑回归 **41/45 = 91.1 %**，随机森林 **43/45 = 95.6 %**。
- Task #2/#3：二分类器在 100 朵上准确率 **97 %**（错 3 朵）；平面
  `−0.607·x₂ + 2.795·x₃ + 2.437·x₄ − 15.980 = 0`，在 (x₂, x₃) = (3.00, 5.00) 处 x₄ = **1.57 cm**（与讲义第 52 页示例一致）。
- Task #4：验证准确率 26.7 % → 68.9 % → 91.1 %，第 125 轮最高 95.6 %，训练准确率升到 97.1 %（轻微过拟合）。
- 9 个输出与报告里的图逐字节一致（`accuracy_history` FAFB1037…、`boundary_3d` CE678BA1…、
  `forest_probabilities` B008205B…、`forest_regions` DB2C3188…、`learning_replay.gif` B46E7848…、
  `learning_replay.png` 96D9B7A6…、`logistic_probabilities` 9D8587B2…、`logistic_regions` 7963A5C4…、
  `probability_3d` 5F58FB70…）。
