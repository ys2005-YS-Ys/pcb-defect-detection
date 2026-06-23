from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "demo_video_assets"
FRAMES_DIR = OUTPUT_DIR / "frames"
AUDIO_PATH = OUTPUT_DIR / "demo_audio.wav"
SCRIPT_PATH = OUTPUT_DIR / "demo_script.txt"
FILELIST_PATH = OUTPUT_DIR / "frames_concat.txt"
VIDEO_PATH = PROJECT_ROOT / "outputs" / "challenge_demo_showcase_video.mp4"
FFMPEG = Path(r"C:\Users\23820\CodeBuddy\20260604113339\node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe")

REAL_SUMMARY_PATH = PROJECT_ROOT / "outputs" / "real_detection_summary.json"
DASHBOARD_SUMMARY_PATH = PROJECT_ROOT / "outputs" / "dashboard_summary.json"
SMARTBI_HOME = PROJECT_ROOT / "outputs" / "smartbi_home.png"
SMARTBI_ANALYSIS = PROJECT_ROOT / "outputs" / "smartbi_analysis.png"
REAL_PREDICT_DIR = PROJECT_ROOT / "outputs" / "real_pcb_predict"

CANVAS = (1920, 1080)
BG = "#eef3f8"
INK = "#18314e"
SUB = "#5f6f86"
ACCENT = "#1d5f73"
CARD = "#ffffff"
LINE = "#d8e1ec"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf" if bold else "C:/Windows/Fonts/simsun.ttc",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


TITLE_FONT = font(52, bold=True)
H2_FONT = font(34, bold=True)
BODY_FONT = font(24)
SMALL_FONT = font(20)
METRIC_FONT = font(44, bold=True)


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 28, fill: str = CARD) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=LINE, width=2)


def paste_fit(canvas: Image.Image, path: Path, box: tuple[int, int, int, int]) -> None:
    image = Image.open(path).convert("RGB")
    bw = box[2] - box[0]
    bh = box[3] - box[1]
    scale = min(bw / image.width, bh / image.height)
    size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
    image = image.resize(size)
    x = box[0] + (bw - size[0]) // 2
    y = box[1] + (bh - size[1]) // 2
    canvas.paste(image, (x, y))


def draw_multiline(draw: ImageDraw.ImageDraw, text: str, pos: tuple[int, int], fnt: ImageFont.ImageFont, fill: str, spacing: int = 10) -> None:
    draw.multiline_text(pos, text, font=fnt, fill=fill, spacing=spacing)


def make_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", CANVAS, BG)
    draw = ImageDraw.Draw(image)
    draw.ellipse((1400, -120, 1880, 360), fill="#dbeaf0")
    draw.ellipse((1520, 760, 1960, 1180), fill="#dde9f6")
    return image, draw


def slide_cover() -> Image.Image:
    image, draw = make_canvas()
    rounded(draw, (90, 90, 1830, 990), radius=36)
    draw.text((150, 150), "工业质检系统演示", font=TITLE_FONT, fill=INK)
    draw.text((150, 240), "基于 YOLO 缺陷识别 + SmartBI 质量分析看板", font=H2_FONT, fill=ACCENT)
    copy = (
        "本视频按真实演示流程展示项目能力：\n"
        "1. 缺陷图片输入与自动识别\n"
        "2. 结果结构化汇总与质量统计\n"
        "3. SmartBI 看板联动分析与预警\n"
        "4. 形成可答辩、可展示的参赛作品"
    )
    draw_multiline(draw, copy, (150, 340), BODY_FONT, SUB, spacing=18)
    draw.text((150, 710), "适用于“挑战杯 / 揭榜挂帅”答辩中的系统演示环节", font=BODY_FONT, fill=INK)
    return image


def slide_detection(real_summary: dict) -> Image.Image:
    image, draw = make_canvas()
    draw.text((110, 90), "1. 真实缺陷识别演示", font=TITLE_FONT, fill=INK)
    rounded(draw, (90, 180, 940, 980))
    rounded(draw, (980, 180, 1830, 980))
    predict_images = sorted(REAL_PREDICT_DIR.glob("*.jpg"))
    if predict_images:
        paste_fit(image, predict_images[0], (120, 230, 910, 760))
        if len(predict_images) > 1:
            paste_fit(image, predict_images[1], (120, 780, 500, 950))
        if len(predict_images) > 2:
            paste_fit(image, predict_images[2], (530, 780, 910, 950))
    draw.text((1010, 230), "模型输出摘要", font=H2_FONT, fill=ACCENT)
    metrics = [
        f"检测图片数：{real_summary['total_images']}",
        f"检测框总数：{real_summary['total_detection_rows']}",
        f"识别缺陷数：{real_summary['total_detected_defects']}",
        f"平均置信度：{real_summary['average_confidence']:.2f}",
    ]
    y = 310
    for item in metrics:
        draw.text((1020, y), item, font=BODY_FONT, fill=INK)
        y += 66
    draw.text((1010, 590), "缺陷类别分布", font=H2_FONT, fill=ACCENT)
    y = 660
    for key, value in real_summary["detections_by_class"].items():
        draw.text((1020, y), f"{key}: {value}", font=BODY_FONT, fill=SUB)
        y += 54
    return image


