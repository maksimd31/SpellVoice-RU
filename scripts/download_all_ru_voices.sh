#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODEL_DIR="$ROOT_DIR/models"
MANIFEST="/tmp/piper_voices.json"

mkdir -p "$MODEL_DIR"

MANIFEST_URL="https://huggingface.co/rhasspy/piper-voices/resolve/main/voices.json"
if [ ! -f "$MANIFEST" ]; then
  curl -L "$MANIFEST_URL" -o "$MANIFEST"
fi

python3 - <<'PY'
import json
import os
import subprocess

manifest = os.environ.get("MANIFEST")
model_dir = os.environ.get("MODEL_DIR")
base_url = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"

with open(manifest, "r", encoding="utf-8") as f:
    data = json.load(f)

ru = [v for v in data.values() if v.get("language", {}).get("code") == "ru_RU"]

for info in ru:
    files = info.get("files", {})
    for path in sorted(files.keys()):
        if not (path.endswith(".onnx") or path.endswith(".onnx.json")):
            continue
        url = base_url + path
        filename = os.path.basename(path)
        target = os.path.join(model_dir, filename)
        if os.path.exists(target):
            print(f"skip: {filename}")
            continue
        print(f"downloading: {filename}")
        subprocess.run(["curl", "-L", url, "-o", target], check=True)
PY
