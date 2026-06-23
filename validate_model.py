from __future__ import annotations

import argparse
import csv
import json
import time
from collections import Counter
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate YOLO model and compute metrics.")
    parser.add_argument("--model", type=Path, default=ROOT / "models" / "yolo11n_model_copper_track.pt")
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "dataset" / "data.yaml")
    parser.add_argument("--imgsz", type=int, default=960)
    parser.add_argument("--device", type=str, default="cpu")
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument(
        "--benchmark-images",
        type=Path,
        default=ROOT / "data" / "samples" / "real_pcb_samples",
    )
    parser.add_argument("--benchmark-runs", type=int, default=50)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "model_metrics.json")
    return parser


def run_validation(model_path: Path, data_path: Path, imgsz: int, device: str) -> dict:
    if not data_path.exists():
        return {
            "validation_status": "dataset_missing",
            "mAP_50": "pending_dataset_validation",
            "mAP_50_95": "pending_dataset_validation",
            "precision": "pending_dataset_validation",
            "recall": "pending_dataset_validation",
            "f1_score": "pending_dataset_validation",
        }

    model = YOLO(str(model_path))
    metrics = model.val(data=str(data_path), imgsz=imgsz, device=device, verbose=True)
    precision = round(float(metrics.box.mp), 4) if hasattr(metrics.box, "mp") else 0.0
    recall = round(float(metrics.box.mr), 4) if hasattr(metrics.box, "mr") else 0.0
    f1_score = round(2 * precision * recall / (precision + recall), 4) if (precision + recall) else 0.0

    return {
        "validation_status": "validated",
        "mAP_50": round(float(metrics.box.map50), 4),
        "mAP_50_95": round(float(metrics.box.map), 4),
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
    }


def collect_valid_images(model: YOLO, image_dir: Path, imgsz: int, device: str) -> list[Path]:
    candidates = sorted([p for p in image_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".bmp"}])
    valid: list[Path] = []
    for image_file in candidates:
        try:
            result = model.predict(source=str(image_file), imgsz=imgsz, device=device, verbose=False)
            if result:
                valid.append(image_file)
        except Exception as exc:
            print(f"[WARNING] Skipping unreadable image {image_file}: {exc}")
    return valid


def run_speed_benchmark(model_path: Path, image_dir: Path, imgsz: int, device: str, num_runs: int) -> dict:
    import numpy as np

    model = YOLO(str(model_path))
    valid_image_files = collect_valid_images(model, image_dir, imgsz, device)
    if not valid_image_files:
        return {
            "benchmark_status": "no_valid_images",
            "inference_time_ms_avg": "pending_benchmark",
            "inference_time_ms_min": "pending_benchmark",
            "inference_time_ms_max": "pending_benchmark",
        }

    for _ in range(3):
        _ = model.predict(source=str(valid_image_files[0]), imgsz=imgsz, device=device, verbose=False)

    times: list[float] = []
    for img_path in valid_image_files:
        img_times: list[float] = []
        for _ in range(num_runs):
            t0 = time.perf_counter()
            _ = model.predict(source=str(img_path), imgsz=imgsz, device=device, verbose=False)
            img_times.append((time.perf_counter() - t0) * 1000)
        times.append(float(np.median(img_times)))

    return {
        "benchmark_status": "completed",
        "inference_time_ms_avg": round(float(np.mean(times)), 2),
        "inference_time_ms_min": round(float(np.min(times)), 2),
        "inference_time_ms_max": round(float(np.max(times)), 2),
        "benchmark_images": len(valid_image_files),
        "benchmark_runs_per_image": num_runs,
    }


def compute_real_inference_metrics(results_csv: Path) -> dict:
    if not results_csv.exists():
        return {}

    with results_csv.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    real_rows = [row for row in rows if row["defect_type"] != "no_defect_detected"]
    confidences = [float(row["confidence_avg"]) for row in real_rows]

    defect_distribution: dict[str, int] = {}
    for row in real_rows:
        defect_distribution[row["defect_type"]] = defect_distribution.get(row["defect_type"], 0) + int(row["defect_count"])

    return {
        "total_images": len({row["image_id"] for row in rows}),
        "total_detection_rows": len(rows),
        "total_defects_detected": sum(int(row["defect_count"]) for row in real_rows),
        "average_confidence": round(sum(confidences) / len(confidences), 4) if confidences else 0.0,
        "defect_distribution": defect_distribution,
        "severity_distribution": dict(Counter(row["severity"] for row in rows)),
    }


def main() -> None:
    args = build_parser().parse_args()
    all_metrics: dict = {"model_path": str(args.model), "image_size": args.imgsz, "device": args.device}

    if args.data.exists() and not args.benchmark:
        all_metrics.update(run_validation(args.model, args.data, args.imgsz, args.device))
    else:
        all_metrics.update(run_validation(args.model, args.data, args.imgsz, args.device))

    if args.benchmark or not args.data.exists():
        all_metrics.update(run_speed_benchmark(args.model, args.benchmark_images, args.imgsz, args.device, args.benchmark_runs))

    real_csv = ROOT / "outputs" / "real_detection_results.csv"
    if real_csv.exists():
        all_metrics["real_inference_metrics"] = compute_real_inference_metrics(real_csv)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(all_metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(all_metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
