"""Synthesise the voiceover with Kokoro (local, Apache-2.0).

usage: make_voice.py MODEL.onnx VOICES.bin OUT_DIR
Writes one wav per narration line, and durations.json with the start of every beat.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from narration import NARRATION, beats

VOICE = "am_michael"
SPEED = 1.06
BEAT_GAP = 0.32  # seconds of silence between beats
SR = 24000


def trim(x: np.ndarray, thresh: float = 0.004, pad: int = 1200) -> np.ndarray:
    loud = np.flatnonzero(np.abs(x) > thresh)
    return x[max(loud[0] - pad, 0):loud[-1] + pad]


def synth(tts: Kokoro, text: str, cache: Path) -> np.ndarray:
    cache.mkdir(exist_ok=True)
    name = hashlib.sha1(f"{VOICE}{SPEED}{text}".encode()).hexdigest()
    path = cache / f"{name}.npy"
    if not path.exists():
        audio, sr = tts.create(text, voice=VOICE, speed=SPEED, lang="en-us")
        assert sr == SR
        np.save(path, trim(audio))
    return np.load(path)


def main() -> None:
    model, voices, out = sys.argv[1:4]
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tts = Kokoro(model, voices)
    gap = np.zeros(int(BEAT_GAP * SR), dtype=np.float32)
    info = {}
    for key in NARRATION:
        chunks, starts, n = [], [], 0
        for text in beats(key):
            audio = synth(tts, text, out_dir / "cache")
            starts.append(n / SR)
            chunks += [audio, gap]
            n += len(audio) + len(gap)
        line = np.concatenate(chunks[:-1])
        sf.write(out_dir / f"{key}.wav", line, SR)
        info[key] = {"duration": len(line) / SR, "starts": starts}
    (out_dir / "durations.json").write_text(json.dumps(info, indent=1))
    total = sum(v["duration"] for v in info.values())
    print(f"{len(info)} lines, {total / 60:.2f} min of speech")


if __name__ == "__main__":
    main()
