from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "challenge_demo_presentation.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

BG = RGBColor(245, 241, 232)
NAVY = RGBColor(24, 49, 78)
TEAL = RGBColor(18, 96, 88)
AMBER = RGBColor(150, 91, 28)
TEXT = RGBColor(56, 56, 56)
MUTED = RGBColor(124, 103, 77)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(223, 214, 198)
BLUE_PANEL = RGBColor(230, 238, 247)
SAND_PANEL = RGBColor(240, 233, 221)
GREEN_PANEL = RGBColor(227, 241, 235)
FOOTER = RGBColor(33, 61, 96)


def set_background(slide) -> None:
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG


def add_textbox(slide, left, top, width, height, text, font_size=20, bold=False, color=TEXT, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    p = frame.paragraphs[0]
    p.text = text
    p.alignment = align
    run = p.runs[0]
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Microsoft YaHei"
    return box


def add_bullets(slide, left, top, width, height, items, font_size=15, color=TEXT, bullet_char="•"):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.word_wrap = True
    frame.clear()
    for i, item in enumerate(items):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = f"{bullet_char} {item}"
        p.alignment = PP_ALIGN.LEFT
        run = p.runs[0] if p.runs else p.add_run()
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
        run.font.name = "Microsoft YaHei"
    return box


def add_panel(slide, left, top, width, height, fill_rgb, line_rgb=BORDER):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    shape.line.color.rgb = line_rgb
    shape.line.width = Pt(1)
    return shape


def add_header(slide, title: str, subtitle: str) -> None:
    add_textbox(slide, Inches(0.6), Inches(0.34), Inches(10.0), Inches(0.55), title, font_size=24, bold=True, color=NAVY)
    add_textbox(slide, Inches(0.62), Inches(0.9), Inches(9.3), Inches(0.25), subtitle, font_size=11, color=MUTED)


def add_footer(slide, text: str) -> None:
    footer = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(6.78), Inches(12.12), Inches(0.4))
    footer.fill.solid()
    footer.fill.fore_color.rgb = FOOTER
    footer.line.color.rgb = FOOTER
    add_textbox(slide, Inches(0.9), Inches(6.87), Inches(11.5), Inches(0.16), text, font_size=12, color=WHITE, align=PP_ALIGN.CENTER)


