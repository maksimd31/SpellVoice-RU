#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODEL_DIR="$ROOT_DIR/models"

mkdir -p "$MODEL_DIR"

MODEL_BASE="ru_RU-dmitri-medium"
MODEL_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/ru/ru_RU/dmitri/medium/${MODEL_BASE}.onnx"
CONFIG_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/ru/ru_RU/dmitri/medium/${MODEL_BASE}.onnx.json"

curl -L "$MODEL_URL" -o "$MODEL_DIR/${MODEL_BASE}.onnx"
curl -L "$CONFIG_URL" -o "$MODEL_DIR/${MODEL_BASE}.onnx.json"

echo "✓ Downloaded mage voice model to $MODEL_DIR"