def slide_dashboard(dashboard_summary: dict) -> Image.Image:
    image, draw = make_canvas()
    draw.text((110, 90), "2. SmartBI 质量看板演示", font=TITLE_FONT, fill=INK)
    rounded(draw, (90, 180, 1120, 980))
    rounded(draw, (1160, 180, 1830, 540))
    rounded(draw, (1160, 580, 1830, 980))
    paste_fit(image, SMARTBI_HOME, (120, 220, 1090, 520))
    paste_fit(image, SMARTBI_ANALYSIS, (120, 545, 1090, 950))
    draw.text((1190, 215), "看板关键指标", font=H2_FONT, fill=ACCENT)
    kpis = [
        ("总检测量", str(dashboard_summary["total_images"])),
        ("总缺陷数", str(dashboard_summary["total_defects"])),
        ("效率提升", f"{dashboard_summary['efficiency_gain_percent']}%"),
    ]
    y = 300
    for label, value in kpis:
        draw.text((1210, y), label, font=BODY_FONT, fill=SUB)
        draw.text((1450, y - 10), value, font=METRIC_FONT, fill=INK)
        y += 92
    draw.text((1190, 615), "预警与趋势", font=H2_FONT, fill=ACCENT)
    warnings = dashboard_summary["warning_by_level"]
    trend = dashboard_summary["trend"][-3:]
    copy = (
        f"高风险批次：{warnings.get('high', 0)} 个\n"
        f"中风险批次：{warnings.get('medium', 0)} 个\n"
        f"低风险批次：{warnings.get('low', 0)} 个\n\n"
        f"最近批次缺陷率：\n"
        + "\n".join(f"{item['batch_id']}  {float(item['defect_rate']) * 100:.1f}%" for item in trend)
    )
    draw_multiline(draw, copy, (1210, 690), BODY_FONT, INK, spacing=16)
    return image


def slide_value(dashboard_summary: dict, real_summary: dict) -> Image.Image:
    image, draw = make_canvas()
    draw.text((110, 90), "3. 项目价值与落地效果", font=TITLE_FONT, fill=INK)
    cards = [
        (90, 200, 620, 470),
        (695, 200, 1225, 470),
        (1300, 200, 1830, 470),
    ]
    labels = [
        ("人工复检耗时", f"{dashboard_summary['manual_review_minutes']} min"),
        ("AI 复检耗时", f"{dashboard_summary['ai_review_minutes']} min"),
        ("综合效率提升", f"{dashboard_summary['efficiency_gain_percent']}%"),
    ]
    for box, (label, value) in zip(cards, labels):
        rounded(draw, box)
        draw.text((box[0] + 36, box[1] + 40), label, font=BODY_FONT, fill=SUB)
        draw.text((box[0] + 36, box[1] + 120), value, font=METRIC_FONT, fill=INK)
    rounded(draw, (90, 540, 1830, 980))
    copy = (
        "演示结论：\n"
        f"1. 系统已完成真实 PCB 缺陷图像识别，当前共识别 {real_summary['total_detected_defects']} 个缺陷目标。\n"
        "2. 检测结果可结构化沉淀为明细表、统计表和批次趋势数据，支撑答辩中的“真实结果展示”。\n"
        "3. SmartBI 看板已具备首页、数据准备与分析截图，可用于展示预警、分布和效率提升。\n"
        "4. 成品形态完整，适合用于赛事提交材料中的项目演示视频。"
    )
    draw_multiline(draw, copy, (130, 610), BODY_FONT, INK, spacing=20)
    draw.text((130, 900), "项目名称建议：基于 YOLO 与 SmartBI 的制造业缺陷检测与质量预警平台", font=BODY_FONT, fill=ACCENT)
    return image


def write_frames() -> list[Path]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    real_summary = load_json(REAL_SUMMARY_PATH)
    dashboard_summary = load_json(DASHBOARD_SUMMARY_PATH)
    slides = [
        slide_cover(),
        slide_detection(real_summary),
        slide_dashboard(dashboard_summary),
        slide_value(dashboard_summary, real_summary),
    ]
    paths = []
    for index, slide in enumerate(slides, start=1):
        path = FRAMES_DIR / f"scene_{index:02d}.png"
        slide.save(path)
        paths.append(path)
    return paths


def get_audio_duration_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as wav_file:
        return wav_file.getnframes() / float(wav_file.getframerate())


def build_video(frame_paths: list[Path]) -> None:
    audio_duration = get_audio_duration_seconds(AUDIO_PATH)
    per_scene = max(audio_duration / len(frame_paths), 6.0)
    lines: list[str] = []
    for frame in frame_paths:
        lines.append(f"file '{frame.as_posix()}'")
        lines.append(f"duration {per_scene:.3f}")
    lines.append(f"file '{frame_paths[-1].as_posix()}'")
    FILELIST_PATH.write_text("\n".join(lines), encoding="utf-8")
    cmd = [
        str(FFMPEG),
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(FILELIST_PATH),
        "-i",
        str(AUDIO_PATH),
        "-vsync",
        "vfr",
        "-pix_fmt",
        "yuv420p",
        "-vf",
        "scale=1920:1080,format=yuv420p",
        "-c:v",
        "libx264",
        "-c:a",
        "aac",
        "-shortest",
        str(VIDEO_PATH),
    ]
    subprocess.run(cmd, check=True)


def main() -> None:
    if not AUDIO_PATH.exists():
        raise SystemExit(f"Missing narration audio: {AUDIO_PATH}")
    frames = write_frames()
    build_video(frames)
    print(VIDEO_PATH)


if __name__ == "__main__":
    main()
