"""Pieces shared by the new scenes. Everything in the first video's common.py is re-exported."""
from common import *

DIM = GREY_B
RING_COLORS = (TEAL, PURPLE_B, BLUE, BLUE_B)


def arc_arrow(start, end, angle):
    return CurvedArrow(np.array(start, dtype=float), np.array(end, dtype=float), angle=angle)


class Complex:
    """CERN's proton chain with true relative sizes; 1 unit is 100 m of radius."""

    def __init__(self):
        self.linac = Line(1.2 * LEFT, ORIGIN).set_stroke(YELLOW, 5)
        c_b = 0.25 * UP
        c_ps = c_b + 1.25 * normalize(np.array([1, 0.5, 0]))
        c_sps = c_ps + 12.0 * normalize(np.array([0.4, 1, 0]))
        c_lhc = c_sps + 31.4 * normalize(np.array([-1, 0.55, 0]))
        self.rings = VGroup(*(
            Circle(radius=r).move_to(c).set_stroke(col, 5)
            for r, c, col in zip((0.25, 1.0, 11.0, 42.4), (c_b, c_ps, c_sps, c_lhc), RING_COLORS)
        ))

    def view(self, k, scale=1.45):
        """Camera centre and height that frame ring k (-1 is the linac)."""
        if k < 0:
            return 0.5 * LEFT + 0.1 * UP, 1.6
        ring = self.rings[k]
        return ring.get_center(), scale * ring.get_height()


class JourneyScene(NarratedScene):
    def zoom(self, start, end, run_time, *others):
        """Exponential zoom, so that rings of very different sizes pass by at an even pace."""
        (c0, h0), (c1, h1) = start, end

        def update(frame, a):
            h = math.exp(interpolate(math.log(h0), math.log(h1), a))
            w = (h - h0) / (h1 - h0)
            frame.set_height(h).move_to(interpolate(c0, c1, w))
        self.play(UpdateFromAlphaFunc(self.frame, update), *others, run_time=run_time)

    def map_stop(self, k, name, facts, run_time=3.2, shift=0.0):
        """Fly from the previous machine to ring k, with a beam running around it."""
        cx = Complex()
        frame = self.frame
        ring = cx.rings[k]
        for r in cx.rings[k + 1:]:
            r.set_stroke(opacity=0.0)
        for r in cx.rings[:k]:
            r.set_stroke(opacity=0.55)
        start = cx.view(k - 1)
        end = cx.view(k)
        end = (end[0] + shift * end[1] * RIGHT, end[1])
        frame.set_height(start[1]).move_to(start[0])
        ang = ValueTracker(-PI / 2)
        ang.add_updater(lambda m, dt: m.increment_value(2.2 * dt))
        radius = ring.get_width() / 2
        beam = GlowDot(color=WHITE)
        beam.add_updater(lambda m: m.set_radius(0.05 * frame.get_height()).move_to(
            ring.get_center() + radius * rotate_vector(RIGHT, ang.get_value())))
        title = label(name, 60, ring.get_color())
        info = VGroup(*(label(f, 38, GREY_A) for f in facts)).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        text = VGroup(title, info).arrange(DOWN, buff=0.3, aligned_edge=LEFT).to_corner(UL, buff=0.5)
        text.set_backstroke(BLACK, 8).fix_in_frame()
        self.add(cx.linac, cx.rings, ang)
        self.zoom(start, end, run_time, FadeIn(beam, time_span=(0, 0.6)),
                  FadeIn(text, time_span=(0.5 * run_time, 0.8 * run_time)))
        return Group(cx.linac, cx.rings, beam, text), ang

    def leave_map(self):
        self.clear_all()
        self.frame.to_default_state()


def disc(n, radius, seed=0, gaussian=False):
    """Random points in a disc, or a round Gaussian of that sigma."""
    rng = np.random.default_rng(seed)
    if gaussian:
        return rng.normal(0, radius, (n, 2))
    r = radius * np.sqrt(rng.uniform(0, 1, n))
    a = rng.uniform(0, TAU, n)
    return np.stack([r * np.cos(a), r * np.sin(a)], 1)


def on_plane(points, center=ORIGIN, scale=1.0):
    pts = np.zeros((len(points), 3))
    pts[:, :2] = np.asarray(points) * scale
    return pts + center


def rot(points, angle):
    """Clockwise rotation, the way particles turn in phase space. angle may be an array."""
    x, p = points[:, 0], points[:, 1]
    c, s = np.cos(angle), np.sin(angle)
    return np.stack([c * x + s * p, -s * x + c * p], 1)


