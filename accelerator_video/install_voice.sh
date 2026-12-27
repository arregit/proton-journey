#!/usr/bin/env bash
# Install the Kokoro voice model (about 340 MB) and a Python environment that can run it. Needs uv.
# usage: ./install_voice.sh [DIR, default: ~/.local/share/kokoro]
set -euo pipefail

dir="${1:-$HOME/.local/share/kokoro}"
mkdir -p "$dir"
dir="$(cd "$dir" && pwd)"
release=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0

matches() { echo "$2  $1" | shasum -a 256 --check --status; }

fetch() {
    local file="$dir/$1" sha="$2"
    if [ -f "$file" ] && matches "$file" "$sha"; then
        echo "$1 already installed"
        return
    fi
    echo "Downloading $1"
    curl -fL --progress-bar -o "$file.part" "$release/$1"
    matches "$file.part" "$sha" || { echo "Checksum mismatch, not installed: $file.part" >&2; exit 1; }
    mv "$file.part" "$file"
}
fetch kokoro-v1.0.onnx 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
fetch voices-v1.0.bin bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d

[ -x "$dir/venv/bin/python" ] || uv venv --python 3.12 "$dir/venv"
uv pip install --python "$dir/venv/bin/python" kokoro-onnx==0.6.1 soundfile==0.14.0

"$dir/venv/bin/python" - "$dir" <<'PY'
import sys

import soundfile as sf
from kokoro_onnx import Kokoro

d = sys.argv[1]
audio, sr = Kokoro(f"{d}/kokoro-v1.0.onnx", f"{d}/voices-v1.0.bin").create(
    "The voice model is installed.", voice="am_michael", lang="en-us")
sf.write(f"{d}/test.wav", audio, sr)
PY
echo "Installed in $dir. Listen to the test with: afplay '$dir/test.wav'"
