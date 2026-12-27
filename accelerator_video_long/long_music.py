"""Original score for the long video: one movement per chapter, using the first video's instruments.

usage: long_music.py CUE_DIR OUT.wav
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from make_music import BAR, BEAT, CHORDS, PROGRESSIONS, SCALE, SR, add, bass, pad, piano, reverb

# Chapter title, transposition in semitones, and per scene (progression, intensity from 0 to 3)
CHAPTERS = [
    ("One equation", 0, {"L01_Hook": ("home", 2), "L02_Source": ("home", 1)}),
    ("Pushing", -2, {"L03_Push": ("home", 1), "L04_Linac": ("rise", 2), "L05_Stability": ("turn", 1)}),
    ("Bending and focusing", 3, {"L06_Bend": ("home", 1), "L07_Foil": ("turn", 1), "L08_Focus": ("rise", 2)}),
    ("Phase space and resonances", -4, {
        "L09_PhaseSpace": ("turn", 0), "L10_Resonance": ("turn", 1), "L11_Triangle": ("rise", 2), "L12_TuneMap": ("turn", 1)}),
    ("Transfer and transition", 1, {
        "L13_Transfer": ("home", 2), "L14_Speed": ("turn", 0), "L15_Transition": ("rise", 1), "L16_AboveTransition": ("turn", 1)}),
    ("The bucket", -1, {"L17_Jump": ("turn", 2), "L18_Split": ("rise", 1)}),
    ("Instabilities", -5, {
        "L19_Wakes": ("turn", 0), "L20_Instability": ("turn", 2), "L21_HeadTail": ("rise", 1), "L22_Cures": ("home", 1)}),
    ("The Large Hadron Collider", 2, {"L23_LHC": ("home", 2), "L24_Ramp": ("rise", 2), "L25_Protect": ("turn", 1)}),
    ("Collisions", 0, {
        "L26_Target": ("rise", 1), "L27_Luminosity": ("turn", 1), "L28_Collision": ("home", 3), "L29_Outro": ("home", 1)}),
]
PLAN = {name: plan for _, _, scenes in CHAPTERS for name, plan in scenes.items()}
PATTERNS = [(0, 2, 3, 4, 2, 3, 1, 2), (0, 1, 3, 2, 4, 3, 2, 1), (0, 3, 2, 4, 1, 3, 2, 4)]
RMS = 0.05


def movement(index: int, durations: dict[str, float]) -> np.ndarray:
    _, shift, plan = CHAPTERS[index]
    ends = np.cumsum([durations[name] for name in plan])
    names = list(plan)
    total = ends[-1]
    mix = np.zeros((int(total * SR), 2))
    rng = np.random.default_rng(74 + index)
    pattern = PATTERNS[index % len(PATTERNS)]
    n_bars = int((total - 6) / BAR)
    note = 4

    def play(time: float, midi: int, level: int) -> None:
        add(mix, piano(midi + shift, level), time + rng.normal(0, 0.008))

    for b in range(n_bars):
        t0 = 0.3 + b * BAR
        prog, level = plan[names[np.searchsorted(ends, t0 + 0.5 * BAR)]]
        root, tones = CHORDS[PROGRESSIONS[prog][b % 4]]
        add(mix, pad([m + shift for m in [*tones[1:4], root + 12]], BAR), t0 - 0.4)
        if level > 0:
            add(mix, bass(root + shift, BAR), t0)
        play(t0, root + 12, 2)
        if level == 0:
            for beat, tone in ((0.5, 1), (1.5, 3), (3, 2)):
                play(t0 + beat * BEAT, tones[tone], 2)
        elif level == 1:
            for beat, tone in zip(np.arange(0.5, 4, 1), pattern[1:5]):
                play(t0 + beat * BEAT, tones[tone], 2)
        else:
            for i, tone in enumerate(pattern):
                play(t0 + i / 2 * BEAT, tones[tone], 2 if i % 4 else 3)
                if level == 3:
                    play(t0 + (i / 2 + 0.25) * BEAT, tones[pattern[-i]] + 12, 1)

        # A slow melody that steps through the scale, resting every fourth bar
        if b % 4 != 3 and b >= 4:
            for beat in ((0, 2.5) if b % 2 == 0 else (1,)):
                note = int(np.clip(note + rng.choice([-2, -1, 1, 2]), 0, len(SCALE) - 1))
                near = [i for i in range(len(SCALE)) if SCALE[i] % 12 in {x % 12 for x in tones}]
                note = min(near, key=lambda i: abs(i - note))
                play(t0 + beat * BEAT, SCALE[note] + (12 if level == 3 else 0), 3)

    t_end = 0.3 + n_bars * BAR
    add(mix, pad([m + shift for m in (62, 66, 69, 50)], 3), t_end - 0.4)
    for i, m in enumerate((38, 50, 57, 62, 66, 69, 74)):
        play(t_end + 0.06 * i, m, 3)
    mix = reverb(mix)
    t = np.arange(len(mix)) / SR
    mix *= (np.minimum(t / 1.0, 1) * np.clip((total - t) / 2.0, 0, 1))[:, None]
    return (mix * RMS / np.sqrt(np.mean(mix**2))).astype(np.float32)


def main() -> None:
    cue_dir, out = Path(sys.argv[1]), sys.argv[2]
    durations = {n: json.loads((cue_dir / f"{n}.json").read_text())["duration"] for n in PLAN}
    total = 0.0
    with sf.SoundFile(out, "w", SR, 2, subtype="PCM_16") as f:
        for i in range(len(CHAPTERS)):
            part = movement(i, durations)
            assert np.abs(part).max() < 1, "music clips"
            f.write(part)
            total += len(part) / SR
            piano.cache_clear()  # each note is several megabytes
    print(f"music: {total / 60:.2f} min in {len(CHAPTERS)} movements")


if __name__ == "__main__":
    main()
