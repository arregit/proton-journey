"""Synthesise the voiceover with Kokoro's "bm_george" voice (local, Apache-2.0).

usage: ext_voice.py MODEL.onnx VOICES.bin OUT_DIR
Writes one wav per narration line, and durations.json with the start of every beat.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from make_voice import SR, trim

from narration import NARRATION, beats

VOICE = "bm_george"
SPEED = 1.0
BEAT_GAP, LONG_GAP = 0.55, 1.45  # seconds of silence after a beat marked "|" or "||"
SPOKEN = {"mu,": "mew,", "boson": "bohzon", "Linac4": "Linac four"}  # words the voice gets wrong unless respelled


def synth(tts: Kokoro, text: str, cache: Path) -> np.ndarray:
    for word, spoken in SPOKEN.items():
        text = text.replace(f" {word}", f" {spoken}")
    path = cache / f"{hashlib.sha1(f'{VOICE}{SPEED}{text}'.encode()).hexdigest()}.npy"
    if not path.exists():
        audio, sr = tts.create(text, voice=VOICE, speed=SPEED, lang="en-gb")
        assert sr == SR
        np.save(path, trim(audio))
    return np.load(path)


def main() -> None:
    model, voices, out = sys.argv[1:4]
    out_dir = Path(out)
    cache = out_dir / "cache"
    cache.mkdir(parents=True, exist_ok=True)
    tts = Kokoro(model, voices)
    info = {}
    for key in NARRATION:
        chunks, starts, n = [], [], 0
        for text, long_pause in beats(key):
            audio = synth(tts, text, cache)
            gap = np.zeros(int((LONG_GAP if long_pause else BEAT_GAP) * SR), dtype=np.float32)
            starts.append(n / SR)
            chunks += [audio, gap]
            n += len(audio) + len(gap)
        line = np.concatenate(chunks[:-1])
        sf.write(out_dir / f"{key}.wav", line, SR)
        info[key] = {"duration": len(line) / SR, "starts": starts}
    (out_dir / "durations.json").write_text(json.dumps(info, indent=1))
    print(f"{len(info)} lines, {sum(v['duration'] for v in info.values()) / 60:.2f} min of speech")


if __name__ == "__main__":
    main()
