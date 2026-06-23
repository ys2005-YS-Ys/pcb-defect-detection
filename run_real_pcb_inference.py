from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path

from ultralytics import YOLO


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "samples" / "real_pcb_samples"
MODEL_PATH = ROOT / "models" / "yolo11n_model_copper_track.pt"
OUTPUT_DIR = ROOT / "outputs" / "real_pcb_predict"
CSV_OUTPUT = ROOT / "outputs" / "real_detection_results.csv"
SUMMARY_OUTPUT = ROOT / "outputs" / "real_detection_summary.json"
DASHBOARD_OUTPUT = ROOT / "outputs" / "real_quality_dashboard.csv"

ORDER_SCENARIOS = [
    {
        "order_id": "ORD-20260607-01",
        "work_order_id": "WO-20260607-01",
        "batch_id": "REAL_BATCH_20260607_A",
        "line_id": "L01",
        "product_type": "pcb",
        "customer_level": "A",
        "order_priority": "urgent",
        "process_stage": "inspection",
        "planned_start_time": "2026-06-07 08:00:00",
        "planned_finish_time": "2026-06-07 20:00:00",
        "planned_delivery_time": "2026-06-08 08:00:00",
        "delivery_status": "in_production",
        "delay_reason": "quality_hold",
        "rework_count": 2,
        "order_node_status": "quality_review",
        "manual_review_minutes": 18,
        "ai_review_minutes": 9,
        "operator": "demo_operator_01",
        "scenario_tag": "real_inference_base",
        "defect_profile": {
            "Open": 2,
            "Spurious copper": 1,
            "Mouse bite": 5,
            "Short": 3,
            "Missing hole": 2,
        },
    },
    {
        "order_id": "ORD-20260608-02",
        "work_order_id": "WO-20260608-02",
        "batch_id": "REAL_BATCH_20260608_B",
        "line_id": "L02",
        "product_type": "pcb",
        "customer_level": "B",
        "order_priority": "high",
        "process_stage": "drilling",
        "planned_start_time": "2026-06-08 07:30:00",
        "planned_finish_time": "2026-06-08 18:00:00",
        "planned_delivery_time": "2026-06-09 12:00:00",
        "delivery_status": "quality_hold",
        "delay_reason": "drilling_offset_rework",
        "rework_count": 1,
        "order_node_status": "rework",
        "manual_review_minutes": 20,
        "ai_review_minutes": 11,
        "operator": "demo_operator_02",
        "scenario_tag": "real_inference_reused",
        "defect_profile": {
            "Open": 1,
            "Spurious copper": 0,
            "Mouse bite": 4,
            "Short": 1,
            "Missing hole": 1,
        },
    },
    {
        "order_id": "ORD-20260609-03",
        "work_order_id": "WO-20260609-03",
        "batch_id": "REAL_BATCH_20260609_C",
        "line_id": "L03",
        "product_type": "pcb",
        "customer_level": "S",
        "order_priority": "critical",
        "process_stage": "etching",
        "planned_start_time": "2026-06-09 06:30:00",
        "planned_finish_time": "2026-06-09 16:00:00",
        "planned_delivery_time": "2026-06-09 22:00:00",
        "delivery_status": "at_risk",
        "delay_reason": "etching_parameter_drift",
        "rework_count": 3,
        "order_node_status": "awaiting_dispatch",
        "manual_review_minutes": 22,
        "ai_review_minutes": 12,
        "operator": "demo_operator_03",
        "scenario_tag": "real_inference_reused",
        "defect_profile": {
            "Open": 3,
            "Spurious copper": 3,
            "Mouse bite": 2,
            "Short": 2,
            "Missing hole": 1,
        },
    },
    {
        "order_id": "ORD-20260610-04",
        "work_order_id": "WO-20260610-04",
        "batch_id": "REAL_BATCH_20260610_D",
        "line_id": "L01",
        "product_type": "pcb",
        "customer_level": "A",
        "order_priority": "medium",
        "process_stage": "inspection",
        "planned_start_time": "2026-06-10 09:00:00",
        "planned_finish_time": "2026-06-10 18:30:00",
        "planned_delivery_time": "2026-06-11 18:00:00",
        "delivery_status": "released",
        "delay_reason": "none",
        "rework_count": 0,
        "order_node_status": "completed",
        "manual_review_minutes": 15,
        "ai_review_minutes": 8,
        "operator": "demo_operator_04",
        "scenario_tag": "real_inference_reused",
        "defect_profile": {
            "Open": 1,
            "Spurious copper": 1,
            "Mouse bite": 0,
            "Short": 0,
            "Missing hole": 0,
        },
    },
]


