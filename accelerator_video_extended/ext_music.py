"""Score of the extended version: the long version's composer, with this version's chapters.

usage: ext_music.py CUE_DIR OUT.wav
"""

import long_music

# Chapter title, transposition in semitones, and per scene (progression, intensity from 0 to 3)
CHAPTERS = [
    ("One equation", 0, {"E01_Hook": ("home", 2), "E02_Source": ("home", 1)}),
    ("Pushing", -2, {"E03_Push": ("home", 1), "E04_Linac": ("rise", 2), "E05_Stability": ("turn", 1)}),
    ("Bending and focusing", 3, {"E06_Bend": ("home", 1), "E07_Foil": ("turn", 1), "E08_Focus": ("rise", 2)}),
    ("Optics and the lattice", -4, {"E09_Tune": ("turn", 0), "E10_Lattice": ("home", 1)}),
    ("Resonances", -1, {"E11_Resonance": ("turn", 1), "E12_Triangle": ("rise", 2), "E13_TuneMap": ("turn", 1)}),
    ("Transfer, injection and ejection", 1, {"E14_Transfer": ("home", 2)}),
    ("Transition", -3, {"E15_Speed": ("turn", 0), "E16_Transition": ("rise", 1), "E17_AboveTransition": ("turn", 1)}),
    ("Longitudinal motion", 0, {"E18_Bucket": ("turn", 2), "E19_Harmonic": ("home", 1), "E20_Split": ("rise", 1)}),
    (
        "Instabilities",
        -5,
        {
            "E21_Wakes": ("turn", 0),
            "E22_Robinson": ("turn", 2),
            "E23_CoupledBunches": ("turn", 1),
            "E24_HeadTail": ("rise", 1),
            "E25_Chromaticity": ("home", 1),
            "E26_Cures": ("home", 2),
        },
    ),
    ("The Large Hadron Collider", 2, {"E27_LHC": ("home", 2), "E28_Ramp": ("rise", 2), "E29_Protect": ("turn", 1)}),
    ("Collisions", 0, {"E30_Collide": ("turn", 1), "E31_Higgs": ("home", 3), "E32_Outro": ("home", 1)}),
]
PLAN = {name: plan for _, _, scenes in CHAPTERS for name, plan in scenes.items()}

if __name__ == "__main__":
    long_music.CHAPTERS, long_music.PLAN = CHAPTERS, PLAN
    long_music.main()
