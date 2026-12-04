"""Build project2/report.docx (Chinese report, < 5 pages, contribution in red)."""

from pathlib import Path
import shutil
import tempfile

from PIL import Image, ImageChops
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
ASSETS = Path(tempfile.mkdtemp(prefix="report-assets-"))   # rebuilt on every run
RED = RGBColor(0xB0, 0x1B, 0x1B)
GREY = RGBColor(0x59, 0x59, 0x59)
BODY = "宋体"
LATIN = "Times New Roman"


def trim(path):
    """Crop the uniform white border matplotlib leaves around a saved figure.

    The trimmed copy lives in a temporary directory; python-docx embeds the
    bytes into the package at save time, so the source PNG in outputs/ is left
    untouched and the temporary file can simply be discarded afterwards.
    """
    dst = ASSETS / Path(path).name
    img = Image.open(path).convert("RGB")
    bg = Image.new("RGB", img.size, (255, 255, 255))
    bbox = ImageChops.difference(img, bg).getbbox()
    if bbox:
        pad = max(2, img.size[0] // 200)
        box = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
               min(img.size[0], bbox[2] + pad), min(img.size[1], bbox[3] + pad))
        img.crop(box).save(dst)
    else:
        img.save(dst)
    return dst


def set_run_font(run, size=10.5, bold=False, color=None, latin=LATIN, east=BODY):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = latin
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), east)


def body(text, first_indent=True, size=10.5, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.18
    if first_indent:
        p.paragraph_format.first_line_indent = Pt(21)
    set_run_font(p.add_run(text), size=size)
    return p


def mixed(parts, first_indent=True, size=10.5):
    """Paragraph from (text, is_red) pieces."""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.18
    if first_indent:
        p.paragraph_format.first_line_indent = Pt(21)
    for text, red in parts:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=red, color=RED if red else None)
    return p


def heading(text, size=12, break_before=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.page_break_before = break_before
    set_run_font(p.add_run(text), size=size, bold=True, east="黑体")
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    set_run_font(p.add_run(text), size=9, color=GREY)
    return p


def picture(path, width_cm, center=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(trim(path)), width=Cm(width_cm))
    return p


def picture_pair(left, right, width_cm=7.4):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for cell, img in zip(table.rows[0].cells, (left, right)):
        cell.width = Cm(width_cm + 0.4)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(str(trim(img)), width=Cm(width_cm))
    return table


doc = Document()
section = doc.sections[0]
section.page_width, section.page_height = Cm(21.0), Cm(29.7)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(2.0)
section.left_margin = Cm(2.2)
section.right_margin = Cm(2.2)

normal = doc.styles["Normal"]
normal.font.name = LATIN
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY)

# ---------------------------------------------------------------- title ----
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
set_run_font(p.add_run("项目二：分类器决策几何的可视化"), size=17, bold=True, east="黑体")
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
set_run_font(p.add_run("姓名：游鸿华　　学号：2025681035　　日期：2026 年 12 月"),
             size=9.5, color=GREY)

# ------------------------------------------------------------ section 1 ----
heading("一、任务与方法")
body("本项目不训练新模型，而是把 main.py 已拟合好的分类器“画”出来。Iris 数据集中，用花瓣长 x₃、"
     "花瓣宽 x₄ 两个特征展示逻辑回归与随机森林的决策区域和逐类概率（任务一）；用萼片宽 x₂、花瓣长 x₃、"
     "花瓣宽 x₄ 三个特征展示 versicolor / virginica 二分类器的 0.5 概率平面与空间概率（任务二、三）；"
     "最后回放 301 组已保存的权重，观察边界随训练的变化（任务四）。")
body("评估设置为分层切分：105 行训练、45 行验证（random_state=42），标准化器只用训练行拟合，"
     "验证行与探针共用同一变换。三个特征的二分类模型按讲义要求直接用原始厘米值拟合全部 100 朵非 setosa 花。"
     "二维探针网格为 160×120，三维探针网格为 9×13×9，所有图片由 python main.py --completed 与 "
     "python extension.py 生成，可完整复现。")

