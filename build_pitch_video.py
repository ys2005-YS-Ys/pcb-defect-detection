from pathlib import Path
import subprocess
import wave


PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "pitch_video_assets"
SLIDES_DIR = OUTPUT_DIR / "slides"
AUDIO_PATH = OUTPUT_DIR / "pitch_audio.wav"
VIDEO_PATH = PROJECT_ROOT / "outputs" / "challenge_pitch_video.mp4"
FILELIST_PATH = OUTPUT_DIR / "slides_concat.txt"
FFMPEG = Path(r"C:\Users\23820\CodeBuddy\20260604113339\node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe")


def get_audio_duration_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as wav_file:
        frames = wav_file.getnframes()
        rate = wav_file.getframerate()
        return frames / float(rate)


def main() -> None:
    slides = sorted(SLIDES_DIR.glob("*.PNG"))
    if not slides:
        slides = sorted(SLIDES_DIR.glob("*.png"))
    if not slides:
        raise SystemExit("No slide images found.")

    audio_duration = get_audio_duration_seconds(AUDIO_PATH)
    per_slide = max(audio_duration / len(slides), 6.0)

    lines = []
    for slide in slides:
        lines.append(f"file '{slide.as_posix()}'")
        lines.append(f"duration {per_slide:.3f}")
    lines.append(f"file '{slides[-1].as_posix()}'")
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
    print(VIDEO_PATH)


if __name__ == "__main__":
    main()
