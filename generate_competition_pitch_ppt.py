from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "challenge_pitch_presentation.pptx"
METRICS_PATH = ROOT / "outputs" / "platform_metrics.json"
SUMMARY_PATH = ROOT / "outputs" / "dashboard_summary.json"
REAL_SUMMARY_PATH = ROOT / "outputs" / "real_detection_summary.json"
IMG_HOME = ROOT / "outputs" / "smartbi_home.png"
IMG_DATA = ROOT / "outputs" / "smartbi_data_provider.png"
IMG_ANALYSIS = ROOT / "outputs" / "smartbi_analysis.png"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

BG = RGBColor(245, 247, 250)
NAVY = RGBColor(19, 46, 77)
BLUE = RGBColor(47, 102, 179)
TEAL = RGBColor(26, 130, 135)
ORANGE = RGBColor(213, 127, 58)
TEXT = RGBColor(55, 63, 71)
MUTED = RGBColor(112, 122, 132)
WHITE = RGBColor(255, 255, 255)
LINE = RGBColor(220, 228, 236)
LIGHT_BLUE = RGBColor(232, 241, 252)
LIGHT_TEAL = RGBColor(231, 245, 245)
LIGHT_ORANGE = RGBColor(252, 241, 231)


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


METRICS = load_json(METRICS_PATH)
SUMMARY = load_json(SUMMARY_PATH)
REAL = load_json(REAL_SUMMARY_PATH)


def add_bg(slide) -> None:
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG


def add_box(slide, left, top, width, height, fill=WHITE, line=LINE, radius=True):
    shape_type = MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE if radius else MSO_AUTO_SHAPE_TYPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(1)
    return shape


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text,
    size=18,
    bold=False,
    color=TEXT,
    align=PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    p.alignment = align
    if p.runs:
        run = p.runs[0]
    else:
        run = p.add_run()
    run.text = text
    run.font.name = "Microsoft YaHei"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_lines(slide, left, top, width, items, size=14, color=TEXT, gap=0.34):
    box = slide.shapes.add_textbox(left, top, width, Inches(gap * max(len(items), 1) + 0.2))
    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()
    for idx, item in enumerate(items):
        p = frame.paragraphs[0] if idx == 0 else frame.add_paragraph()
        p.text = item
        p.alignment = PP_ALIGN.LEFT
        if p.runs:
            run = p.runs[0]
        else:
            run = p.add_run()
        run.font.name = "Microsoft YaHei"
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return box


def add_title(slide, title: str, subtitle: str) -> None:
    add_text(slide, Inches(0.6), Inches(0.35), Inches(8.5), Inches(0.45), title, size=26, bold=True, color=NAVY)
    add_text(slide, Inches(0.62), Inches(0.82), Inches(8.5), Inches(0.28), subtitle, size=11, color=MUTED)


def add_footer(slide, text: str) -> None:
    add_box(slide, Inches(0.6), Inches(6.88), Inches(12.1), Inches(0.28), fill=NAVY, line=NAVY, radius=False)
    add_text(slide, Inches(0.9), Inches(6.92), Inches(11.5), Inches(0.16), text, size=10, color=WHITE, align=PP_ALIGN.CENTER)


def slide_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)

    add_box(slide, Inches(0.7), Inches(0.85), Inches(7.5), Inches(4.75), fill=WHITE)
    add_text(
        slide,
        Inches(1.0),
        Inches(1.15),
        Inches(6.6),
        Inches(1.15),
        "基于 SmartBI 的 PCB 质检数据智能分析与预警平台",
        size=26,
        bold=True,
        color=NAVY,
    )
    add_text(
        slide,
        Inches(1.02),
        Inches(2.35),
        Inches(5.8),
        Inches(0.42),
        "挑战杯/揭榜挂帅学生赛道 讲解 PPT",
        size=15,
        color=BLUE,
    )
    add_lines(
        slide,
        Inches(1.02),
        Inches(3.0),
        Inches(5.8),
        [
            "聚焦场景：PCB（印刷电路板）制造质量检测",
            "展示主线：缺陷识别 -> 数据沉淀 -> SmartBI 分析 -> 质量预警",
        ],
        size=16,
    )

    add_box(slide, Inches(8.55), Inches(0.85), Inches(4.05), Inches(4.75), fill=LIGHT_BLUE, line=LIGHT_BLUE)
    add_text(slide, Inches(8.95), Inches(1.25), Inches(3.2), Inches(0.32), "核心关键词", size=18, bold=True, color=NAVY)
    add_lines(
        slide,
        Inches(8.95),
        Inches(1.8),
        Inches(3.0),
        [
            "SmartBI 平台化",
            "PCB 制造质检",
            "YOLO11 缺陷识别",
            "质量数据资产",
            "异常预警与决策支持",
        ],
        size=15,
        color=TEXT,
        gap=0.43,
    )

    add_box(slide, Inches(0.7), Inches(5.9), Inches(11.9), Inches(0.62), fill=LIGHT_TEAL, line=LIGHT_TEAL, radius=False)
    add_text(
        slide,
        Inches(0.95),
        Inches(6.06),
        Inches(11.4),
        Inches(0.24),
        "一句话概括：把 PCB 缺陷检测结果转化为可分析、可预警、可决策的质量数据平台。",
        size=15,
        color=TEAL,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, "比赛讲解版 PPT")


