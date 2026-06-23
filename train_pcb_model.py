"""
PCB 缺陷检测模型训练脚本。

使用方法：
    # 基础训练
    python scripts/train_pcb_model.py --data data/dataset/data.yaml --epochs 100

    # 使用预训练权重继续训练
    python scripts/train_pcb_model.py --data data/dataset/data.yaml --epochs 100 --weights models/yolo11n_model_copper_track.pt

需要先准备数据集（参考 DeepPCB 数据集格式）：
    data/dataset/
    ├── data.yaml          # 数据集配置文件
    ├── train/
    │   ├── images/
    │   └── labels/
    ├── val/
    │   ├── images/
    │   └── labels/
    └── test/
        ├── images/
        └── labels/
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Train YOLO model for PCB defect detection.")
    parser.add_argument(
        "--data",
        type=Path,
        default=ROOT / "data" / "dataset" / "data.yaml",
        help="Path to dataset YAML config.",
    )
    parser.add_argument(
        "--weights",
        type=str,
        default="yolo11n.pt",
        help="Initial weights path (yolo11n.pt / yolo11s.pt / models/xxx.pt).",
    )
    parser.add_argument("--epochs", type=int, default=100, help="Number of training epochs.")
    parser.add_argument("--imgsz", type=int, default=960, help="Training image size.")
    parser.add_argument("--batch", type=int, default=16, help="Batch size.")
    parser.add_argument("--device", type=str, default="cpu", help="Device: cpu or 0.")
    parser.add_argument("--lr0", type=float, default=0.01, help="Initial learning rate.")
    parser.add_argument("--patience", type=int, default=10, help="Early stopping patience.")
    parser.add_argument(
        "--project",
        type=Path,
        default=ROOT / "outputs" / "train",
        help="Project directory for training outputs.",
    )
    parser.add_argument("--name", type=str, default="pcb_defect", help="Experiment name.")
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if not args.data.exists():
        print(f"[ERROR] Dataset config not found: {args.data}")
        print("\n[INFO] 请先准备数据集。推荐使用以下公开数据集：")
        print("  1. DeepPCB 数据集: https://github.com/tangsanli5201/DeepPCB")
        print("  2. PCB Defect Dataset (Kaggle)")
        print("  3. HRIPCB 数据集")
        print("\n[INFO] 数据集准备好后，创建 data/dataset/data.yaml：")
        print("""
# data.yaml 示例
path: ../dataset
train: train/images
val: val/images
test: test/images

nc: 6
names:
  - Open
  - Short
  - Mouse bite
  - Spurious copper
  - Missing hole
  - Spur
""")
        return

    print(f"[INFO] Starting training...")
    print(f"  Data: {args.data}")
    print(f"  Weights: {args.weights}")
    print(f"  Epochs: {args.epochs}")
    print(f"  Imgsz: {args.imgsz}")
    print(f"  Device: {args.device}")

    model = YOLO(args.weights)

    results = model.train(
        data=str(args.data),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        lr0=args.lr0,
        patience=args.patience,
        project=str(args.project),
        name=args.name,
        exist_ok=True,
    )

    # 保存训练摘要
    summary = {
        "model": str(args.weights),
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "best_model": str(Path(args.project) / args.name / "weights" / "best.pt"),
        "results": {
            "mAP_50": round(float(results.results_dict.get("metrics/mAP50(B)", 0)), 4),
            "mAP_50_95": round(float(results.results_dict.get("metrics/mAP50-95(B)", 0)), 4),
            "precision": round(float(results.results_dict.get("metrics/precision(B)", 0)), 4),
            "recall": round(float(results.results_dict.get("metrics/recall(B)", 0)), 4),
        },
    }

    summary_path = Path(args.project) / args.name / "training_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n[INFO] Training complete!")
    print(f"  Best model: {summary['best_model']}")
    print(f"  Summary: {summary_path}")
    print(f"  mAP@0.5: {summary['results']['mAP_50']}")
    print(f"  mAP@0.5:0.95: {summary['results']['mAP_50_95']}")


if __name__ == "__main__":
    main()
