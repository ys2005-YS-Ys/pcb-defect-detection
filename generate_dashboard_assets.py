from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DETECTION_CSV = ROOT / "outputs" / "real_detection_results.csv"
DASHBOARD_CSV = ROOT / "outputs" / "real_quality_dashboard.csv"
OUTPUT_HTML = ROOT / "outputs" / "smartbi_demo_dashboard.html"
OUTPUT_JSON = ROOT / "outputs" / "dashboard_summary.json"


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def build_summary(detection_rows: list[dict[str, str]], dashboard_rows: list[dict[str, str]]) -> dict:
    defect_by_type: dict[str, int] = defaultdict(int)
    defect_by_severity: dict[str, int] = defaultdict(int)
    warning_by_level: dict[str, int] = defaultdict(int)
    confidences: list[float] = []

    for row in detection_rows:
        if row["defect_type"] != "no_defect_detected":
            defect_by_type[row["defect_type"]] += int(row["defect_count"])
            confidences.append(float(row["confidence_avg"]))
        defect_by_severity[row["severity"]] += 1

    for row in dashboard_rows:
        warning_by_level[row["warning_level"]] += 1

    total_images = sum(int(row["total_images"]) for row in dashboard_rows)
    total_defects = sum(int(row["total_defects"]) for row in dashboard_rows)
    avg_confidence = round(sum(confidences) / len(confidences), 4) if confidences else 0.0
    manual_minutes = sum(int(row["manual_review_minutes"]) for row in dashboard_rows)
    ai_minutes = sum(int(row["ai_review_minutes"]) for row in dashboard_rows)
    efficiency_gain = round((manual_minutes - ai_minutes) / manual_minutes * 100, 1) if manual_minutes else 0.0

    return {
        "order_count": len({row["order_id"] for row in dashboard_rows}),
        "batch_count": len({row["batch_id"] for row in dashboard_rows}),
        "line_count": len({row["line_id"] for row in dashboard_rows}),
        "total_images": total_images,
        "total_defects": total_defects,
        "average_confidence": avg_confidence,
        "manual_review_minutes": manual_minutes,
        "ai_review_minutes": ai_minutes,
        "efficiency_gain_percent": efficiency_gain,
        "defect_by_type": dict(defect_by_type),
        "defect_by_severity": dict(defect_by_severity),
        "warning_by_level": dict(warning_by_level),
    }


def build_html(summary: dict) -> str:
    cards = [
        ("覆盖订单", f"{summary['order_count']} 个"),
        ("覆盖批次", f"{summary['batch_count']} 个"),
        ("覆盖产线", f"{summary['line_count']} 条"),
        ("AI复核效率提升", f"{summary['efficiency_gain_percent']}%"),
    ]
    defect_rows = "".join(
        f"<tr><td>{name}</td><td>{count}</td><td>{round(count/summary['total_defects']*100, 1) if summary['total_defects'] else 0}%</td></tr>"
        for name, count in sorted(summary["defect_by_type"].items(), key=lambda item: item[1], reverse=True)
    )
    severity_rows = "".join(
        f"<tr><td>{sev}</td><td>{count}</td></tr>"
        for sev, count in sorted(summary["defect_by_severity"].items(), key=lambda item: item[1], reverse=True)
    )
    warning_rows = "".join(
        f"<tr><td>{level}</td><td>{count}</td></tr>"
        for level, count in sorted(summary["warning_by_level"].items(), key=lambda item: item[1], reverse=True)
    )
    card_html = "".join(
        f"<div class='card'><div class='label'>{label}</div><div class='value'>{value}</div></div>"
        for label, value in cards
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>订单透明化与制造质检风险预警看板</title>
  <style>
    body {{ margin: 0; padding: 32px; font-family: "Microsoft YaHei", sans-serif; background: linear-gradient(135deg, #f8f3ea, #ebe2d5); color: #213547; }}
    .grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 20px; }}
    .card, .panel {{ background: #fff; border: 1px solid #ddd2c4; border-radius: 18px; box-shadow: 0 8px 24px rgba(33,53,71,.08); }}
    .card {{ padding: 18px 20px; }}
    .label {{ color: #6a6258; font-size: 14px; margin-bottom: 8px; }}
    .value {{ font-size: 28px; font-weight: 700; color: #0f766e; }}
    .panel {{ padding: 18px 20px; margin-bottom: 18px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ text-align: left; padding: 10px 8px; border-bottom: 1px solid #eee6da; }}
    th {{ color: #6a6258; font-weight: 600; }}
    .highlight {{ color: #d97706; font-weight: 700; }}
  </style>
</head>
<body>
  <h1>订单透明化与制造质检风险预警看板</h1>
  <section class="grid">{card_html}</section>
  <section class="panel">
    <h2>缺陷类别分布</h2>
    <table><thead><tr><th>缺陷类型</th><th>缺陷数量</th><th>占比</th></tr></thead><tbody>{defect_rows}</tbody></table>
  </section>
  <section class="panel">
    <h2>预警与严重等级</h2>
    <table><thead><tr><th>预警等级</th><th>订单数</th></tr></thead><tbody>{warning_rows}</tbody></table>
    <table style="margin-top:16px;"><thead><tr><th>严重等级</th><th>记录数</th></tr></thead><tbody>{severity_rows}</tbody></table>
  </section>
</body>
</html>"""


def main() -> None:
    detection_rows = read_csv_rows(DETECTION_CSV)
    dashboard_rows = read_csv_rows(DASHBOARD_CSV)
    summary = build_summary(detection_rows, dashboard_rows)
    OUTPUT_HTML.write_text(build_html(summary), encoding="utf-8")
    OUTPUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Dashboard HTML generated: {OUTPUT_HTML}")
    print(f"Dashboard summary generated: {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