# ------------------------------------------------------------ section 2 ----
heading("二、任务一：二维决策区域与逐类概率")
picture_pair(OUT / "logistic_regions.png", OUT / "forest_regions.png", width_cm=7.4)
caption("图 1　逻辑回归（左）与随机森林（右）的预测区域，叠放 45 朵验证花")
picture(OUT / "logistic_probabilities.png", 16.2)
caption("图 2　逻辑回归的三类概率，三个面板共用 0–1 色标，虚线为 0.5 等值线")
mixed([("结果。", True),
       ("留出的 45 朵花上，逻辑回归 41/45 = 91.1%，随机森林 43/45 = 95.6%。"
        "图 1 说明两者在花瓣长 x₃ ≈ 4.5–5.5 cm、花瓣宽 x₄ ≈ 1.2–1.7 cm 的重叠带争夺同一批样本："
        "线性模型只能用一条斜线分开两类，随机森林给出轴对齐的阶梯边界，并在 (5.0, 1.6) 附近留一个很小的“口袋”。"
        "逻辑回归的四个错误是 (5.1, 1.5)、(5.6, 1.4)、(4.5, 1.7) 三朵 virginica 被判成 versicolor，"
        "以及 (5.0, 1.7) 一朵 versicolor 被判成 virginica；随机森林只错后两朵。"
        "这一对样本本来就是互相越界的，说明 4.4 个百分点的差距来自边界形状，而不是特征信息本身。", False)])
mixed([("图 2 中概率随位置平滑变化，setosa 区域几乎没有歧义；重叠带内三个面板的概率都接近 1/3，"
        "0.5 等值线落点与图 1 的类别边界一致。随机森林的概率图呈块状，因为它输出的是叶节点类别频率，"
        "只取少数离散值。", False)])
mixed([("本人实现：", True),
       ("两个函数共用一套配色，三类概率严格共享 0–1 色标与同一组等值线层级，"
        "概率列按 model.classes_ 取用而非默认列序，因此两种模型可以直接对比。", True)])

# ------------------------------------------------------------ section 3 ----
heading("三、任务二、三：三维边界与三维概率")
picture_pair(OUT / "boundary_3d.png", OUT / "probability_3d.png", width_cm=8.2)
caption("图 3　左：P(virginica) = 0.5 的决策平面；右：9×13×9 探针网格上的同一概率")
body("拟合得到的系数为 w₂ = −0.607、w₃ = 2.795、w₄ = 2.437、b = −15.980，因此 0.5 平面即 "
     "−0.607x₂ + 2.795x₃ + 2.437x₄ − 15.980 = 0；在 (x₂, x₃) = (3.00, 5.00) 处解得 x₄ = 1.57 cm，"
     "与讲义第 52 页的示例一致。图 3 左可见 versicolor 集中在花瓣短而窄的左下区、virginica 在右上区，"
     "平面正好从两者之间穿过；图 3 右把同一模型在每个网格点的概率着色，颜色沿平面法向单调变化，"
     "两侧趋于饱和，说明概率完全由到平面的有符号距离决定。该模型在 100 个样本上准确率为 97%（错 3 朵）。")
mixed([("本人实现：", True),
       ("平面不是手动摆的，而是由 model.coef_ / intercept_ 反解 x₄ 得到，换任何一组参数都会自动更新；"
        "探针网格覆盖数据边界并留出余量，色标固定在 0–1，观测花以外圈实心点叠在探针之上。", True)])

# ------------------------------------------------------------ section 4 ----
heading("四、任务四：学习过程回放", break_before=True)
body("要回答的问题是：决策边界是一次性到位，还是训练中逐渐旋转、平移？")
picture(OUT / "learning_replay.png", 16.2)
caption("图 4　同一探针网格用第 0、15、300 轮保存的 (W, b) 重新打分，花的位置不变")
picture(OUT / "accuracy_history.png", 10.6)
caption("图 5　保存状态在训练集（105 朵）与验证集（45 朵）上的准确率")
body("利用 data/learning_states.npz 中的 301 组 (W, b) 在固定网格上重新打分，全程不重新训练，"
     "得到图 4 的三个时刻与图 5 的曲线。第 0 轮权重接近 0，边界几乎是任意方向，训练/验证准确率同为 26.7%；"
     "第 15 轮为 70.5% / 68.9%；第 300 轮为 97.1% / 91.1%。验证准确率在第 125 轮达到最高 95.6%，"
     "之后缓慢回落到 91.1%，而训练准确率继续升到 97.1%，属于轻微过拟合。图 4 中花朵始终不动，"
     "变的只是 (W, b)：边界在 0→15 轮快速转动，15 轮之后只剩小幅平移，与曲线“前陡后平”一致。"
     "配套动画 learning_replay.gif 把 61 帧连起来，可以直观看到这一过程。")
