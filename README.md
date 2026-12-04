# Project 2 · Classifier visualization

Use Matplotlib to show what fitted classifiers predict on the Iris dataset. The supplied `main.py` prepares the data, fits the models and calls the plotting functions. Complete the four required functions in `tasks.py`, then add an explained extension of your choice.

**Repository:** <https://github.com/yyxbhsj/szu-python-project2-classifier-viz>

## Submitted solution — reproduce in three steps

The assignment brief is kept unchanged below this section; everything a grader
needs to reproduce the submitted figures is here.

```bash
python -m pip install -r requirements.txt   # numpy, matplotlib, scikit-learn, Pillow
python main.py --completed                  # six required figures -> outputs/
python extension.py                         # Task #4 replay -> outputs/
```

Run the commands from inside this folder: `main.py` writes to `./outputs` by
default (pass `--out DIR` to change it) and `extension.py` resolves paths
relative to its own file. Tested with Python 3.13 and `matplotlib 3.10`,
`scikit-learn 1.7`, `numpy 2.3`.
`main.py --completed` exits with code 0 and prints `Unfinished plotting calls: 0`;
`extension.py` writes three files. No figure depends on a random seed other than
the split already fixed in `main.py` (`random_state=42`), so both commands are
deterministic.

`SUBMISSION.md` (in Chinese) maps every item of the assignment's submission
checklist to the file that satisfies it, and lists the two fields the author
still has to fill in by hand (name/student ID on the report cover, repository
link).

### What each file contributes

| File | Role |
| --- | --- |
| `tasks.py` | The four required functions, plus `draw_frame` used by the extension. No model is fitted here: every figure is drawn from arrays `main.py` already computed, so a picture cannot disagree with the model it claims to show. |
| `extension.py` | Task #4: replays the 301 saved `(W, b)` states onto one fixed probe grid and adds an animation. |
| `outputs/` | Nine deliverables (six required + three extension files). |
| `report.docx` / `report.pdf` | The written report (4 pages): figures, results, conclusion, reflections, and the contribution/reproduction checklist. Rebuilt by `python build_report.py` (needs `python-docx`, which is not part of the plotting requirements). |
| `report-latex/` | The same report as a LaTeX project (`main.tex` + `figures/`), for Overleaf: upload the folder (or `report-latex.zip`) and compile with **XeLaTeX**. |

### Figure → question it answers

| Output | Question |
| --- | --- |
| `logistic_regions.png` | Which flower wins where, for a linear model? |
| `forest_regions.png` | Same map for a tree ensemble — where do the two disagree? |
| `logistic_probabilities.png` | How confident is the linear model at every point, per species? |
| `forest_probabilities.png` | Same, for the forest — and why does it look blockier? |
| `boundary_3d.png` | Where is `P(virginica) = 0.5` in `(x₂, x₃, x₄)` space? |
| `probability_3d.png` | How does that probability vary away from the plane? |
| `learning_replay.png` | Do the boundaries rotate/shift while the classifier learns? |
| `accuracy_history.png` | When does training accuracy stop helping validation accuracy? |
| `learning_replay.gif` | The same replay, animated (epoch 0 → 300). |

### Measured results (what the figures contain)

* Task #1, validation rows only (45 flowers): logistic regression **41/45 = 91.1 %**,
  random forest **43/45 = 95.6 %**. The two models differ by two flowers, yet
  their boundaries differ in shape — the linear model cuts one diagonal, the
  forest draws an axis-aligned staircase and spends its extra capacity on
  small pockets near `x₃ ≈ 5 cm, x₄ ≈ 1.6 cm`.
* Both models lose the same handful of points in the versicolor/virginica
  overlap band, where the three probability panels are all close to 1/3.
* Task #2/#3: the binary model's `coef_` gives a plane `w₂x₂ + w₃x₃ + w₄x₄ + b = 0`;
  probability rises monotonically with the signed distance to it and saturates
  far from it.
* Task #4: validation accuracy goes 26.7 % (epoch 0) → 68.9 % (15) → 91.1 % (300),
  peaking at 95.6 % around epoch 125 and drifting down afterwards, while training
  accuracy keeps climbing to 97.1 % — mild overfitting, visible as the boundary
  settling long after the score stops improving.

### Design decisions worth knowing when reading the code

* **Units.** Tasks #2/#3 are fitted on raw centimetres (`model3`), Task #1 and the
  Task #4 replay use the `StandardScaler` fitted on the 105 training rows only.
  Mixing the two is the easiest way to get a picture that looks plausible and is wrong.
* **Class order.** Probabilities are read column-wise from `model.classes_`
  (`[0,1,2]` for the 3-class models, `[1,2]` for the binary one), never assumed.
* **One colour scale.** Every probability panel shares levels `0…1`, so panels are
  comparable; the region panels reuse one palette across both classifiers.
