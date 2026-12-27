# How a particle accelerator works, the extended version

The third and longest version (38 and a half minutes, 11 chapters). Compared with `../accelerator_video_long` it has
longer pauses, a British voice, proton swarms and magnets in 3D, more formulas from the CERN AXEL lectures, and fuller
chapters on optics, lattice calculations, resonances, transfer, longitudinal motion and instabilities.

| File | Role |
| --- | --- |
| `narration.py` | The script. `\|` marks a beat the animation syncs to, `\|\|` a longer pause |
| `kit3d.py` | 3D mobjects shared by the scenes |
| `cern_map.py`, `cern_map.json` | CERN's accelerator complex in 3D, and its shapes in metres |
| `lhc_dipole.py` | The LHC's main dipole in millimetres, after CERN's drawings |
| `ext_a.py` ... `ext_j.py` | The 32 scenes |
| `ext_voice.py` | Voiceover with Kokoro's `bm_george` |
| `ext_music.py`, `ext_mix.py` | Score, final mix, subtitles and chapters |
| `build.sh` | Runs all of the above |
| `preview.sh` | Plays one scene live in a window, without sound |
| `FACTCHECK.md` | Claims and their sources |

It reuses code from `../accelerator_video` and `../accelerator_video_long`, so keep all three folders.

## Rebuild

Install ffmpeg, LaTeX and dvisvgm, then in a Python 3.10 to 3.13 environment:

    pip install -r ../requirements.txt
    KOKORO_DIR=/path/to/kokoro JOBS=3 ./build.sh

`JOBS` sets how many scenes render at once (default 2). `./build.sh -l --fps 15` makes a quick draft.

## Simplifications

- Oscillations, orbit differences, bends, angles, kicks and growth rates are exaggerated, and bunches have a few
  thousand protons.
- The source is Linac4's, cut open and simplified: the caesium supply, the filter magnet and the pumps are left out, and
  the electrodes and the electron dump are drawn larger and further apart.
- Linac4's cavities are cut open and simplified. The drift tube tank has 9 tubes instead of about 36, and they grow much
  more from one to the next. The quadrupoles inside the tubes, the tuners and the couplers are left out.
- The LHC dipole has the true proportions of CERN's drawings, but the insulation, the smaller notches, the cooling pipes
  of the cryostat and its feet are left out, and the beams are drawn much thicker.
- The cyclotron is drawn flat and with few turns.
- Injection painting, bunch splitting, LHC filling and scrubbing run much faster than in the real machines.
- Robinson, coupled-bunch, head-tail and electron-cloud scenes use toy models.
- The accelerator complex has the layout of CERN's 2014 film, traced from its view from above, but with Linac4, placed
  after CERN's site plan, instead of the film's Linac2. Linac4's tanks are drawn four times too thick, the hydrogen
  bottle on the map is far too big, buildings are simplified, and the lines to other experiments are left out. The
  Booster has its real sequence of magnets, but without its building, cut open along the beams, and with its four
  rings drawn further apart than they are. Everything lies in one plane, although the LHC is 100 m underground.
- Island extraction is drawn as one push per lap, and the quenching coil and beam pipes are not to scale.

## Music

The score is original. Vincent Rubinetti's 3Blue1Brown music is not royalty-free and needs his permission:
https://vincerubinetti.github.io/using-the-music-of-3blue1brown/
With a licence, convert the track to a 48 kHz stereo wav and run `MUSIC=track.wav ./build.sh`.