def phase_axes(center, size=2.6, x_text="how far off", y_text="heading", font_size=32):
    """Position against angle. The axis label sits outside the area the beam uses."""
    axes = VGroup(Line(size * LEFT, size * RIGHT), Line(size * DOWN, size * UP)).set_stroke(DIM, 2).move_to(center)
    labs = VGroup(label(x_text, font_size, GREY_A).next_to(axes[0].pfp(0.885), DR, buff=0.12),
                  label(y_text, font_size, GREY_A).next_to(axes[1].get_top(), RIGHT, buff=0.15))
    labs[0].shift(min(0, 6.85 - labs[0].get_right()[0]) * RIGHT)
    return VGroup(axes, labs)


def pole_magnet(n_poles, radius=0.75):
    """Icon of a magnet with n alternating poles around the beam."""
    out = VGroup()
    for i in range(n_poles):
        width = TAU / n_poles
        mid = PI / 2 + i * width if n_poles == 2 else width / 2 + i * width
        sec = AnnularSector(inner_radius=0.5 * radius, outer_radius=radius,
                            start_angle=mid - 0.36 * width, angle=0.72 * width)
        out.add(sec.set_fill(RED_E if i % 2 else BLUE_E, 0.9).set_stroke(WHITE, 1))
    out.add(Dot(radius=0.05).set_fill(RED, 1))
    return out


def polyline(points, color=WHITE, width=3):
    return VMobject().set_points_as_corners(np.asarray(points, dtype=float)).set_stroke(color, width)


def resonance_lines(max_order=4):
    """Pairs (m, n): the tunes resonate where m Qx + n Qy is an integer."""
    return [(m, n) for m in range(max_order + 1) for n in range(-max_order, max_order + 1)
            if 0 < m + abs(n) <= max_order and (m > 0 or n > 0) and math.gcd(m, abs(n)) == 1 or
            (m, n) in ((2, 0), (0, 2), (3, 0), (0, 3), (4, 0), (0, 4), (2, 2), (2, -2)) and m + abs(n) <= max_order]


class TuneMap(VGroup):
    """Fractional tunes from lo to hi on both axes, with every resonance line up to 4th order."""

    def __init__(self, center=ORIGIN, size=6.0, lo=0.0, hi=0.5):
        super().__init__()
        self.lo, self.hi, self.size, self.mid = lo, hi, size, np.array(center, dtype=float)
        self.box = Square(size).move_to(center).set_stroke(GREY_A, 2)
        self.lines = VGroup()
        for m, n in sorted(resonance_lines(), key=lambda t: t[0] + abs(t[1])):
            order = m + abs(n)
            for p in range(-4, 5):
                pts = self.clip_line(m, n, p)
                if pts:
                    col = (RED, ORANGE, YELLOW, GREY_B)[order - 1]
                    self.lines.add(Line(*pts).set_stroke(col, 5 - order, 0.9))
        self.add(self.lines, self.box)

    def to_point(self, qx, qy):
        s = self.size / (self.hi - self.lo)
        return self.mid + np.array([(qx - self.lo) * s, (qy - self.lo) * s, 0]) - self.size / 2 * (UP + RIGHT)

    def clip_line(self, m, n, p):
        lo, hi = self.lo, self.hi
        found = []
        for q in (lo, hi):
            if n:
                y = (p - m * q) / n
                if lo - 1e-9 <= y <= hi + 1e-9:
                    found.append((q, y))
            if m:
                x = (p - n * q) / m
                if lo - 1e-9 <= x <= hi + 1e-9:
                    found.append((x, q))
        found = sorted({(round(a, 6), round(b, 6)) for a, b in found})
        if len(found) < 2 or found[0] == found[-1]:
            return None
        return self.to_point(*found[0]), self.to_point(*found[-1])

    def quiet_spot(self):
        """Tunes in the window that are furthest from every line."""
        g = np.linspace(self.lo + 0.03, self.hi - 0.03, 250)
        x, y = np.meshgrid(g, g)
        d = np.full(x.shape, 9.0)
        for m, n in resonance_lines():
            v = m * x + n * y
            d = np.minimum(d, abs(v - np.round(v)) / math.hypot(m, n))
        d[(x < 0.2) | (y < 0.2)] = 0
        i = np.argmax(d)
        return x.ravel()[i], y.ravel()[i]
