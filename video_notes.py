from __future__ import annotations

import subprocess
from pathlib import Path

VIDEO = Path(r"C:\Users\User\PycharmProjects\ML\Лекция по ML 08.04.26.mp4")
OUT_DIR = Path(r"C:\Users\User\PycharmProjects\ML\video_notes_output")
FRAMES_DIR = OUT_DIR / "frames"
FAST_FRAMES_DIR = OUT_DIR / "frames_fast"
MEDIUM_FRAMES_DIR = OUT_DIR / "frames_medium"
TRANSCRIPT_PATH = OUT_DIR / "transcript.txt"


def ensure_dirs() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    FAST_FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    MEDIUM_FRAMES_DIR.mkdir(parents=True, exist_ok=True)


def has_ffmpeg() -> bool:
    return subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, shell=False).returncode == 0


def extract_frames(target_dir: Path, fps: str) -> list[Path]:
    if not has_ffmpeg():
        return []

    for existing in target_dir.glob("frame_*.jpg"):
        try:
            existing.unlink()
        except OSError:
            pass

    pattern = str(target_dir / "frame_%04d.jpg")
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(VIDEO),
        "-vf",
        f"fps={fps},scale=1280:-1",
        pattern,
    ]
    subprocess.run(cmd, capture_output=True, text=True, shell=False)
    return sorted(target_dir.glob("frame_*.jpg"))


def try_ffmpeg_audio() -> Path | None:
    if not has_ffmpeg():
        return None
    audio_path = OUT_DIR / "audio.wav"
    cmd = ["ffmpeg", "-y", "-i", str(VIDEO), "-vn", "-ac", "1", "-ar", "16000", str(audio_path)]
    p = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if p.returncode == 0 and audio_path.exists():
        return audio_path
    return None


def main() -> int:
    if not VIDEO.exists():
        print(f"Video not found: {VIDEO}")
        return 1

    ensure_dirs()

    if not TRANSCRIPT_PATH.exists():
        audio_path = try_ffmpeg_audio()
        if audio_path is not None:
            TRANSCRIPT_PATH.write_text(
                "Авторасшифровка не выполнена: Whisper не установлен.\n"
                f"Аудио извлечено в: {audio_path}\n",
                encoding="utf-8",
            )
        else:
            TRANSCRIPT_PATH.write_text(
                "Авторасшифровка не выполнена: не найден Whisper и/или ffmpeg.\n",
                encoding="utf-8",
            )

    fast_frames = extract_frames(FAST_FRAMES_DIR, "1/120")      # примерно 1 кадр в 2 минуты
    medium_frames = extract_frames(MEDIUM_FRAMES_DIR, "1/300")   # примерно 1 кадр в 5 минут
    overview_frames = extract_frames(FRAMES_DIR, "1/900")        # примерно 1 кадр в 15 минут

    print(f"Saved transcript: {TRANSCRIPT_PATH}")
    print(f"Saved frames_fast: {len(fast_frames)}")
    print(f"Saved frames_medium: {len(medium_frames)}")
    print(f"Saved frames: {len(overview_frames)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
