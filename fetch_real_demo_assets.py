from __future__ import annotations

from pathlib import Path
from urllib.request import urlretrieve


ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "samples" / "real_pcb_samples"
MODEL_DIR = ROOT / "models"

ASSETS = {
    "images": {
        "04_open_circuit_20.jpg": "https://raw.githubusercontent.com/aryan-programmer/pcb-fault-detection/master/test_images/04_open_circuit_20.jpg",
        "05_mouse_bite_02.jpg": "https://raw.githubusercontent.com/aryan-programmer/pcb-fault-detection/master/test_images/05_mouse_bite_02.jpg",
        "bench.png": "https://raw.githubusercontent.com/aryan-programmer/pcb-fault-detection/master/test_images/bench.png",
        "missing-lots.png": "https://raw.githubusercontent.com/aryan-programmer/pcb-fault-detection/master/test_images/missing-lots.png",
        "mostly-ok.png": "https://raw.githubusercontent.com/aryan-programmer/pcb-fault-detection/master/test_images/mostly-ok.png",
    },
    "model": {
        "yolo11n_model_copper_track.pt": "https://raw.githubusercontent.com/aryan-programmer/pcb-fault-detection/master/pcb-defect-detection/yolo11n_model_copper_track.pt",
    },
}


def download_file(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        return
    print(f"Downloading {destination.name} ...")
    urlretrieve(url, destination)


def main() -> None:
    for filename, url in ASSETS["images"].items():
        download_file(url, SAMPLE_DIR / filename)
    for filename, url in ASSETS["model"].items():
        download_file(url, MODEL_DIR / filename)
    print(f"Sample images ready at: {SAMPLE_DIR}")
    print(f"Model ready at: {MODEL_DIR}")


if __name__ == "__main__":
    main()
