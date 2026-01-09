"""
SpellVoice: local open-source TTS using Piper with a Russian "mage" voice.
"""

# Project overview:
# - Local TTS for Russian using Piper (no cloud/API).
# - Reads text from CLI or input.txt and outputs WAV/MP3.
# - Shows system load during synthesis.

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

try:
    import psutil
except ImportError:  # pragma: no cover - optional runtime dependency
    psutil = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MODEL = PROJECT_ROOT / "models" / "Denis Medium Voice.onnx"
DEFAULT_OUTPUT = PROJECT_ROOT / "audio" / "spellvoice_output.wav"
DEFAULT_INPUT = PROJECT_ROOT / "input.txt"


def build_parser() -> argparse.ArgumentParser:
    """Build CLI argument parser for SpellVoice."""
    parser = argparse.ArgumentParser(
        description="SpellVoice: local Russian TTS with a mage-style voice (Piper)."
    )
    parser.add_argument(
        "--model",
        default=str(DEFAULT_MODEL),
        help="Path to Piper model (.onnx).",
    )
    parser.add_argument(
        "--text",
        help="Text to synthesize. If omitted, reads from --input_file.",
    )
    parser.add_argument(
        "--input_file",
        default=str(DEFAULT_INPUT),
        help="UTF-8 text file for synthesis (default: input.txt).",
    )
    parser.add_argument(
        "--output_file",
        default=str(DEFAULT_OUTPUT),
        help="Output audio file (WAV or MP3).",
    )
    return parser


def get_piper_command() -> list[str] | None:
    """Return Piper CLI command if available in PATH."""
    piper_cmd = shutil.which("piper")
    if not piper_cmd:
        return None
    return [piper_cmd]


def get_ffmpeg_command() -> list[str] | None:
    """Return ffmpeg command if available in PATH."""
    ffmpeg_cmd = shutil.which("ffmpeg")
    if not ffmpeg_cmd:
        return None
    return [ffmpeg_cmd]


def needs_mp3(output_path: Path) -> bool:
    """Check if output should be MP3 based on file extension."""
    return output_path.suffix.lower() == ".mp3"


def convert_wav_to_mp3(ffmpeg_cmd: list[str], wav_path: Path, mp3_path: Path) -> None:
    """Convert WAV to MP3 using ffmpeg."""
    cmd = [
        *ffmpeg_cmd,
        "-y",
        "-i",
        str(wav_path),
        "-codec:a",
        "libmp3lame",
        "-qscale:a",
        "2",
        str(mp3_path),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def display_system_load(stop_event: threading.Event, interval_sec: float = 1.0) -> None:
    """Print system load and resource usage until stop_event is set."""
    while not stop_event.is_set():
        parts: list[str] = []
        if hasattr(os, "getloadavg"):
            load1, load5, load15 = os.getloadavg()
            parts.append(f"[load] 1m={load1:.2f} 5m={load5:.2f} 15m={load15:.2f}")
        else:
            parts.append("[load] unavailable")

        if psutil:
            cpu = psutil.cpu_percent(interval=None)
            mem = psutil.virtual_memory().percent
            disk = psutil.disk_usage(str(PROJECT_ROOT)).percent
            parts.append(f"[cpu] {cpu:.0f}% [ram] {mem:.0f}% [disk] {disk:.0f}%")
        else:
            parts.append("[cpu/ram/disk] psutil not installed")

        print(" ".join(parts), flush=True)
        time.sleep(interval_sec)


def ensure_model_files(model_path: Path) -> None:
    """Ensure Piper model and config files exist."""
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")

    config_path = Path(str(model_path) + ".json")
    if not config_path.exists():
        raise FileNotFoundError(
            "Piper model config not found. Expected: "
            f"{config_path}"
        )


def load_text(args: argparse.Namespace) -> str:
    """Load input text from CLI args or default file."""
    if args.text:
        return args.text
    input_path = Path(args.input_file) if args.input_file else None
    if not input_path:
        raise ValueError("Provide --text or --input_file")
    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_path}. "
            "Create input.txt or pass --text."
        )
    return input_path.read_text(encoding="utf-8")


def main() -> None:
    """Run SpellVoice synthesis flow."""
    parser = build_parser()
    args = parser.parse_args()

    piper_cmd = get_piper_command()
    if not piper_cmd:
        print("✗ Piper not found. Install dependencies first.")
        print("  Example: pip install -r requirements.txt")
        sys.exit(1)

    model_path = Path(args.model)
    try:
        ensure_model_files(model_path)
        text = load_text(args)
    except (FileNotFoundError, ValueError) as exc:
        print(f"✗ {exc}")
        sys.exit(1)

    output_path = Path(args.output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if needs_mp3(output_path):
        ffmpeg_cmd = get_ffmpeg_command()
        if not ffmpeg_cmd:
            print("✗ ffmpeg not found. Install it to export MP3.")
            sys.exit(1)
        temp_wav = Path(tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name)
        piper_output = temp_wav
    else:
        piper_output = output_path

    cmd = [
        *piper_cmd,
        "--model",
        str(model_path),
        "--output_file",
        str(piper_output),
    ]

    stop_event = threading.Event()
    load_thread = threading.Thread(
        target=display_system_load, args=(stop_event,), daemon=True
    )
    load_thread.start()

    try:
        piper_proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, text=True)
        piper_proc.communicate(text)
        if piper_proc.returncode != 0:
            raise subprocess.CalledProcessError(piper_proc.returncode, cmd)
        if needs_mp3(output_path):
            convert_wav_to_mp3(ffmpeg_cmd, piper_output, output_path)
    except subprocess.CalledProcessError as exc:
        print(f"✗ Piper failed: {exc}")
        sys.exit(1)
    finally:
        stop_event.set()
        load_thread.join(timeout=2)
        if needs_mp3(output_path) and piper_output.exists():
            piper_output.unlink(missing_ok=True)

    size_kb = os.path.getsize(output_path) / 1024
    print("✓ Audio saved")
    print(f"  File: {output_path}")
    print(f"  Size: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