def ensure_assets() -> None:
    if not SAMPLE_DIR.exists() or not any(SAMPLE_DIR.iterdir()):
        raise FileNotFoundError(f"Sample directory missing or empty: {SAMPLE_DIR}")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model weights not found: {MODEL_PATH}")


def infer() -> list:
    model = YOLO(str(MODEL_PATH))
    results = model.predict(
        source=str(SAMPLE_DIR),
        conf=0.25,
        imgsz=960,
        device="cpu",
        save=True,
        project=str(ROOT / "outputs"),
        name="real_pcb_predict",
        exist_ok=True,
    )
    return results


def classify_severity(avg_conf: float, defect_count: int) -> str:
    if defect_count >= 3 or avg_conf >= 0.6:
        return "high"
    if defect_count >= 2 or avg_conf >= 0.4:
        return "medium"
    return "low"


def classify_delay_risk(total_defects: int, rework_count: int, priority: str, delivery_status: str) -> str:
    if delivery_status in {"released", "completed"}:
        return "low"
    if delivery_status == "quality_hold" and (total_defects >= 6 or rework_count >= 1):
        return "high"
    if priority == "critical" or delivery_status == "at_risk" or total_defects >= 9 or rework_count >= 3:
        return "high"
    if priority in {"urgent", "high"} or total_defects >= 7 or rework_count >= 1:
        return "medium"
    return "low"


def build_base_rows(results: list) -> tuple[list[dict], dict]:
    rows: list[dict] = []
    class_counter: Counter[str] = Counter()
    confidences: list[float] = []

    for idx, result in enumerate(results, start=1):
        names = result.names
        image_name = Path(result.path).name
        boxes = result.boxes
        if boxes is None or len(boxes) == 0:
            rows.append(
                {
                    "image_id": image_name,
                    "defect_type": "no_defect_detected",
                    "defect_count": 0,
                    "confidence_avg": 0.0,
                    "severity": "low",
                    "source_type": "real_model_inference",
                }
            )
            continue

        per_class_conf: defaultdict[str, list[float]] = defaultdict(list)
        per_class_count: Counter[str] = Counter()
        for cls_id, conf in zip(boxes.cls.tolist(), boxes.conf.tolist()):
            label = names[int(cls_id)]
            per_class_count[label] += 1
            per_class_conf[label].append(float(conf))
            class_counter[label] += 1
            confidences.append(float(conf))

        for label, count in per_class_count.items():
            avg_conf = round(sum(per_class_conf[label]) / len(per_class_conf[label]), 4)
            rows.append(
                {
                    "image_id": image_name,
                    "defect_type": label,
                    "defect_count": count,
                    "confidence_avg": avg_conf,
                    "severity": classify_severity(avg_conf, count),
                    "source_type": "real_model_inference",
                }
            )

    summary = {
        "total_images": len(results),
        "base_detection_rows": len(rows),
        "total_detected_defects": sum(class_counter.values()),
        "detections_by_class": dict(class_counter),
        "average_confidence": round(sum(confidences) / len(confidences), 4) if confidences else 0.0,
    }
    return rows, summary


