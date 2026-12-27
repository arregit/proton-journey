"""Final mix of the extended version: the long version's mixer, with this version's chapters and pauses.

usage: ext_mix.py VIDEO_DIR CUE_DIR VOICE_DIR MUSIC.wav OUT.mp4 [FFMPEG]
"""

from textwrap import wrap

import long_mix
import numpy as np
from ext_music import CHAPTERS, PLAN
from ext_voice import BEAT_GAP, LONG_GAP
from narration import beats


def pieces_of(text: str, longest: int = 84) -> list[str]:
    """Cut a beat into as few subtitles as possible, all about as long, so that no single word is left over."""
    fits = [wrap(text, w, break_on_hyphens=False) for w in range(longest, 0, -1)]
    return [p for p in fits if len(p) == len(fits[0])][-1]


def subtitles(key: str, start: float, info: dict) -> list[tuple[float, float, str]]:
    """Subtitles that leave the screen when the words end, and not when the next beat starts."""
    parts = beats(key)
    ends = [s - (LONG_GAP if long else BEAT_GAP) for s, (_, long) in zip(info["starts"][1:], parts)] + [info["duration"]]
    subs = []
    for (text, _), a, b in zip(parts, info["starts"], ends):
        pieces = pieces_of(text)
        sizes = np.cumsum([0] + [len(p) for p in pieces]) / sum(map(len, pieces))
        subs += [(start + a + u * (b - a), start + a + v * (b - a), p) for p, u, v in zip(pieces, sizes, sizes[1:])]
    return subs


if __name__ == "__main__":
    long_mix.CHAPTERS, long_mix.PLAN, long_mix.subtitles = CHAPTERS, PLAN, subtitles
    long_mix.main()
