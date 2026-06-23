from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Generate a platform report from dashboard-ready CSV data.")
    parser.add_argument("--dashboard-csv", type=Path, default=root / "outputs" / "real_quality_dashboard.csv")
    parser.add_argument("--detection-csv", type=Path, default=root / "outputs" / "real_detection_results.csv")
    parser.add_argument("--metrics-json", type=Path, default=root / "outputs" / "model_metrics.json")
    parser.add_argument("--output", type=Path, default=root / "outputs" / "platform_report.md")
    parser.add_argument("--metrics-output", type=Path, default=root / "outputs" / "platform_metrics.json")
    return parser


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_optional_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def compute_metrics(dashboard_rows: list[dict[str, str]], detection_rows: list[dict[str, str]], model_metrics: dict) -> dict:
    total_images = sum(int(row["total_images"]) for row in dashboard_rows)
    total_defects = sum(int(row["total_defects"]) for row in dashboard_rows)
    avg_defect_rate = round(sum(float(row["defect_rate"]) for row in dashboard_rows) / len(dashboard_rows), 4)
    avg_confidence = round(sum(float(row["avg_confidence"]) for row in dashboard_rows) / len(dashboard_rows), 4)
    manual_minutes = sum(int(row["manual_review_minutes"]) for row in dashboard_rows)
    ai_minutes = sum(int(row["ai_review_minutes"]) for row in dashboard_rows)
    efficiency_gain = round((manual_minutes - ai_minutes) / manual_minutes, 4) if manual_minutes else 0.0

    warning_counts: dict[str, int] = {}
    risk_counts: dict[str, int] = {}
    active_high_risk_orders: list[str] = []
    for row in dashboard_rows:
        warning_counts[row["warning_level"]] = warning_counts.get(row["warning_level"], 0) + 1
        risk_counts[row["delay_risk_level"]] = risk_counts.get(row["delay_risk_level"], 0) + 1
        if row["delay_risk_level"] == "high" and row["delivery_status"] not in {"released", "completed"}:
            active_high_risk_orders.append(row["order_id"])

    defect_counts: dict[str, int] = {}
    for row in detection_rows:
        if row["defect_type"] == "no_defect_detected":
            continue
        defect_counts[row["defect_type"]] = defect_counts.get(row["defect_type"], 0) + int(row["defect_count"])

    algorithm_metrics = {
        "mAP_50": model_metrics.get("mAP_50", "pending_dataset_validation"),
        "mAP_50_95": model_metrics.get("mAP_50_95", "pending_dataset_validation"),
        "precision": model_metrics.get("precision", "pending_dataset_validation"),
        "recall": model_metrics.get("recall", "pending_dataset_validation"),
        "f1_score": model_metrics.get("f1_score", "pending_dataset_validation"),
        "inference_time_ms_avg": model_metrics.get("inference_time_ms_avg", "not_benchmarked"),
    }

    return {
        "total_images": total_images,
        "total_defects": total_defects,
        "average_defect_rate": avg_defect_rate,
        "average_confidence": avg_confidence,
        "manual_review_minutes": manual_minutes,
        "ai_review_minutes": ai_minutes,
        "efficiency_gain_ratio": efficiency_gain,
        "warning_counts": warning_counts,
        "risk_counts": risk_counts,
        "top_defect_type": max(defect_counts.items(), key=lambda item: item[1])[0] if defect_counts else "none",
        "order_count": len({row["order_id"] for row in dashboard_rows}),
        "batch_count": len({row["batch_id"] for row in dashboard_rows}),
        "line_count": len({row["line_id"] for row in dashboard_rows}),
        "high_risk_orders_active": active_high_risk_orders,
        "algorithm_metrics": algorithm_metrics,
    }


def build_report(metrics: dict, dashboard_rows: list[dict[str, str]]) -> str:
    high_warning_batches = [row["batch_id"] for row in dashboard_rows if row["warning_level"] == "high"]
    metrics_note = metrics["algorithm_metrics"]
    return f"""# 平台化项目汇报摘要
## 项目定位

本项目聚焦 PCB 制造场景中的订单透明化与制造质检风险预警，形成“YOLO11 缺陷识别 + 结构化治理 + Smartbi 分析看板 + 风险预警”的一体化原型。

## 证据边界说明

- 缺陷类别、缺陷数量、置信度来源于真实 PCB 样本图像上的实际 YOLO 推理结果。
- 订单号、工单号、客户等级、优先级、计划节点、延期原因、返工次数、节点状态等字段，属于基于真实推理结果扩展的业务演示场景数据。
- 当前成果适合支撑业务方案展示和平台流程闭环演示，不应表述为大规模真实历史落地统计。

## 当前阶段量化结果

- 覆盖订单数：{metrics['order_count']}
- 覆盖批次数：{metrics['batch_count']}
- 覆盖产线数：{metrics['line_count']}
- 看板统计图片量：{metrics['total_images']}
- 看板统计缺陷量：{metrics['total_defects']}
- 平均缺陷率：{metrics['average_defect_rate']}
- 平均识别置信度：{metrics['average_confidence']}
- 人工复核总耗时：{metrics['manual_review_minutes']} 分钟
- AI 辅助复核总耗时：{metrics['ai_review_minutes']} 分钟
- 复核效率提升比例：{metrics['efficiency_gain_ratio']}

## 算法验证指标

- mAP@0.5：{metrics_note['mAP_50']}
- mAP@0.5:0.95：{metrics_note['mAP_50_95']}
- Precision：{metrics_note['precision']}
- Recall：{metrics_note['recall']}
- F1：{metrics_note['f1_score']}
- 平均推理耗时(ms)：{metrics_note['inference_time_ms_avg']}

## 风险发现

- 高频缺陷类型：`{metrics['top_defect_type']}`
- 高预警批次数：`{metrics['warning_counts'].get('high', 0)}`
- 中预警批次数：`{metrics['warning_counts'].get('medium', 0)}`
- 低预警批次数：`{metrics['warning_counts'].get('low', 0)}`
- 高延期风险订单数：`{len(metrics['high_risk_orders_active'])}`
- 高风险订单：{", ".join(metrics['high_risk_orders_active']) if metrics['high_risk_orders_active'] else "暂无"}

## 当前高预警批次
{", ".join(high_warning_batches) if high_warning_batches else "暂无"}
"""


def main() -> None:
    args = build_parser().parse_args()
    dashboard_rows = read_csv_rows(args.dashboard_csv)
    detection_rows = read_csv_rows(args.detection_csv)
    model_metrics = read_optional_json(args.metrics_json)
    metrics = compute_metrics(dashboard_rows, detection_rows, model_metrics)
    args.output.write_text(build_report(metrics, dashboard_rows), encoding="utf-8")
    args.metrics_output.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Report generated: {args.output}")
    print(f"Metrics generated: {args.metrics_output}")


if __name__ == "__main__":
    main()