* **Honest discretisation.** Regions are drawn from the supplied probe grid
  (`160 × 120` for Task #1), so the visible tile edges are the grid's, not a
  smoothing artefact.

The `--completed` figures are regenerated by `python main.py --completed`; delete
`outputs/` first if you want to be sure nothing stale is left behind.

The four task links below open the original pages from the lecture. Iris is included with scikit-learn.

| Section | Lecture pages |
| --- | --- |
| Task #1 · Compare classifiers | 43–49 |
| Task #2 · Draw a 3D boundary | 50–52 |
| Task #3 · Draw 3D probabilities | 53; page 54 shows an optional overlay |
| Task #4 · Explain an extension | 55–57; page 54 gives another extension example |
| Checks and submission | 58 |

## Run the starter

Open a terminal in `project2-visualization-student`, then run:

```bash
python -m pip install -r requirements.txt
python main.py
```

The starter loads Iris through scikit-learn and runs the supplied model pipeline. It reports six unfinished plotting calls and produces no completed assignment figures yet. Task #1 calls each of its two plotting functions for two classifiers, so four required functions produce six calls.

After implementing the required functions, run:

```bash
python main.py --completed
```

This flag fails if a required plotting call still raises `NotImplementedError`. Inspect the generated figures yourself. Check the axes, colors and explanations against the figures after running it.

## Task #1

Compare **at least two classifiers** for three species using two features. The starter supplies logistic regression and random forest. Keep the same training/validation split, feature coordinates and plotting limits when comparing them.

The inputs are petal length `x₃` and petal width `x₄`, in centimeters. `X[:, 0]` contains petal length and `X[:, 1]` contains petal width. The supplied stratified split uses 105 training rows and 45 validation rows. The scaler is fitted to the training rows and reused for validation and probe coordinates.

Complete these functions in `tasks.py`.

- `plot_regions(ax, xx, yy, region, X, y)` draws the predicted class regions and the observed flowers.
- `plot_probabilities(axes, xx, yy, probabilities, class_names)` draws one probability panel per species, with a common 0–1 scale and meaningful colorbars.

With the supplied pair of classifiers, the outputs are `outputs/logistic_regions.png`, `outputs/logistic_probabilities.png`, `outputs/forest_regions.png` and `outputs/forest_probabilities.png`. Compare both the visible prediction patterns and the validation results. Match probability columns to species using the model's class order.

[Lecture · slides 43–49](task-sources/Task-1.pdf) · [Open tasks.py](tasks.py)

## Task #2

Draw a 3D view of the binary classifier's decision boundary. Complete `plot_boundary_3d(ax, model, X, y)` with the observed flowers and the plane where `P(virginica) = 0.5`.

The feature order is sepal width `x₂`, petal length `x₃`, then petal width `x₄`, all in centimeters. The supplied binary model uses versicolor and virginica and is fitted to all 100 non-setosa flowers in raw units. Explain its geometry with these same three feature axes. Describe these outputs as views of the fitted model’s geometry.

The output is `outputs/boundary_3d.png`.

[Lecture · slides 50–52](task-sources/Task-2.pdf) · [Open tasks.py](tasks.py)

## Task #3

Show how the same binary classifier's probability changes throughout the three-feature space. Complete `plot_probability_3d(ax, model, X, y)`.

A colored 3D probe grid is one valid approach. Color each probe by a named species probability, label all three feature axes and use a fixed 0–1 probability scale. Probability slices may accompany the required 3D view. The binary model's `classes_` is `[1, 2]`, corresponding to versicolor and virginica, so read its probability columns in that order.

The output is `outputs/probability_3d.png`. Page 54 demonstrates an optional overlay combining the decision plane and probability probes.

[Lecture · slide 53](task-sources/Task-3.pdf) · [Open tasks.py](tasks.py) · [Read the supplied model and data pipeline](main.py)

## Task #4

Add an explained extension that helps the reader answer a question about the classifier. Examples include combining the 3D boundary and probability view, or replaying saved classifier states as an animation.

`draw_frame(ax, state, grid, shape, X, y)` is an optional hook for a saved-state extension. Choose the functions and output filenames appropriate to your own extension. Include its output and explain what you implemented and what it makes visible.

Include your extension output alongside the six core figures and identify your contribution in the report.

For a saved-state replay, use the [saved weights and biases](data/learning_states.npz) and [accuracy history](data/learning_history.csv). Each of the 301 rows in the history records one epoch. At epoch `e`, `weights[e]` has shape `(2, 3)` and `biases[e]` has shape `(3,)`. The states take standardized petal measurements in the order `[petal length, petal width]`. Use the scaler fitted on the supplied training split.

[Lecture · slides 54–57](task-sources/Task-4.pdf) · [Open tasks.py](tasks.py)

## Report and submission

Submit your implementation, the figures for Tasks #1–3, the output for Task #4 and a report connecting your explanations to those figures.

A strong report explains the axes, units and colors, states the evaluation setup, compares the classifiers, discusses an overlap or error, explains the 3D views and identifies the student's contribution. A synthetic probe is a chosen model input. The 3D model uses all 100 binary samples for fitting, while the 2D comparison evaluates the held-out 45 flowers.

Assessment remains **code 30 + report 70**, with the agreed interview factor.