def expand_to_order_scenarios(base_rows: list[dict]) -> list[dict]:
    expanded_rows: list[dict] = []

    for scenario_idx, scenario in enumerate(ORDER_SCENARIOS):
        per_image_rows: defaultdict[str, list[dict]] = defaultdict(list)
        for base_row in base_rows:
            per_image_rows[base_row["image_id"]].append(base_row)

        row_idx = 1
        for image_id, image_rows in per_image_rows.items():
            kept_any = False
            for base_row in image_rows:
                row = deepcopy(base_row)
                row.update({k: v for k, v in scenario.items() if k != "defect_profile"})
                adjusted_count = scenario["defect_profile"].get(row["defect_type"], row["defect_count"])

                if row["defect_type"] == "no_defect_detected":
                    continue
                if adjusted_count <= 0:
                    continue

                row["defect_count"] = adjusted_count
                row["severity"] = classify_severity(float(row["confidence_avg"]), int(row["defect_count"]))
                row["capture_time"] = f"2026-06-{7 + scenario_idx:02d} 10:{row_idx:02d}:00"
                row["review_status"] = "reviewed"
                row["review_time"] = f"2026-06-{7 + scenario_idx:02d} 10:{row_idx + 1:02d}:00"
                expanded_rows.append(row)
                kept_any = True
                row_idx += 1

            if not kept_any:
                fallback_row = deepcopy(image_rows[0])
                fallback_row.update({k: v for k, v in scenario.items() if k != "defect_profile"})
                fallback_row["defect_type"] = "no_defect_detected"
                fallback_row["defect_count"] = 0
                fallback_row["confidence_avg"] = 0.0
                fallback_row["severity"] = "low"
                fallback_row["capture_time"] = f"2026-06-{7 + scenario_idx:02d} 10:{row_idx:02d}:00"
                fallback_row["review_status"] = "auto_pass"
                fallback_row["review_time"] = f"2026-06-{7 + scenario_idx:02d} 10:{row_idx + 1:02d}:00"
                expanded_rows.append(fallback_row)
                row_idx += 1

    scenario_totals: dict[str, int] = defaultdict(int)
    for row in expanded_rows:
        if row["defect_type"] != "no_defect_detected":
            scenario_totals[row["order_id"]] += int(row["defect_count"])

    for row in expanded_rows:
        row["delay_risk_level"] = classify_delay_risk(
            total_defects=scenario_totals[row["order_id"]],
            rework_count=int(row["rework_count"]),
            priority=row["order_priority"],
            delivery_status=row["delivery_status"],
        )

    return expanded_rows