mixed([("本人实现：", True),
       ("回放逻辑与 main.py 使用同一套切分和同一个标准化器，因此图 4 的网格与图 1 完全对齐；"
        "逐帧只更换 (W, b)，避免任何“重新训练”带来的不可复现性。", True)])

# ------------------------------------------------------------ section 5 ----
heading("五、结论")
for text in [
    "同一特征子集、同一划分下，随机森林验证准确率 95.6%（43/45）高于逻辑回归 91.1%（41/45），但只差两个样本。",
    "准确率接近并不代表行为接近：逻辑回归是一条斜向直线边界，随机森林是轴对齐阶梯并带局部小口袋，后者更贴合样本，也更易碎。",
    "两个模型的错误集中在 versicolor / virginica 的重叠带，该区域三类概率彼此接近，不存在占优的一类。",
    "二分类器的 0.5 等值面是一个平面，概率随到平面的有符号距离单调变化：面附近陡变、两侧饱和。",
    "学习回放显示边界是逐步转动的：第 0 轮几乎随机（26.7%），第 15 轮 68.9%，随后缓慢收敛；"
    "验证准确率在第 125 轮见顶后回落，训练准确率仍在上升，是轻微过拟合。",
]:
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    for r in p.runs:
        set_run_font(r, size=10.5)

# ------------------------------------------------------------ section 6 ----
heading("六、体会")
for text in [
    "指标给出一个数，图给出“为什么”。91.1% 与 95.6% 听起来接近，但把两条边界叠在同一坐标系后，假设差异一目了然。",
    "可视化的坑都在细节：标准化是否一致、三轴单位、概率列与类别顺序、色标是否统一。任何一处错了，图仍然好看，含义却已经错了。",
    "三维图信息密度高但可读性受视角与遮挡限制；固定 0–1 色标、明确探针网格、用平面或切片作参照，读者才能读出结论。",
    "把“拟合”和“画图”分开、让同一份 region / probabilities 数组既用于验证又用于出图，是保证图文一致最省事的做法。",
]:
    p = doc.add_paragraph(text, style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    for r in p.runs:
        set_run_font(r, size=10.5)

# ---------------------------------------------------------- contribution ----
heading("附：本人贡献、复现与交付清单")
mixed([("报告中的全部图与代码均由本人完成：", True),
       ("tasks.py 中 plot_regions、plot_probabilities、plot_boundary_3d、plot_probability_3d 与 draw_frame "
        "五个函数，extension.py 的回放/曲线/动画脚本，README 的复现说明，以及本报告。"
        "复现命令：python -m pip install -r requirements.txt → python main.py --completed → python extension.py，"
        "输出在 outputs/。代码仓库：https://github.com/yyxbhsj/szu-python-project2-classifier-viz（GitHub 链接）。", True)], first_indent=False)

rows = [
    ("logistic_regions.png", "逻辑回归的预测区域与验证花", "任务一"),
    ("logistic_probabilities.png", "逻辑回归三类概率（共用 0–1 色标）", "任务一"),
    ("forest_regions.png", "随机森林的预测区域与验证花", "任务一"),
    ("forest_probabilities.png", "随机森林三类概率", "任务一"),
    ("boundary_3d.png", "P(virginica)=0.5 的三维平面", "任务二"),
    ("probability_3d.png", "三维探针网格上的 P(virginica)", "任务三"),
    ("learning_replay.png", "第 0/15/300 轮状态的区域回放", "任务四"),
    ("accuracy_history.png", "训练/验证准确率随轮次变化", "任务四"),
    ("learning_replay.gif", "上述回放的 61 帧动画", "任务四"),
]
table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER
header = table.rows[0].cells
for cell, text in zip(header, ("输出文件（outputs/）", "内容", "对应任务")):
    cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(cell.paragraphs[0].add_run(text), size=9, bold=True)
for name, what, task in rows:
    cells = table.add_row().cells
    for cell, text, align in ((cells[0], name, WD_ALIGN_PARAGRAPH.LEFT),
                              (cells[1], what, WD_ALIGN_PARAGRAPH.LEFT),
                              (cells[2], task, WD_ALIGN_PARAGRAPH.CENTER)):
        cell.paragraphs[0].alignment = align
        cell.paragraphs[0].paragraph_format.space_after = Pt(0)
        set_run_font(cell.paragraphs[0].add_run(text), size=8.5)

doc.save(ROOT / "report.docx")
shutil.rmtree(ASSETS, ignore_errors=True)
print("saved", ROOT / "report.docx")