def slide_cover(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_textbox(
        slide,
        Inches(0.75),
        Inches(0.85),
        Inches(8.2),
        Inches(1.2),
        "智检数析\n基于 Smartbi 的制造业质检数据智能分析与预警平台",
        font_size=24,
        bold=True,
        color=NAVY,
    )
    add_textbox(
        slide,
        Inches(0.78),
        Inches(2.02),
        Inches(8.0),
        Inches(0.36),
        "2026年度中国青年科技创新“揭榜挂帅”擂台赛学生赛道项目展示",
        font_size=13,
        color=MUTED,
    )

    add_panel(slide, Inches(0.8), Inches(2.95), Inches(3.8), Inches(1.18), BLUE_PANEL)
    add_textbox(slide, Inches(1.05), Inches(3.25), Inches(3.0), Inches(0.2), "高校：__________", font_size=16, bold=True, color=NAVY)
    add_textbox(slide, Inches(1.05), Inches(3.6), Inches(3.0), Inches(0.2), "团队：__________", font_size=16, color=NAVY)

    add_panel(slide, Inches(4.85), Inches(2.95), Inches(3.4), Inches(1.18), SAND_PANEL)
    add_textbox(slide, Inches(5.12), Inches(3.25), Inches(2.7), Inches(0.2), "导师：__________", font_size=16, bold=True, color=AMBER)
    add_textbox(slide, Inches(5.12), Inches(3.6), Inches(2.7), Inches(0.2), "方向：AI驱动的数据创新平台", font_size=14, color=AMBER)

    add_panel(slide, Inches(8.65), Inches(1.1), Inches(3.55), Inches(4.95), WHITE)
    add_textbox(slide, Inches(8.95), Inches(1.42), Inches(2.6), Inches(0.25), "项目关键词", font_size=18, bold=True, color=TEAL)
    add_bullets(
        slide,
        Inches(9.0),
        Inches(1.82),
        Inches(2.7),
        Inches(1.7),
        ["Smartbi 平台", "工业视觉质检", "数据结构化", "质量分析看板", "异常预警"],
        font_size=15,
    )
    add_textbox(
        slide,
        Inches(8.95),
        Inches(4.0),
        Inches(2.7),
        Inches(1.25),
        "一句话概括：\n将视觉缺陷识别结果沉淀为质量数据资产，并依托 Smartbi 完成智能分析与预警。",
        font_size=14,
        color=TEXT,
    )
    add_footer(slide, "从缺陷识别走向数据分析与质量预警，提升制造业质量管理数字化能力")


def slide_problem(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "业务痛点与项目切入点", "项目重点不再是单一检测算法，而是围绕质量数据构建分析平台")

    add_panel(slide, Inches(0.75), Inches(1.48), Inches(5.7), Inches(4.95), WHITE)
    add_textbox(slide, Inches(1.0), Inches(1.78), Inches(2.2), Inches(0.28), "制造业质检痛点", font_size=18, bold=True, color=AMBER)
    add_bullets(
        slide,
        Inches(1.05),
        Inches(2.2),
        Inches(5.0),
        Inches(2.15),
        [
            "人工巡检效率不稳定，漏检和误检问题明显。",
            "缺陷数据散落在图片、纸面记录和 Excel 中，难以沉淀为统一资产。",
            "缺少趋势监测和异常批次识别能力，问题多停留在事后发现。",
            "管理层难以通过统一平台掌握缺陷类别分布和复检效率。",
        ],
        font_size=14,
    )
    add_textbox(slide, Inches(1.0), Inches(4.85), Inches(2.2), Inches(0.28), "项目切入点", font_size=18, bold=True, color=AMBER)
    add_textbox(
        slide,
        Inches(1.0),
        Inches(5.2),
        Inches(4.95),
        Inches(0.88),
        "以工业表面缺陷检测作为数据入口，用 Smartbi 承接后续的质量趋势分析、异常预警和管理决策支持，形成平台化闭环。",
        font_size=14,
        color=TEXT,
    )

    add_panel(slide, Inches(6.8), Inches(1.48), Inches(5.75), Inches(4.95), WHITE)
    add_textbox(slide, Inches(7.08), Inches(1.78), Inches(2.5), Inches(0.28), "为什么要这样整改", font_size=18, bold=True, color=TEAL)
    add_bullets(
        slide,
        Inches(7.14),
        Inches(2.2),
        Inches(4.9),
        Inches(2.0),
        [
            "更贴合比赛对 Smartbi 和数据创新应用的要求。",
            "将“YOLO Demo”升级为“质检数据平台”，提升作品完成度。",
            "强化业务价值表达，避免仅停留在算法演示层面。",
        ],
        font_size=14,
    )
    add_textbox(slide, Inches(7.08), Inches(4.7), Inches(2.3), Inches(0.28), "目标缺陷类型", font_size=18, bold=True, color=TEAL)
    add_bullets(
        slide,
        Inches(7.14),
        Inches(5.08),
        Inches(4.5),
        Inches(0.9),
        ["划痕", "裂纹", "污渍", "凹陷", "缺件"],
        font_size=14,
    )
    add_footer(slide, "项目表达重点：真实痛点、数据闭环、平台价值、量化提升")


def slide_solution(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "系统架构与技术路线", "形成“图像采集 - 缺陷检测 - 数据结构化 - Smartbi分析 - 质量预警”的完整闭环")

    add_panel(slide, Inches(0.75), Inches(1.48), Inches(12.0), Inches(1.08), BLUE_PANEL)
    add_textbox(slide, Inches(1.0), Inches(1.84), Inches(11.4), Inches(0.24), "图像采集  →  YOLO检测  →  结果结构化  →  Smartbi看板  →  异常预警  →  管理决策", font_size=20, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    cols = [
        ("数据入口", "采集工业产品表面图像，形成基础缺陷样本与标注数据。", BLUE_PANEL, NAVY),
        ("智能识别", "基于 Ultralytics YOLO 识别缺陷类别、位置和置信度。", SAND_PANEL, AMBER),
        ("数据治理", "输出批次、产线、时间、缺陷类型、数量等结构化字段。", GREEN_PANEL, TEAL),
        ("平台分析", "在 Smartbi 中构建趋势、分布、批次和效率分析看板。", SAND_PANEL, AMBER),
        ("决策预警", "结合阈值或后续 AI 分析实现质量异常识别和预警提示。", BLUE_PANEL, NAVY),
    ]
    lefts = [0.82, 3.22, 5.62, 8.02, 10.42]
    for left, (title, body, fill, color) in zip(lefts, cols):
        add_panel(slide, Inches(left), Inches(3.0), Inches(2.1), Inches(2.75), fill)
        add_textbox(slide, Inches(left + 0.12), Inches(3.24), Inches(1.84), Inches(0.28), title, font_size=16, bold=True, color=color, align=PP_ALIGN.CENTER)
        add_textbox(slide, Inches(left + 0.14), Inches(3.75), Inches(1.78), Inches(1.6), body, font_size=13, color=TEXT)

    add_footer(slide, "YOLO 负责识别，Smartbi 负责分析与管理价值呈现")


def slide_dashboard(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "Smartbi 看板设计与平台价值", "通过 BI 看板把检测结果转化为可视化质量洞察")

    dashboard_cards = [
        ("质量总览", "展示检测总量、缺陷总数、平均缺陷率、复检数量和预警等级。", NAVY),
        ("缺陷分布", "呈现不同缺陷类型占比及其变化趋势，支撑质量问题定位。", TEAL),
        ("批次异常", "对比不同批次和产线波动，识别异常质量波动来源。", AMBER),
        ("复检效率", "分析 AI 辅助前后的复检数量与效率差异，体现业务收益。", TEAL),
    ]
    lefts = [0.82, 6.62, 0.82, 6.62]
    tops = [1.6, 1.6, 4.0, 4.0]
    for (title, body, color), left, top in zip(dashboard_cards, lefts, tops):
        add_panel(slide, Inches(left), Inches(top), Inches(5.55), Inches(1.9), WHITE)
        add_textbox(slide, Inches(left + 0.22), Inches(top + 0.2), Inches(2.0), Inches(0.25), title, font_size=18, bold=True, color=color)
        add_textbox(slide, Inches(left + 0.22), Inches(top + 0.62), Inches(4.9), Inches(0.82), body, font_size=14, color=TEXT)
        add_textbox(slide, Inches(left + 3.95), Inches(top + 1.36), Inches(1.2), Inches(0.18), "建议放 Smartbi 截图", font_size=10, color=MUTED, align=PP_ALIGN.RIGHT)

    add_footer(slide, "平台价值核心：让缺陷数据从“看见问题”变成“分析问题、预警问题、管理问题”")


def slide_result_plan(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_background(slide)
    add_header(slide, "阶段性成果、量化指标与后续计划", "围绕评审建议，补强真实数据、硬指标和展示闭环")

    add_panel(slide, Inches(0.75), Inches(1.52), Inches(5.8), Inches(4.95), WHITE)
    add_textbox(slide, Inches(1.0), Inches(1.82), Inches(2.2), Inches(0.28), "已完成整改", font_size=18, bold=True, color=AMBER)
    add_bullets(
        slide,
        Inches(1.05),
        Inches(2.18),
        Inches(5.0),
        Inches(1.9),
        [
            "项目主线已重构为 Smartbi 质检数据分析平台。",
            "已补项目方案、成果展示页、单页文案和完整答辩 PPT。",
            "已设计检测结果表、质量分析表和 Smartbi 看板方案。",
        ],
        font_size=14,
    )
    add_textbox(slide, Inches(1.0), Inches(4.45), Inches(2.2), Inches(0.28), "待补关键指标", font_size=18, bold=True, color=AMBER)
    add_bullets(
        slide,
        Inches(1.05),
        Inches(4.82),
        Inches(5.0),
        Inches(1.25),
        ["准确率 / 漏检率 / 误检率", "单张图像推理耗时", "人工复核效率提升比例", "Smartbi 看板截图或录屏"],
        font_size=14,
    )

    add_panel(slide, Inches(6.8), Inches(1.52), Inches(5.75), Inches(4.95), WHITE)
    add_textbox(slide, Inches(7.08), Inches(1.82), Inches(2.2), Inches(0.28), "下一步计划", font_size=18, bold=True, color=TEAL)
    add_bullets(
        slide,
        Inches(7.14),
        Inches(2.18),
        Inches(4.95),
        Inches(2.25),
        [
            "补充 3 到 5 类真实或公开工业缺陷样本并完成标注。",
            "跑通模型检测流程，输出结果表和 summary.json。",
            "将检测结果导入 Smartbi，完成看板制作与截图。",
            "回填量化指标，完善 3 分钟答辩视频脚本。",
        ],
        font_size=14,
    )
    add_textbox(
        slide,
        Inches(7.08),
        Inches(5.02),
        Inches(4.85),
        Inches(0.78),
        "冲奖关键不再是“能不能识别缺陷”，而是能否证明平台化数据价值和可量化成效。",
        font_size=14,
        color=TEXT,
    )
    add_footer(slide, "整改方向已经明确，接下来重点是补数据、补指标、补 Smartbi 实际展示")


def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    slide_cover(prs)
    slide_problem(prs)
    slide_solution(prs)
    slide_dashboard(prs)
    slide_result_plan(prs)
    return prs


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs = build_presentation()
    prs.save(OUTPUT)
    print(f"Saved PPT to: {OUTPUT}")


if __name__ == "__main__":
    main()
