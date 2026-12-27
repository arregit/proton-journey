"""Shared pieces: narration-synced scene base class and a few recurring mobjects."""
import json
import os
from functools import lru_cache
from pathlib import Path

from manimlib import *
from manimlib.mobject import numbers as _numbers

# Set counters and axis numbers in Computer Modern, like the rest of the text
_numbers.char_to_cahced_mob = lru_cache(lambda char, **kw: Tex(char, **kw))

VOICE_DIR = Path(os.environ["ACC_VOICE_DIR"])
CUE_DIR = Path(os.environ["ACC_CUE_DIR"])
DURATIONS = json.loads((VOICE_DIR / "durations.json").read_text())

E_COLOR = YELLOW
B_COLOR = BLUE
P_COLOR = GREEN
V_COLOR = TEAL_B
PROTON_COLOR = RED


class NarratedScene(Scene):
    """A scene whose animations are timed against pre-rendered voiceover lines.

    say(key) starts a line; upto(k) waits for its k-th beat; done() waits for its end.
    The start time of each line is written out so mix.py can place the audio.
    """

    lead_in = 0.4

    def setup(self):
        super().setup()
        self.cues = []
        self.line_start = 0.0
        self.line = None
        self.wait(self.lead_in)

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        # Fading in something that an updater is moving leaves a stale bounding box,
        # which would offset every later move_to
        for mob in self.mobjects:
            mob.refresh_bounding_box(recurse_down=True)

    def say(self, key: str):
        self.line = DURATIONS[key]
        self.line_start = self.time
        self.line_key = key
        self.cues.append((float(self.time), key))

    def left(self, k: int | None = None) -> float:
        """Seconds until beat k starts, or until the line ends."""
        target = self.line["duration"] if k is None else self.line["starts"][k]
        return self.line_start + target - self.time

    def upto(self, k: int | None = None, pad: float = 0.0):
        remaining = self.left(k) + pad
        if remaining < -0.35:
            print(f"OVERRUN {self} {self.line_key} beat {k}: {-remaining:.2f}s late")
        if remaining > 1 / 30:
            self.wait(remaining)

    def done(self, pad: float = 0.3):
        self.upto(None, pad)

    def clear_all(self, run_time=0.5):
        mobs = [m for m in self.mobjects if m is not self.frame]
        for m in mobs:
            m.clear_updaters()
        self.play(*(FadeOut(m) for m in mobs), run_time=run_time)

    def tear_down(self):
        super().tear_down()
        CUE_DIR.mkdir(parents=True, exist_ok=True)
        data = {"duration": float(self.time), "cues": self.cues}
        (CUE_DIR / f"{type(self).__name__}.json").write_text(json.dumps(data))


def get_proton(radius=0.16, color=PROTON_COLOR):
    glow = GlowDot(color=color, radius=3.5 * radius)
    body = Dot(radius=radius).set_fill(color, 1).set_stroke(WHITE, 1)
    plus = VGroup(Line(LEFT, RIGHT), Line(DOWN, UP)).set_stroke(WHITE, 2.5)
    plus.set_width(1.1 * radius)
    return Group(glow, body, plus)


def get_crosses(width=13, height=7.5, spacing=0.75, size=0.13, opacity=0.6):
    """Field pointing into the page."""
    cross = VGroup(Line(UL, DR), Line(UR, DL)).set_width(size)
    result = VGroup()
    for x in np.arange(-width / 2, width / 2 + 0.01, spacing):
        for y in np.arange(-height / 2, height / 2 + 0.01, spacing):
            result.add(cross.copy().move_to([x, y, 0]))
    return result.set_stroke(B_COLOR, 2, opacity)


def label(text, font_size=36, color=WHITE):
    return TexText(text, font_size=font_size).set_color(color)


def on_baseline(*mobs_and_letters):
    """Line up text by the bottom of a chosen descender-free letter of each piece."""
    (first, i), *rest = mobs_and_letters
    y = first[i].get_bottom()[1]
    for mob, j in rest:
        mob.shift((y - mob[j].get_bottom()[1]) * UP)


def get_lens(height=2.0, converging=True, width=0.45):
    """Thin-lens icon: blue convex for focusing, red concave for defocusing."""
    h = height / 2
    if converging:
        right = ArcBetweenPoints(h * DOWN, h * UP, angle=1.0)
        left = ArcBetweenPoints(h * UP, h * DOWN, angle=1.0)
        path = VMobject().set_points(right.get_points())
        path.add_subpath(left.get_points())
        color = BLUE
    else:
        w = width / 2
        right = ArcBetweenPoints(h * DOWN + w * RIGHT, h * UP + w * RIGHT, angle=-0.35)
        left = ArcBetweenPoints(h * UP + w * LEFT, h * DOWN + w * LEFT, angle=-0.35)
        path = VMobject().start_new_path(h * DOWN + w * LEFT)
        path.add_line_to(h * DOWN + w * RIGHT)
        path.append_points(right.get_points()[1:])
        path.add_line_to(h * UP + w * LEFT)
        path.append_points(left.get_points()[1:])
        color = RED
    path.set_stroke(color, 2).set_fill(color, 0.3)
    path.set_width(width, stretch=True)
    return path


def synchrotron_step(phi, delta, dt, phi_s, k=1.0):
    """One leapfrog step of longitudinal motion above transition.

    phi: arrival phase at the cavity (larger is later). delta: excess energy.
    """
    delta = delta + 0.5 * dt * (np.sin(phi) - np.sin(phi_s))
    phi = phi + dt * k * delta
    delta = delta + 0.5 * dt * (np.sin(phi) - np.sin(phi_s))
    return phi, delta


def separatrix(phi_s, k=1.0, n=400):
    """Closed bucket boundary for phi_s in (90, 180) degrees."""
    phi_u = PI - phi_s

    def pot(phi):
        return np.cos(phi) + phi * np.sin(phi_s)

    top = pot(phi_u)
    phis = np.linspace(phi_u, phi_u + TAU, 20000)
    inside = pot(phis) <= top + 1e-12
    inside[0] = True
    end = np.argmin(inside) if not inside.all() else len(phis)
    phis = np.linspace(phi_u, phis[end - 1], n)
    delta = np.sqrt(np.clip(2 * (top - pot(phis)) / k, 0, None))
    return phis, delta
