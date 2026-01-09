# SpellVoice (RU)

SpellVoice is a local open-source text-to-speech project for Russian using Piper.
The default voice is "Denis Medium Voice", mapped here as a mage-style voice.

## Quick start

1) Activate the virtual environment:

```bash
source .venv/bin/activate
```

2) Install dependencies:

```bash
pip install -r requirements.txt
```

3) Download the mage voice model:

```bash
./scripts/download_mage_voice.sh
```

4) Synthesize speech:

```bash
python src/mage_tts.py --text "Я — маг, и теперь твои тексты оживают."
```

Or from a file:

```bash
python src/mage_tts.py --input_file input.txt
```

Audio is saved to `audio/spellvoice_output.wav` by default.

To export MP3, pass an .mp3 output and make sure `ffmpeg` is installed:

```bash
python src/mage_tts.py --text "Я — маг." --output_file audio/spellvoice_output.mp3
```

## Options

- `--model` Path to a Piper model (.onnx)
- `--text` Inline text to synthesize
- `--input_file` UTF-8 text file
- `--output_file` Output WAV file

## System load output
During synthesis the script prints a load line every second, e.g.:

```
[load] 1m=1.23 5m=0.98 15m=0.85 [cpu] 27% [ram] 43% [disk] 61%
```

CPU/RAM/Disk percentages use `psutil` (included in requirements).

## Notes

- The model is downloaded from the open-source Piper voices repository.
- If you want a different Russian voice, replace the model files in `models/`,
  ensure the config is named `<model>.onnx.json`, and pass the path with
  `--model`.
