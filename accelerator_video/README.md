# How a particle accelerator works

A 3Blue1Brown-style explainer animated with ManimGL. The first and shortest version, 9 minutes.

| File | Role |
| --- | --- |
| `narration.py` | The script. `\|` marks beats the animation syncs to |
| `make_voice.py` | Voiceover, using the Kokoro TTS model locally |
| `common.py`, `scenes_a.py`, `scenes_b.py`, `scenes_c.py` | The nine scenes |
| `make_music.py` | Original score, synthesised to fit the scene lengths |
| `mix.py` | Joins scenes, places voice, ducks music, writes subtitles |
| `build.sh` | Runs all of the above |

## Rebuild

Install ffmpeg, LaTeX and dvisvgm, then in a Python 3.10 to 3.13 environment:

    pip install -r ../requirements.txt
    KOKORO_DIR=/path/to/kokoro ./build.sh

`KOKORO_DIR` holds `kokoro-v1.0.onnx` and `voices-v1.0.bin` from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0

## Music

Vincent Rubinetti's 3Blue1Brown music is not royalty-free. It needs his permission, requested at
https://vincerubinetti.github.io/using-the-music-of-3blue1brown/ and may carry a fee.
Once granted, convert the track to a 48 kHz wav and run `MUSIC=track.wav ./build.sh`.
He asks for a credit in the video description.