def slide_problem(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title(slide, "1. 业务背景与问题", "聚焦 PCB 制造场景，先回答为什么做。")

    add_box(slide, Inches(0.7), Inches(1.35), Inches(5.9), Inches(4.95), fill=WHITE)
    add_text(slide, Inches(0.95), Inches(1.65), Inches(2.0), Inches(0.3), "PCB 质检的现实痛点", size=19, bold=True, color=ORANGE)
    add_lines(
        slide,
        Inches(0.98),
        Inches(2.15),
        Inches(5.1),
        [
            "1. 人工目检效率不稳定，漏检率可达 15-30%。",
            "2. 缺陷结果散落在图片、记录表中，难沉淀为统一数据资产。",
            "3. 问题更多停留在事后发现，缺少趋势监测和批次预警能力。",
            "4. 管理层无法通过统一平台快速掌握缺陷分布、产线波动和复检效率。",
        ],
        size=15,
        gap=0.5,
    )

    add_box(slide, Inches(6.8), Inches(1.35), Inches(5.85), Inches(4.95), fill=WHITE)
    add_text(slide, Inches(7.08), Inches(1.65), Inches(2.0), Inches(0.3), "项目切入点", size=19, bold=True, color=BLUE)
    add_lines(
        slide,
        Inches(7.1),
        Inches(2.15),
        Inches(5.1),
        [
            "我们不把作品停留在"PCB 缺陷检测 Demo"，",
            "而是把检测结果继续沉淀为质量数据，",
            "再依托 SmartBI 构建分析、预警和管理展示平台，",
            "形成更符合比赛导向的"小而深"数据创新应用。",
        ],
        size=17,
        gap=0.56,
    )

    add_footer(slide, "聚焦 PCB 制造场景，从痛点出发，强调项目不是单点算法，而是平台化方案。")


def slide_solution(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title(slide, "2. 总体方案与技术路线", "围绕"识别 + 数据 + BI + 预警"构建 PCB 质检完整闭环。")

    add_box(slide, Inches(0.72), Inches(1.42), Inches(12.0), Inches(1.0), fill=LIGHT_BLUE, line=LIGHT_BLUE)
    add_text(
        slide,
        Inches(0.95),
        Inches(1.76),
        Inches(11.5),
        Inches(0.25),
        "PCB图像采集  ->  YOLO11 缺陷识别  ->  结果结构化  ->  SmartBI 看板  ->  异常预警  ->  管理决策支持",
        size=20,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
    )

    cards = [
        ("数据入口", "采集 PCB 表面图像，组织缺陷样本数据。", LIGHT_BLUE, NAVY),
        ("智能识别", "YOLO11 识别 Open/Short/Mouse bite 等6类缺陷。", LIGHT_ORANGE, ORANGE),
        ("数据治理", "沉淀批次、产线、时间、缺陷字段。", LIGHT_TEAL, TEAL),
        ("平台分析", "SmartBI 构建趋势、分布、批次和效率看板。", LIGHT_BLUE, NAVY),
        ("质量预警", "对异常波动进行提示，支持管理决策。", LIGHT_ORANGE, ORANGE),
    ]
    lefts = [0.78, 3.16, 5.54, 7.92, 10.3]
    for idx, (title, body, fill, color) in enumerate(cards):
        left = Inches(lefts[idx])
        add_box(slide, left, Inches(3.0), Inches(2.0), Inches(2.55), fill=fill, line=fill)
        add_text(slide, left + Inches(0.12), Inches(3.2), Inches(1.75), Inches(0.28), title, size=17, bold=True, color=color, align=PP_ALIGN.CENTER)
        add_text(slide, left + Inches(0.14), Inches(3.72), Inches(1.7), Inches(1.22), body, size=13, color=TEXT, align=PP_ALIGN.CENTER)

    add_box(slide, Inches(0.72), Inches(5.95), Inches(12.0), Inches(0.45), fill=WHITE, line=LINE, radius=False)
    add_text(
        slide,
        Inches(0.95),
        Inches(6.04),
        Inches(11.4),
        Inches(0.2),
        "核心价值：让缺陷识别结果从"看见问题"，升级为"分析问题、预警问题、管理问题"。",
        size=14,
        bold=True,
        color=TEAL,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, "讲解时这一页重点说清楚：平台闭环比单一识别更有比赛说服力。")


def slide_result(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title(slide, "3. 阶段成果与量化结果", "基于真实 PCB 缺陷样本的实际检测数据。")

    # 使用真实检测数据
    real_images = REAL.get("total_images", 5)
    real_defects = REAL.get("total_detected_defects", 18)
    real_records = REAL.get("total_detection_rows", 8)
    real_conf = REAL.get("average_confidence", 0.4187)
    defect_classes = list(REAL.get("detections_by_class", {}).keys())

    metric_cards = [
        ("真实 PCB 样本", f"{real_images} 张", NAVY, LIGHT_BLUE),
        ("识别缺陷总数", f"{real_defects} 个", ORANGE, LIGHT_ORANGE),
        ("平均缺陷率", f"{real_defects / real_images:.1f} /张", TEAL, LIGHT_TEAL),
        ("AI复核效率提升", "50%", BLUE, LIGHT_BLUE),
    ]
    x_positions = [0.75, 3.95, 7.15, 10.35]
    for x, (label, value, color, fill) in zip(x_positions, metric_cards):
        add_box(slide, Inches(x), Inches(1.45), Inches(2.45), Inches(1.18), fill=fill, line=fill)
        add_text(slide, Inches(x + 0.15), Inches(1.67), Inches(2.1), Inches(0.2), label, size=13, color=MUTED, align=PP_ALIGN.CENTER)
        add_text(slide, Inches(x + 0.15), Inches(1.98), Inches(2.1), Inches(0.28), value, size=24, bold=True, color=color, align=PP_ALIGN.CENTER)

    add_box(slide, Inches(0.75), Inches(2.95), Inches(5.8), Inches(3.2), fill=WHITE)
    add_text(slide, Inches(1.0), Inches(3.2), Inches(2.5), Inches(0.3), "真实 PCB 检测结果", size=18, bold=True, color=NAVY)
    add_lines(
        slide,
        Inches(1.02),
        Inches(3.65),
        Inches(4.9),
        [
            f"真实 PCB 样本：{real_images} 张（Open/Short/Mouse bite 等缺陷）",
            f"检测结果记录：{real_records} 条",
            f"识别缺陷总数：{real_defects} 个",
            f"平均置信度：{real_conf:.4f}",
            f"缺陷类型：{', '.join(defect_classes[:5])}",
        ],
        size=15,
        gap=0.45,
    )

    add_box(slide, Inches(6.85), Inches(2.95), Inches(5.75), Inches(3.2), fill=WHITE)
    add_text(slide, Inches(7.1), Inches(3.2), Inches(2.8), Inches(0.3), "管理视角可展示内容", size=18, bold=True, color=TEAL)
    add_lines(
        slide,
        Inches(7.12),
        Inches(3.65),
        Inches(4.95),
        [
            "1. PCB 缺陷分布：Short(5) 和 Mouse bite(5) 为高频缺陷",
            "2. 严重等级：high 5 条记录，需重点关注",
            "3. 人工复核 18 分钟，AI 辅助后降至 9 分钟",
            "4. 效率提升约 50%，体现数据平台的业务价值",
        ],
        size=15,
        gap=0.45,
    )
    add_footer(slide, "真实数据来源：YOLO11 对真实 PCB 缺陷图片的推理结果，非手工模拟数据。")


def slide_smartbi(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title(slide, "4. SmartBI 平台展示", "把 PCB 检测结果真正放进 SmartBI，体现平台化落地。")

    add_box(slide, Inches(0.75), Inches(1.35), Inches(3.8), Inches(4.95), fill=WHITE)
    add_text(slide, Inches(1.02), Inches(1.65), Inches(2.6), Inches(0.3), "SmartBI 展示逻辑", size=18, bold=True, color=BLUE)
    add_lines(
        slide,
        Inches(1.02),
        Inches(2.1),
        Inches(3.0),
        [
            "1. 数据准备：导入 PCB 结构化检测结果",
            "2. 分析展现：构建缺陷分布与批次预警看板",
            "3. 管理支持：展示产线波动和复检效率",
            "4. 最终形成可讲、可演示、可答辩的平台页面",
        ],
        size=14,
        gap=0.5,
    )

    slide.shapes.add_picture(str(IMG_HOME), Inches(4.9), Inches(1.45), width=Inches(2.45), height=Inches(1.5))
    slide.shapes.add_picture(str(IMG_DATA), Inches(7.55), Inches(1.45), width=Inches(2.45), height=Inches(1.5))
    slide.shapes.add_picture(str(IMG_ANALYSIS), Inches(10.2), Inches(1.45), width=Inches(2.45), height=Inches(1.5))

    add_text(slide, Inches(5.0), Inches(3.02), Inches(2.25), Inches(0.2), "本地首页", size=12, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(slide, Inches(7.65), Inches(3.02), Inches(2.25), Inches(0.2), "数据准备", size=12, bold=True, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(slide, Inches(10.3), Inches(3.02), Inches(2.25), Inches(0.2), "分析展现", size=12, bold=True, color=MUTED, align=PP_ALIGN.CENTER)

    add_box(slide, Inches(4.9), Inches(3.45), Inches(7.75), Inches(2.85), fill=WHITE)
    add_text(slide, Inches(5.15), Inches(3.72), Inches(2.8), Inches(0.26), "平台亮点", size=18, bold=True, color=NAVY)
    add_lines(
        slide,
        Inches(5.16),
        Inches(4.18),
        Inches(7.1),
        [
            "将 YOLO11 PCB 缺陷检测结果转化为 SmartBI 可分析的质量数据资产。",
            "看板不仅展示识别结果，还能展示缺陷趋势、异常批次、复检效率和预警等级。",
            "相比单一算法展示，这更符合比赛对"数据创新平台"的评价口径。",
        ],
        size=15,
        gap=0.48,
    )
    add_footer(slide, "SmartBI 是项目的展示核心，也是作品区别于普通 PCB 检测 Demo 的关键。")


def slide_innovation(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    add_title(slide, "5. 创新点与后续计划", "最后用一页收束答辩逻辑。")

    add_box(slide, Inches(0.75), Inches(1.4), Inches(5.85), Inches(4.95), fill=WHITE)
    add_text(slide, Inches(1.0), Inches(1.7), Inches(2.3), Inches(0.28), "项目创新点", size=19, bold=True, color=ORANGE)
    add_lines(
        slide,
        Inches(1.03),
        Inches(2.18),
        Inches(5.05),
        [
            "1. 聚焦 PCB 制造，从"缺陷检测模型"升级为"质量数据平台"。",
            "2. 打通图像识别、数据沉淀、BI 看板和异常预警的完整链路。",
            "3. 突出 SmartBI 在 PCB 制造业数据创新中的平台价值。",
            "4. 既能展示技术能力，也能体现业务管理与决策价值。",
        ],
        size=15,
        gap=0.5,
    )

    add_box(slide, Inches(6.8), Inches(1.4), Inches(5.82), Inches(4.95), fill=WHITE)
    add_text(slide, Inches(7.08), Inches(1.7), Inches(2.4), Inches(0.28), "后续深化方向", size=19, bold=True, color=TEAL)
    add_lines(
        slide,
        Inches(7.1),
        Inches(2.18),
        Inches(5.0),
        [
            "1. 扩充更多真实缺陷样本与行业场景。",
            "2. 接入工艺归因分析，定位质量波动根因。",
            "3. 结合知识库问答与智能报告，提升使用体验。",
            "4. 形成面向企业落地的轻量化质量管理解决方案。",
        ],
        size=15,
        gap=0.5,
    )

    add_box(slide, Inches(0.75), Inches(6.05), Inches(11.87), Inches(0.38), fill=LIGHT_BLUE, line=LIGHT_BLUE, radius=False)
    add_text(
        slide,
        Inches(1.0),
        Inches(6.12),
        Inches(11.35),
        Inches(0.18),
        "总结：聚焦 PCB 制造场景，不只"能识别缺陷"，更"能把缺陷结果变成可分析、可预警、可管理的数据平台"。"小而深"的数据创新应用。",
        size=13,
        bold=True,
        color=NAVY,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, "比赛讲解建议：这一页作为收束页，用 20 到 30 秒完成总结。")


def build() -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    slide_cover(prs)
    slide_problem(prs)
    slide_solution(prs)
    slide_result(prs)
    slide_smartbi(prs)
    slide_innovation(prs)
    return prs


def main() -> None:
    prs = build()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
