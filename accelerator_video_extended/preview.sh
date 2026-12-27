#!/usr/bin/env bash
# Play one scene live in a window, without sound and without writing a video. Needs the voice from an earlier build.
# usage: ./preview.sh SCENE [manim flags]   e.g. ./preview.sh E02_Source, or with -n 14 to start at animation 14
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
work="${WORK_DIR:-$here/build}"
export PYTHONPATH="$here:$here/../accelerator_video_long:$here/../accelerator_video:$here/.."
export ACC_VOICE_DIR="$work/voice" ACC_CUE_DIR="$work/preview/cues" PYTHONDONTWRITEBYTECODE=1

mkdir -p "$work/preview"
cd "$work/preview"
printf 'camera:\n  background_color: "#000000"\n' >custom_config.yml
scene="$1"
shift
exec python -m manimlib "$(grep -l "^class $scene(" "$here"/ext_[a-j].py)" "$scene" "$@"