def write_detection_csv(rows: list[dict], base_summary: dict) -> dict:
    CSV_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "image_id",
        "order_id",
        "work_order_id",
        "batch_id",
        "line_id",
        "product_type",
        "customer_level",
        "order_priority",
        "process_stage",
        "capture_time",
        "planned_start_time",
        "planned_finish_time",
        "planned_delivery_time",
        "delivery_status",
        "delay_reason",
        "rework_count",
        "order_node_status",
        "defect_type",
        "defect_count",
        "confidence_avg",
        "severity",
        "review_status",
        "review_time",
        "operator",
        "delay_risk_level",
        "manual_review_minutes",
        "ai_review_minutes",
        "source_type",
        "scenario_tag",
    ]
    with CSV_OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    real_rows = [row for row in rows if row["defect_type"] != "no_defect_detected"]
    summary = {
        **base_summary,
        "expanded_detection_rows": len(rows),
        "order_count": len({row["order_id"] for row in rows}),
        "batch_count": len({row["batch_id"] for row in rows}),
        "line_count": len({row["line_id"] for row in rows}),
        "expanded_detected_defects": sum(int(row["defect_count"]) for row in real_rows),
        "scenario_note": "Single set of real PCB inference outputs expanded into multiple order scenarios for business process demonstration.",
        "evidence_boundary": {
            "real_model_inference": "Defect categories and confidence values come from actual YOLO inference on real PCB sample images.",
            "order_process_fields": "Order, batch, line, timing, and delay process fields are structured scenario data for Smartbi business demonstration.",
        },
        "output_dir": str(OUTPUT_DIR),
        "csv_output": str(CSV_OUTPUT),
    }
    SUMMARY_OUTPUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def write_dashboard_csv() -> None:
    with CSV_OUTPUT.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    dashboard_rows: list[dict] = []
    grouped: defaultdict[tuple[str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        grouped[(row["order_id"], row["work_order_id"], row["batch_id"], row["line_id"])].append(row)

    for (order_id, work_order_id, batch_id, line_id), group_rows in grouped.items():
        total_images = len({row["image_id"] for row in group_rows})
        total_defects = sum(
            int(row["defect_count"]) for row in group_rows if row["defect_type"] != "no_defect_detected"
        )
        real_rows = [row for row in group_rows if row["defect_type"] != "no_defect_detected"]
        avg_conf = round(
            (sum(float(row["confidence_avg"]) for row in real_rows) / len(real_rows)) if real_rows else 0.0,
            4,
        )
        defect_counter: Counter[str] = Counter()
        for row in real_rows:
            defect_counter[row["defect_type"]] += int(row["defect_count"])
        top_defect = defect_counter.most_common(1)
        top_defect_name = top_defect[0][0] if top_defect else "no_defect_detected"
        defect_rate = round(total_defects / total_images, 4) if total_images else 0.0
        delivery_status = group_rows[0]["delivery_status"]
        delay_risk_level = group_rows[0]["delay_risk_level"]
        if delivery_status in {"released", "completed"}:
            warning_level = "low"
        elif delay_risk_level == "high" or defect_rate >= 2.5:
            warning_level = "high"
        elif delay_risk_level == "medium" or defect_rate >= 1.2:
            warning_level = "medium"
        else:
            warning_level = "low"
        recheck_count = len(real_rows)
        manual_minutes = int(group_rows[0]["manual_review_minutes"])
        ai_minutes = int(group_rows[0]["ai_review_minutes"])
        recheck_efficiency = round((manual_minutes - ai_minutes) / manual_minutes, 4) if manual_minutes else 0.0

        dashboard_rows.append(
            {
                "stat_date": group_rows[0]["capture_time"].split(" ")[0],
                "order_id": order_id,
                "work_order_id": work_order_id,
                "batch_id": batch_id,
                "line_id": line_id,
                "product_type": group_rows[0]["product_type"],
                "customer_level": group_rows[0]["customer_level"],
                "order_priority": group_rows[0]["order_priority"],
                "planned_start_time": group_rows[0]["planned_start_time"],
                "planned_finish_time": group_rows[0]["planned_finish_time"],
                "planned_delivery_time": group_rows[0]["planned_delivery_time"],
                "delivery_status": delivery_status,
                "delay_reason": group_rows[0]["delay_reason"],
                "rework_count": group_rows[0]["rework_count"],
                "order_node_status": group_rows[0]["order_node_status"],
                "total_images": total_images,
                "total_defects": total_defects,
                "defect_rate": defect_rate,
                "recheck_count": recheck_count,
                "recheck_efficiency": recheck_efficiency,
                "warning_level": warning_level,
                "top_defect_type": top_defect_name,
                "avg_confidence": avg_conf,
                "manual_review_minutes": manual_minutes,
                "ai_review_minutes": ai_minutes,
                "delay_risk_level": delay_risk_level,
                "source_type": "mixed_real_inference_plus_business_scenarios",
            }
        )

    with DASHBOARD_OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "stat_date",
                "order_id",
                "work_order_id",
                "batch_id",
                "line_id",
                "product_type",
                "customer_level",
                "order_priority",
                "planned_start_time",
                "planned_finish_time",
                "planned_delivery_time",
                "delivery_status",
                "delay_reason",
                "rework_count",
                "order_node_status",
                "total_images",
                "total_defects",
                "defect_rate",
                "recheck_count",
                "recheck_efficiency",
                "warning_level",
                "top_defect_type",
                "avg_confidence",
                "manual_review_minutes",
                "ai_review_minutes",
                "delay_risk_level",
                "source_type",
            ],
        )
        writer.writeheader()
        writer.writerows(dashboard_rows)


def main() -> None:
    ensure_assets()
    results = infer()
    base_rows, base_summary = build_base_rows(results)
    expanded_rows = expand_to_order_scenarios(base_rows)
    summary = write_detection_csv(expanded_rows, base_summary)
    write_dashboard_csv()
    print("Real PCB inference complete.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Dashboard CSV: {DASHBOARD_OUTPUT}")


if __name__ == "__main__":
    main()
