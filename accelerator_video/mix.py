"""Join the rendered scenes, lay the voiceover on its cues, duck the music, write subtitles.

usage: mix.py VIDEO_DIR CUE_DIR VOICE_DIR MUSIC.wav OUT.mp4 [FFMPEG]
To use another track, pass any wav as MUSIC.wav; it is trimmed or padded to length.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly

from make_music import PLAN
from narration import beats

SR = 48000
VOICE_RMS_DB = -17.0
MUSIC_UNDER_DB = -34.0  # while someone is talking
MUSIC_OPEN_DB = -24.0  # in the pauses
CEILING = 0.84  # leaves headroom for AAC overshoot


def db(x: float) -> float:
    return 10 ** (x / 20)


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x**2)))


def stamp(t: float) -> str:
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def wrap(text: str, width: int = 84) -> list[str]:
    """Split a beat into subtitle-sized pieces on word boundaries."""
    pieces, line = [], ""
    for word in text.split():
        if line and len(line) + len(word) + 1 > width:
            pieces.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return pieces + [line]


def main() -> None:
    video_dir, cue_dir, voice_dir = map(Path, sys.argv[1:4])
    music_file, out = Path(sys.argv[4]), Path(sys.argv[5])
    ffmpeg = sys.argv[6] if len(sys.argv) > 6 else "ffmpeg"
    durations = json.loads((voice_dir / "durations.json").read_text())

    cues = {name: json.loads((cue_dir / f"{name}.json").read_text()) for name in PLAN}
    total = sum(c["duration"] for c in cues.values())
    voice = np.zeros(int(total * SR) + SR)
    subs, offset, last_end = [], 0.0, -1.0
    for cue in cues.values():
        for t, key in cue["cues"]:
            start = offset + t
            assert start >= last_end - 0.01, f"{key} starts before the previous line ends"
            x, sr = sf.read(voice_dir / f"{key}.wav")
            x = resample_poly(x, SR // sr, 1)
            i = int(start * SR)
            voice[i:i + len(x)] += x
            info = durations[key]
            last_end = start + info["duration"]
            ends = info["starts"][1:] + [info["duration"]]
            for text, a, b in zip(beats(key), info["starts"], ends):
                pieces = wrap(text)
                sizes = np.cumsum([0] + [len(p) for p in pieces]) / sum(map(len, pieces))
                for p, u, v in zip(pieces, sizes[:-1], sizes[1:]):
                    subs.append((start + a + u * (b - a), start + a + v * (b - a), p))
        offset += cue["duration"]
    voice = voice[:int(total * SR)]

    active = np.abs(voice) > 0.01
    voice *= db(VOICE_RMS_DB) / rms(voice[active])
    talking = maximum_filter1d(active.astype(np.float32), int(0.7 * SR))
    talking = uniform_filter1d(talking, int(0.6 * SR))

    music, sr = sf.read(music_file, always_2d=True)
    assert sr == SR, f"music must be {SR} Hz"
    music = np.repeat(music, 2, axis=1) if music.shape[1] == 1 else music
    music = np.pad(music, ((0, max(len(voice) - len(music), 0)), (0, 0)))[:len(voice)]
    music /= rms(music)
    gain_db = MUSIC_OPEN_DB + talking * (MUSIC_UNDER_DB - MUSIC_OPEN_DB)
    mix = voice[:, None] + music * (10 ** (gain_db / 20))[:, None]
    # Gentle limiter on voice peaks
    knee = 0.6
    over = np.abs(mix) > knee
    mix[over] = np.sign(mix[over]) * (knee + (CEILING - knee) * np.tanh((np.abs(mix[over]) - knee) / (CEILING - knee)))

    wav = out.with_suffix(".wav")
    sf.write(wav, mix, SR, subtype="PCM_16")
    listing = out.with_suffix(".txt")
    listing.write_text("".join(f"file '{(video_dir / f'{n}.mp4').resolve()}'\n" for n in PLAN))
    srt = out.with_suffix(".srt")
    srt.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{p}\n" for i, (a, b, p) in enumerate(subs, 1)))
    subprocess.run([
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", listing, "-i", wav, "-i", srt,
        "-map", "0:v", "-map", "1:a", "-map", "2:s",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
        "-movflags", "+faststart", out,
    ], check=True)
    wav.unlink()
    listing.unlink()
    print(f"{out}: {total / 60:.2f} min, {len(subs)} subtitles")


if __name__ == "__main__":
    main()
