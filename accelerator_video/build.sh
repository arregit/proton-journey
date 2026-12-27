#!/usr/bin/env bash
# Rebuild the video. Needs ffmpeg, latex and dvisvgm on PATH; see README.md for the Python side.
# usage: KOKORO_DIR=dir/with/model [OUT=file.mp4] ./build.sh [manim quality flags, default: --hd --fps 60]
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
work="${WORK_DIR:-$here/build}"
quality=("$@")
[ ${#quality[@]} -gt 0 ] || quality=(--hd --fps 60)
export PYTHONPATH="$here:$here/..${PYTHONPATH:+:$PYTHONPATH}"
export ACC_VOICE_DIR="$work/voice" ACC_CUE_DIR="$work/cues"
mkdir -p "$work/videos"

python "$here/make_voice.py" "$KOKORO_DIR/kokoro-v1.0.onnx" "$KOKORO_DIR/voices-v1.0.bin" "$ACC_VOICE_DIR"

render() {
    # Each scene gets its own LaTeX folder and cache, which cannot be shared between processes
    local file="$1" scene="$2" dir="$work/scene/$2"
    mkdir -p "$dir"
    printf 'directories:\n  cache: "%s/cache"\ncamera:\n  background_color: "#000000"\n' "$dir" >"$dir/custom_config.yml"
    (cd "$dir" && python -m manimlib "$here/$file" "$scene" -w "${quality[@]}")
    cp "$dir/videos/$scene.mp4" "$work/videos/"
}
for s in S01_Hook S02_Push S03_Linac S04_Speed; do render scenes_a.py "$s"; done
for s in S05_Bend S06_Phase S07_Focus; do render scenes_b.py "$s"; done
for s in S08_Machine S09_Outro; do render scenes_c.py "$s"; done

# Set MUSIC to a 48 kHz wav to use another track instead of the generated score
music="${MUSIC:-$work/music.wav}"
[ -n "${MUSIC:-}" ] || python "$here/make_music.py" "$ACC_CUE_DIR" "$music"
python "$here/mix.py" "$work/videos" "$ACC_CUE_DIR" "$ACC_VOICE_DIR" "$music" "${OUT:-$here/particle_accelerator.mp4}"
