# Setup and Project Notes (SpellVoice)

## What this project is
- A clean local TTS project with no Google dependencies.
- Built around the open-source Piper TTS engine.
- Uses a Russian male voice model as the "mage" voice.

## What was done (high level)
1) Added a minimal Python entry point: `src/mage_tts.py`.
2) Added a model download script for the mage voice.
3) Created a dedicated virtual environment at `.venv`.
4) Added `input.txt` for text-from-file usage.
5) Wrote documentation and usage steps.

## File layout
- `README.md` quick start and usage.
- `requirements.txt` minimal dependencies (Piper).
- `src/mage_tts.py` CLI entry point for synthesis.
- `scripts/download_mage_voice.sh` downloads the model and config.
- `models/` storage for the Piper model and config.
- `docs/SETUP.md` detailed notes.
- `input.txt` default file for synthesis.

## Why Piper
- Fully local, open-source, and lightweight.
- Has ready-to-use Russian voices on Hugging Face.
- Simple CLI integration for reliable synthesis.

## Changing the voice
- Download another Piper Russian model.
- Place `.onnx` and `.onnx.json` in `models/`.
- Run with `--model models/<your_model>.onnx`.

## Troubleshooting
- If Piper is missing: `pip install -r requirements.txt`.
- If the config file is missing: ensure `.onnx.json` is next to `.onnx`.
- If audio is silent: try a different model or shorter text.
- If text from file fails: make sure `input.txt` exists or pass `--input_file`.
