"""Synthesise an original ambient piano score, with intensity following the scenes.

usage: make_music.py CUE_DIR OUT.wav
"""
import json
import sys
from functools import cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000
BPM = 74
BEAT = 60 / BPM
BAR = 4 * BEAT

# (bass note, chord tones) as midi numbers. D major, leaning on open voicings.
CHORDS = {
    "Dmaj9": (38, [57, 61, 64, 66, 69]),
    "Bm11": (35, [57, 62, 64, 66, 69]),
    "Gmaj9": (43, [57, 59, 62, 66, 69]),
    "Asus": (45, [57, 59, 62, 64, 69]),
    "F#m7": (42, [57, 61, 64, 66, 69]),
    "Em9": (40, [55, 59, 62, 66, 71]),
    "A/G": (43, [57, 61, 64, 69, 71]),
}
PROGRESSIONS = {
    "home": ["Dmaj9", "Bm11", "Gmaj9", "Asus"],
    "rise": ["Gmaj9", "A/G", "F#m7", "Bm11"],
    "turn": ["Em9", "F#m7", "Gmaj9", "Asus"],
}
# Scene -> (progression, intensity from 0 to 3)
PLAN = {
    "S01_Hook": ("home", 2),
    "S02_Push": ("home", 1),
    "S03_Linac": ("rise", 2),
    "S04_Speed": ("turn", 0),
    "S05_Bend": ("home", 1),
    "S06_Phase": ("turn", 2),
    "S07_Focus": ("rise", 1),
    "S08_Machine": ("home", 3),
    "S09_Outro": ("rise", 1),
}
SCALE = [62, 64, 66, 69, 71, 74, 76, 78, 81]


@cache
def piano(midi: int, level: int) -> np.ndarray:
    """Soft felt-like piano note. level 1..4 sets both loudness and brightness."""
    f0 = 440 * 2 ** ((midi - 69) / 12)
    dur = float(np.clip(7.5 - (midi - 36) * 0.09, 2.5, 7.5))
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros((len(t), 2))
    stiffness = 0.00035
    rng = np.random.default_rng(midi)
    for k in range(1, 11):
        f = f0 * k * np.sqrt(1 + stiffness * k**2)
        if f > 9000:
            break
        amp = np.exp(-(k - 1) * (0.72 - 0.10 * level)) / k**0.4
        decay = (0.55 + 0.0022 * f) * (1 + 0.25 * (k - 1))
        env = 0.7 * np.exp(-t * decay * 2.2) + 0.3 * np.exp(-t * decay * 0.6)
        for ch, detune in enumerate((-0.0004, 0.0004)):
            phase = rng.uniform(0, 2 * np.pi)
            out[:, ch] += amp * env * np.sin(2 * np.pi * f * (1 + detune) * t + phase)
    thump = rng.normal(size=len(t)) * np.exp(-t * 90)
    thump = sosfilt(butter(2, 500, fs=SR, output="sos"), thump)
    out += 0.10 * thump[:, None]
    attack = np.minimum(t / 0.007, 1)
    release = np.minimum((dur - t) / 0.4, 1)
    pan = np.clip((midi - 62) / 60, -0.35, 0.35)
    out *= (attack * release)[:, None] * np.array([1 - pan, 1 + pan])
    return out * 0.05 * level


def pad(notes: list[int], dur: float) -> np.ndarray:
    t = np.arange(int((dur + 2.5) * SR)) / SR
    out = np.zeros((len(t), 2))
    for i, m in enumerate(notes):
        f = 440 * 2 ** ((m - 69) / 12)
        for ch in range(2):
            wobble = 0.0012 * np.sin(2 * np.pi * (0.13 + 0.03 * i) * t + ch * 1.7 + i)
            ph = 2 * np.pi * f * (t + wobble / 3)
            out[:, ch] += np.sin(ph) + 0.28 * np.sin(2 * ph + 0.5) + 0.10 * np.sin(3 * ph)
    env = np.minimum(t / 1.8, 1) * np.clip((dur + 2.5 - t) / 2.5, 0, 1)
    return out * (env**1.5)[:, None] * 0.018


