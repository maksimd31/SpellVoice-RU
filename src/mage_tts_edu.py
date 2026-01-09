"""
SpellVoice (учебная версия)

Этот файл — учебная версия основного скрипта с подробными
поясняющими комментариями для студентов.
"""

# Импорты стандартной библиотеки для CLI, файлов, процессов и времени.
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

# Опциональная зависимость для метрик ресурсов системы.
try:
    import psutil
except ImportError:  # Опционально для учебного режима.
    psutil = None

# Корень проекта вычисляется относительно текущего файла.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Пути по умолчанию для модели, аудио и входного текста.
DEFAULT_MODEL = PROJECT_ROOT / "models" / "Denis Medium Voice.onnx"
DEFAULT_OUTPUT = PROJECT_ROOT / "audio" / "spellvoice_output.wav"
DEFAULT_INPUT = PROJECT_ROOT / "input.txt"


def build_parser() -> argparse.ArgumentParser:
    """Определяем CLI-аргументы и значения по умолчанию."""
    # Создаем парсер аргументов с описанием.
    parser = argparse.ArgumentParser(
        description="SpellVoice: локальный русский TTS с голосом в стиле мага (Piper)."
    )
    # Путь к модели (.onnx).
    parser.add_argument(
        "--model",
        default=str(DEFAULT_MODEL),
        help="Путь к модели Piper (.onnx).",
    )
    # Опциональный текст напрямую.
    parser.add_argument(
        "--text",
        help="Текст для озвучки. Если не задан, читается из --input_file.",
    )
    # Опциональный файл (по умолчанию input.txt).
    parser.add_argument(
        "--input_file",
        default=str(DEFAULT_INPUT),
        help="UTF-8 файл с текстом (по умолчанию: input.txt).",
    )
    # Выходной файл (по умолчанию WAV).
    parser.add_argument(
        "--output_file",
        default=str(DEFAULT_OUTPUT),
        help="Выходной аудиофайл (WAV или MP3).",
    )
    return parser


def get_piper_command() -> list[str] | None:
    """Ищем Piper CLI в PATH."""
    piper_cmd = shutil.which("piper")
    if not piper_cmd:
        return None
    return [piper_cmd]


def get_ffmpeg_command() -> list[str] | None:
    """Ищем ffmpeg в PATH (нужен для MP3)."""
    ffmpeg_cmd = shutil.which("ffmpeg")
    if not ffmpeg_cmd:
        return None
    return [ffmpeg_cmd]


def needs_mp3(output_path: Path) -> bool:
    """Проверяем, нужен ли MP3 по расширению файла."""
    return output_path.suffix.lower() == ".mp3"


def convert_wav_to_mp3(ffmpeg_cmd: list[str], wav_path: Path, mp3_path: Path) -> None:
    """Конвертируем WAV в MP3 с помощью ffmpeg."""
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
    """Печатаем нагрузку и ресурсы каждую секунду."""
    while not stop_event.is_set():
        parts: list[str] = []
        # Load average доступен на Unix-подобных системах.
        if hasattr(os, "getloadavg"):
            load1, load5, load15 = os.getloadavg()
            parts.append(f"[load] 1m={load1:.2f} 5m={load5:.2f} 15m={load15:.2f}")
        else:
            parts.append("[load] unavailable")

        # CPU/RAM/Disk через psutil.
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
    """Проверяем наличие .onnx и .onnx.json."""
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")

    config_path = Path(str(model_path) + ".json")
    if not config_path.exists():
        raise FileNotFoundError(
            "Piper model config not found. Expected: "
            f"{config_path}"
        )


def load_text(args: argparse.Namespace) -> str:
    """Берем текст из --text или из файла."""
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
    """Точка входа: читаем текст, запускаем Piper, сохраняем аудио."""
    parser = build_parser()
    args = parser.parse_args()

    piper_cmd = get_piper_command()
    if not piper_cmd:
        print("✗ Piper не найден. Установите зависимости.")
        print("  Пример: pip install -r requirements.txt")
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

    # Если нужен MP3, сначала пишем WAV во временный файл.
    if needs_mp3(output_path):
        ffmpeg_cmd = get_ffmpeg_command()
        if not ffmpeg_cmd:
            print("✗ ffmpeg не найден. Установите его для экспорта MP3.")
            sys.exit(1)
        temp_wav = Path(tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name)
        piper_output = temp_wav
    else:
        piper_output = output_path

    # Собираем команду Piper.
    cmd = [
        *piper_cmd,
        "--model",
        str(model_path),
        "--output_file",
        str(piper_output),
    ]

    # Запускаем мониторинг нагрузки в отдельном потоке.
    stop_event = threading.Event()
    load_thread = threading.Thread(
        target=display_system_load, args=(stop_event,), daemon=True
    )
    load_thread.start()

    try:
        # Запускаем Piper и передаем текст через stdin.
        piper_proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, text=True)
        piper_proc.communicate(text)
        if piper_proc.returncode != 0:
            raise subprocess.CalledProcessError(piper_proc.returncode, cmd)
        # Конвертируем в MP3, если нужно.
        if needs_mp3(output_path):
            convert_wav_to_mp3(ffmpeg_cmd, piper_output, output_path)
    except subprocess.CalledProcessError as exc:
        print(f"✗ Ошибка Piper: {exc}")
        sys.exit(1)
    finally:
        # Останавливаем мониторинг и удаляем временный WAV.
        stop_event.set()
        load_thread.join(timeout=2)
        if needs_mp3(output_path) and piper_output.exists():
            piper_output.unlink(missing_ok=True)

    size_kb = os.path.getsize(output_path) / 1024
    print("✓ Аудио сохранено")
    print(f"  Файл: {output_path}")
    print(f"  Размер: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
