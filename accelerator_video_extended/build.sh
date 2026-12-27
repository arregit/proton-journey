#!/usr/bin/env bash
# Rebuild the extended video. Needs ffmpeg, latex and dvisvgm on PATH; see README.md for the Python side.
# usage: KOKORO_DIR=dir/with/model [JOBS=2] [OUT=file.mp4] ./build.sh [manim quality flags, default: --hd --fps 60]
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
first="$here/../accelerator_video"
long="$here/../accelerator_video_long"
mkdir -p "${WORK_DIR:=$here/build}"
work="$(cd "$WORK_DIR" && pwd)"
export work here
[ $# -gt 0 ] || set -- --hd --fps 60
export quality="$*"
export PYTHONPATH="$here:$long:$first:$here/..${PYTHONPATH:+:$PYTHONPATH}"
export ACC_VOICE_DIR="$work/voice" ACC_CUE_DIR="$work/cues"
mkdir -p "$work/videos"

# Run as a module from here: started by path, it would read an earlier video's narration.py
kokoro="$(cd "$KOKORO_DIR" && pwd)"
(cd "$here" && python -m ext_voice "$kokoro/kokoro-v1.0.onnx" "$kokoro/voices-v1.0.bin" "$ACC_VOICE_DIR")

render() {
    # Each scene gets its own LaTeX folder and cache, which cannot be shared between processes
    local scene="$1" dir="$work/scene/$1" file flags
    file="$(grep -l "^class $scene(" "$here"/ext_[a-j].py)"
    read -ra flags <<<"$quality"
    mkdir -p "$dir/latex"
    printf 'directories:\n  cache: "%s/cache"\n  latex_cache: "%s/latex"\ncamera:\n  background_color: "#000000"\n' \
        "$dir" "$dir" >"$dir/custom_config.yml"
    (cd "$dir" && python -m manimlib "$file" "$scene" -w "${flags[@]}" >log.txt 2>&1) || {
        echo "$scene failed, see $dir/log.txt" >&2
        return 1
    }
    cp "$dir/videos/$scene.mp4" "$work/videos/"
    echo "$scene done"
}
export -f render
grep -ho '^class E[0-9]*_[A-Za-z]*' "$here"/ext_[a-j].py | cut -c7- |
    xargs -P "${JOBS:-2}" -I{} bash -euo pipefail -c 'render {}'

# Set MUSIC to a 48 kHz stereo wav to use another track instead of the generated score
music="${MUSIC:-$work/music.wav}"
[ -n "${MUSIC:-}" ] || python "$here/ext_music.py" "$ACC_CUE_DIR" "$music"
python "$here/ext_mix.py" "$work/videos" "$ACC_CUE_DIR" "$ACC_VOICE_DIR" "$music" "${OUT:-$here/particle_accelerator_extended.mp4}"