def bass(midi: int, dur: float) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    f = 440 * 2 ** ((midi - 69) / 12)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    env = np.minimum(t / 0.05, 1) * np.exp(-t * 0.35) * np.minimum((dur - t) / 0.5, 1)
    return np.repeat((x * env * 0.07)[:, None], 2, axis=1)


def add(mix: np.ndarray, x: np.ndarray, time: float) -> None:
    i = int(time * SR)
    if 0 <= i < len(mix):
        x = x[: len(mix) - i]
        mix[i:i + len(x)] += x


def reverb(x: np.ndarray, seconds: float = 3.2, wet: float = 0.32) -> np.ndarray:
    rng = np.random.default_rng(0)
    t = np.arange(int(seconds * SR)) / SR
    out = np.empty_like(x)
    for ch in range(2):
        ir = rng.normal(size=len(t)) * np.exp(-t * 6.9 / seconds) * np.minimum(t / 0.02, 1)
        ir = sosfilt(butter(2, [180, 4200], btype="band", fs=SR, output="sos"), ir)
        ir /= np.sqrt(np.sum(ir**2))
        out[:, ch] = x[:, ch] + wet * fftconvolve(x[:, ch], ir)[: len(x)]
    return out


def main() -> None:
    cue_dir, out = sys.argv[1:3]
    scenes = []
    start = 0.0
    for name in PLAN:
        dur = json.loads((Path(cue_dir) / f"{name}.json").read_text())["duration"]
        scenes.append((start, start + dur, name))
        start += dur
    total = start
    mix = np.zeros((int(total * SR), 2))
    rng = np.random.default_rng(74)

    n_bars = int((total - 7) / BAR)
    note = 4
    for b in range(n_bars):
        t0 = 0.3 + b * BAR
        name = next(n for s, e, n in scenes if s <= t0 + 0.5 * BAR < e)
        prog, level = PLAN[name]
        root, tones = CHORDS[PROGRESSIONS[prog][b % 4]]

        def play(beat, midi, vel, t0=t0):
            human = rng.normal(0, 0.008)
            add(mix, piano(midi, vel), t0 + beat * BEAT + human)

        add(mix, pad(tones[1:4] + [root + 12], BAR), t0 - 0.4)
        if level > 0:
            add(mix, bass(root, BAR), t0)
        play(0, root + 12, 2)
        if level == 0:
            for beat, tone in ((0.5, 1), (1.5, 3), (3, 2)):
                play(beat, tones[tone], 2)
        elif level == 1:
            for beat, tone in zip(np.arange(0.5, 4, 1), (0, 2, 3, 1)):
                play(beat, tones[tone], 2)
            play(2, tones[4], 1)
        else:
            pattern = (0, 2, 3, 4, 2, 3, 1, 2)
            for i, tone in enumerate(pattern):
                play(i / 2, tones[tone], 2 if i % 4 else 3)
            if level == 3:
                for i in range(8):
                    play(i / 2 + 0.25, tones[pattern[-i]] + 12, 1)

        # A slow melody that steps through the scale, resting every fourth bar
        if b % 4 != 3 and b >= 4:
            for beat in ((0, 2.5) if b % 2 == 0 else (1,)):
                note = int(np.clip(note + rng.choice([-2, -1, 1, 2]), 0, len(SCALE) - 1))
                near = [i for i in range(len(SCALE)) if SCALE[i] % 12 in {x % 12 for x in tones}]
                note = min(near, key=lambda i: abs(i - note))
                play(beat, SCALE[note] + (12 if level == 3 else 0), 3)

    # Final chord under the end card
    t_end = 0.3 + n_bars * BAR
    add(mix, pad([62, 66, 69, 50], 4), t_end - 0.4)
    add(mix, bass(38, 6), t_end)
    for i, m in enumerate((38, 50, 57, 62, 66, 69, 74)):
        add(mix, piano(m, 3), t_end + 0.06 * i)

    mix = reverb(mix)
    t = np.arange(len(mix)) / SR
    mix *= (np.minimum(t / 1.0, 1) * np.clip((total - t) / 2.5, 0, 1))[:, None]
    mix *= 0.7 / np.abs(mix).max()
    sf.write(out, mix, SR, subtype="PCM_16")
    print(f"music: {total:.1f}s, {n_bars} bars, rms {20 * np.log10(np.sqrt(np.mean(mix**2))):.1f} dBFS")


if __name__ == "__main__":
    main()
