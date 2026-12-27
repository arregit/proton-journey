"""Join the rendered scenes, lay the voiceover on its cues, duck the music, add subtitles and chapters.

usage: long_mix.py VIDEO_DIR CUE_DIR VOICE_DIR MUSIC.wav OUT.mp4 [FFMPEG]
Works scene by scene, because half an hour of audio does not fit comfortably in memory.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from long_music import CHAPTERS, PLAN
from mix import MUSIC_OPEN_DB, MUSIC_UNDER_DB, SR, VOICE_RMS_DB, db, stamp, wrap
from narration import beats
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly

KNEE = 0.6
CEILING = 0.8  # leaves headroom for AAC overshoot
ENV_RATE = 100  # samples per second of the ducking envelope


def subtitles(key: str, start: float, info: dict) -> list[tuple[float, float, str]]:
    subs = []
    ends = info["starts"][1:] + [info["duration"]]
    for text, a, b in zip(beats(key), info["starts"], ends):
        pieces = wrap(text)
        sizes = np.cumsum([0] + [len(p) for p in pieces]) / sum(map(len, pieces))
        for p, u, v in zip(pieces, sizes[:-1], sizes[1:]):
            subs.append((start + a + u * (b - a), start + a + v * (b - a), p))
    return subs


def main() -> None:
    video_dir, cue_dir, voice_dir = map(Path, sys.argv[1:4])
    music_file, out = Path(sys.argv[4]), Path(sys.argv[5])
    ffmpeg = sys.argv[6] if len(sys.argv) > 6 else "ffmpeg"
    infos = json.loads((voice_dir / "durations.json").read_text())
    cues = {name: json.loads((cue_dir / f"{name}.json").read_text()) for name in PLAN}
    offsets = dict(zip(cues, np.cumsum([0] + [c["duration"] for c in cues.values()])))
    total = sum(c["duration"] for c in cues.values())

    # First pass: subtitles, voice level, and where someone is talking
    subs, power, count, last_end = [], 0.0, 0, -1.0
    talking = np.zeros(int(total * ENV_RATE) + 2, np.float32)
    for name, cue in cues.items():
        for t, key in cue["cues"]:
            start = offsets[name] + t
            assert start >= last_end - 0.01, f"{key} starts before the previous line ends"
            last_end = start + infos[key]["duration"]
            assert t + infos[key]["duration"] <= cue["duration"], f"{key} runs past the end of {name}"
            subs += subtitles(key, start, infos[key])
            x, sr = sf.read(voice_dir / f"{key}.wav", dtype="float32")
            loud = np.abs(x) > 0.01
            power += float(np.sum(x[loud] ** 2))
            count += int(loud.sum())
            at = ((start + np.flatnonzero(loud) / sr) * ENV_RATE).astype(int)
            talking[at] = 1
    voice_gain = db(VOICE_RMS_DB) / np.sqrt(power / count)
    talking = uniform_filter1d(maximum_filter1d(talking, int(0.7 * ENV_RATE)), int(0.6 * ENV_RATE))

    with sf.SoundFile(music_file) as f:
        assert (f.samplerate, f.channels) == (SR, 2), f"music must be stereo at {SR} Hz"
        blocks = [(float(np.sum(b**2)), b.size) for b in f.blocks(SR * 10, dtype="float32")]
    music_rms = np.sqrt(sum(p for p, _ in blocks) / sum(n for _, n in blocks))

    # Second pass: mix
    wav = out.with_suffix(".wav")
    with sf.SoundFile(music_file) as music, sf.SoundFile(wav, "w", SR, 2, subtype="PCM_16") as f:
        for name, cue in cues.items():
            i0, i1 = (round(t * SR) for t in (offsets[name], offsets[name] + cue["duration"]))
            voice = np.zeros(i1 - i0, np.float32)
            for t, key in cue["cues"]:
                x, sr = sf.read(voice_dir / f"{key}.wav", dtype="float32")
                x = resample_poly(x, SR // sr, 1)
                i = int(t * SR)
                x = x[:len(voice) - i]
                voice[i:i + len(x)] += voice_gain * x
            under = np.interp(np.arange(i0, i1) / SR, np.arange(len(talking)) / ENV_RATE, talking)
            gain = db(MUSIC_OPEN_DB + under * (MUSIC_UNDER_DB - MUSIC_OPEN_DB)) / music_rms
            mix = music.read(i1 - i0, dtype="float32", fill_value=0) * gain[:, None] + voice[:, None]
            # Gentle limiter on voice peaks
            over = np.abs(mix) > KNEE
            mix[over] = np.sign(mix[over]) * (KNEE + (CEILING - KNEE) * np.tanh((np.abs(mix[over]) - KNEE) / (CEILING - KNEE)))
            f.write(mix)

    listing, srt, meta = (out.with_suffix(s) for s in (".txt", ".srt", ".meta"))
    listing.write_text("".join(f"file '{(video_dir / f'{n}.mp4').resolve()}'\n" for n in PLAN))
    srt.write_text("\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{p}\n" for i, (a, b, p) in enumerate(subs, 1)))
    starts = [offsets[next(iter(scenes))] for _, _, scenes in CHAPTERS] + [total]
    meta.write_text(";FFMETADATA1\n" + "".join(
        f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a * 1000)}\nEND={round(b * 1000)}\ntitle={title}\n"
        for (title, _, _), a, b in zip(CHAPTERS, starts, starts[1:])))
    subprocess.run([
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", listing, "-i", wav, "-i", srt, "-i", meta,
        "-map", "0:v", "-map", "1:a", "-map", "2:s", "-map_metadata", "3", "-map_chapters", "3",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
        # The default timescale is so fine that chapter lengths overflow
        "-movie_timescale", "1000", "-movflags", "+faststart", out,
    ], check=True)
    for f in (wav, listing, meta):
        f.unlink()
    print(f"{out}: {total / 60:.2f} min, {len(subs)} subtitles, {len(CHAPTERS)} chapters")


if __name__ == "__main__":
    main()
