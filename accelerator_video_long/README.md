# How a particle accelerator works, the long version

A second, longer explainer that follows one proton through CERN's chain, from the hydrogen bottle to a
collision in the LHC. It adds what the first video (`../accelerator_video`) left out: the switch of the stable
side of the wave at transition, phase space and emittance, tune and resonances, space charge, transfers,
bunch splitting, wakefields and instabilities, chromaticity, electron clouds, machine protection and luminosity.

The storyline is inspired by CERN's 2014 film "From Linac to the LHC". No footage from it is used.

| File | Role |
| --- | --- |
| `narration.py` | The script. `\|` marks beats the animation syncs to |
| `kit.py` | Mobjects shared by the new scenes |
| `long_a.py` ... `long_d.py` | The 29 scenes |
| `long_music.py` | Original score, one movement per chapter |
| `long_mix.py` | Joins scenes, places voice, ducks music, writes subtitles and chapters |
| `build.sh` | Runs all of the above |

It reuses scenes, voice, instruments and mixing helpers from `../accelerator_video`, so keep both folders.

## Rebuild

Install ffmpeg, LaTeX and dvisvgm, then in a Python 3.10 to 3.13 environment:

    pip install -r ../requirements.txt
    KOKORO_DIR=/path/to/kokoro ./build.sh

`JOBS` sets how many scenes render at once (default 2). `./build.sh -l --fps 15` makes a quick draft.

## Simplifications

- Oscillations, bends, angles and kicks are exaggerated, and bunches are drawn with a few thousand protons.
- Wakefields are shown as a single ringing field, and the coupled-bunch and head-tail scenes use toy models.
- The six-pole portraits are the exact one-turn map of one thin six-pole magnet in an otherwise linear ring.
- Injection foil, bunch splitting and scrubbing are run much faster than in the real machines.

## Music

The score is original. Vincent Rubinetti's 3Blue1Brown music is not royalty-free and needs his permission:
https://vincerubinetti.github.io/using-the-music-of-3blue1brown/
With a licence, convert the track to a 48 kHz stereo wav and run `MUSIC=track.wav ./build.sh`.
