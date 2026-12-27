"""CERN's accelerator complex as in the film "From Linac to the LHC" (2014), but with Linac4 in the place of Linac2.

cern_map.json holds shapes traced from the film's view from above, in metres, with the centre of the PS at the origin.
Linac4 and its line come from CERN's site plan. Here 1 unit is 100 m.
"""

import json
from pathlib import Path

from kit import *
from scipy.interpolate import CubicSpline

SITE = json.loads(Path(__file__).with_name("cern_map.json").read_text())
BOOSTER, PS, SPS, LHC = range(4)
SENSE = (1, -1, -1, -1)  # which way the protons go around, seen from above
SOFT = (0.08, 0.05, 0.45)  # reflectiveness, gloss and shadow of solid parts
ROOF = 0.08  # height of the PS and the transfer tunnels
# Linac4's structures: first and last metre, number of tanks, colour
LINAC4 = ((0, 1.5, 1, RED_D), (3.5, 6.5, 1, ORANGE), (10.5, 29.5, 3, "#c9854a"), (31, 56, 7, GREY_A), (58, 81, 12, "#d9a066"))

# One of the Booster's 16 periods of 9.82 m: a dipole, three quadrupoles, a dipole and a straight section
BOOSTER_PERIOD = (
    *((s, s + 1.62, 0.026, "#4f7a5c") for s in (1.4, 6.8)),
    *((s, s + w, 0.02, "#d08a3c") for s, w in ((3.6, 0.5), (4.5, 0.9), (5.8, 0.5))),
)


def units(points, z=0.0):
    p = np.array(points, dtype=float) / 100
    return np.concatenate([p, np.full((len(p), 1), z)], 1)


class Track:
    """A path that can be asked for the point at any distance along it. Closed ones go round and round."""

    def __init__(self, points, closed=False):
        self.points = np.concatenate([points, points[:1]]) if closed else np.asarray(points)
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.points, axis=0), axis=1))])
        self.length, self.closed = self.s[-1], closed

    def at(self, s):
        s = np.asarray(s, dtype=float)
        s = s % self.length if self.closed else np.clip(s, 0, self.length)
        return np.stack([np.interp(s, self.s, self.points[:, i]) for i in range(3)], -1)

    def from_near(self, point, sense):
        """The same ring, but starting next to a point, and in the given sense."""
        p = self.points[:-1]
        x, y = p[:, 0], p[:, 1]
        if sense * np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) < 0:
            p = p[::-1]
        return Track(np.roll(p, -np.linalg.norm((p - point)[:, :2], axis=1).argmin(), axis=0), closed=True)

    def line(self, color, width=4):
        return polyline(self.points, color, width).apply_depth_test()


def smooth(points, n=200, closed=False):
    points = np.concatenate([points, points[:1]]) if closed else points
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])
    curve = CubicSpline(s, points, bc_type="periodic" if closed else "not-a-knot")
    return curve(np.linspace(0, s[-1], n, endpoint=not closed))


def ring_track(k, level=0):
    """The beam's path around a ring. In the Booster, level picks one of the four."""
    if k in (SPS, LHC):
        return Track(smooth(units(SITE["sps" if k == SPS else "lhc"]), 720, closed=True), closed=True)
    x, y, r = np.array(SITE["ps" if k == PS else "booster"]) / 100
    a = np.linspace(0, TAU, 360, endpoint=False)
    z = ROOF + 0.006 if k == PS else 0.025 + 0.032 * level
    return Track(np.stack([x + r * np.cos(a), y + r * np.sin(a), 0 * a + z], 1), closed=True)


class Route:
    """The way into a ring, and then around it. s is 0 where the beam enters the ring, and negative on the way there."""

    def __init__(self, k, line=None, level=3):
        ring = ring_track(k, level)
        lead = {
            None: lambda: units(SITE[("linac_beam", "booster_to_ps", "tt10", "ti2")[k]], ROOF if k < SPS else 0),
            "ti8": lambda: units(SITE["ti8"]),
        }[line]()
        if k == SPS:  # leaves the PS along its tangent
            dx, dy, _ = normalize(lead[1] - lead[0])
            lead = np.concatenate([[[-dy, dx, ROOF + 0.006]], lead])
        self.ring = ring.from_near(lead[-1], -SENSE[k] if line else SENSE[k])
        lead = smooth(lead) if k == LHC else Track(lead).at(np.linspace(0, Track(lead).length, 200)) if k == SPS else lead
        if k == SPS:
            lead[:, 2] = np.linspace(lead[0, 2], 0, len(lead))
        self.lead = Track(np.concatenate([lead, self.ring.points[:1]]))

    def at(self, s):
        s = np.asarray(s, dtype=float)
        return np.where(s[..., None] < 0, self.lead.at(s + self.lead.length), self.ring.at(np.maximum(s, 0)))


def slab(outline, z0, z1, color):
    """A building: a flat outline raised from z0 to z1."""
    x, y = outline[:, 0], outline[:, 1]
    if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) < 0:  # one sense for all, so that every roof faces up
        outline = outline[::-1]
    ring = np.concatenate([outline, outline[:1]]) * [1, 1, 0]
    face = VMobject().set_points_as_corners(ring + z0 * OUT).set_fill(color, 1).set_stroke(width=0)
    solid = Prismify(face, z1 - z0, OUT, shading=SOFT)
    solid[1:-1].set_fill(interpolate_color(color, BLACK, 0.4))
    solid[-1].reverse_points()
    return Group(solid, polyline(ring + (z1 + 0.003) * OUT, WHITE, 1).set_stroke(opacity=0.45).apply_depth_test())


def round_wall(r, z0, z1, color, center=ORIGIN):
    a, z = np.linspace(0, TAU, 121), np.linspace(z0, z1, 3)
    grid = np.stack([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + h], 1) for h in z], 1) + center
    wall = Surface(color=interpolate_color(color, BLACK, 0.3), resolution=grid.shape[:2], shading=SOFT)
    return wall.set_points(grid.reshape(-1, 3))


def rim(r0, r1, z0, z1, color, center=ORIGIN):
    """A ring-shaped building with a rectangular cross-section."""
    top = Annulus(r0, r1, fill_color=color, fill_opacity=1).set_stroke(width=0)
    top.apply_depth_test().set_shading(*SOFT).move_to(center + z1 * OUT)
    return Group(round_wall(r0, z0, z1, color, center), round_wall(r1, z0, z1, color, center), top)


def annulus_disc(r, center, axis, color):
    """The flat end of a cylinder."""
    side = normalize(np.cross(axis, OUT))
    a = np.linspace(0, TAU, 25)
    edge = np.outer(np.cos(a), side) + np.outer(np.sin(a), np.cross(side, axis))
    grid = np.stack([center + h * edge for h in (1e-4, r)])
    return Surface(color=color, resolution=grid.shape[:2], shading=SOFT).set_points(grid.reshape(-1, 3))


def spoke(angle, r0, r1, half, z0, z1, color, center=ORIGIN):
    """A straight bar that points away from the center."""
    u, v = rotate_vector(RIGHT, angle), rotate_vector(UP, angle)
    return slab(np.array([center + r * u + h * v for r, h in ((r0, -half), (r1, -half), (r1, half), (r0, half))]), z0, z1, color)


def strip(points, half):
    """Outline of a tunnel of constant width along a path."""
    d = np.gradient(points, axis=0)
    side = half * np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    return np.concatenate([points + side, (points - side)[::-1]])


class CernComplex:
    """The chain of machines, each as body, beam line and the transfer line that feeds it."""

    def __init__(self):
        tint = [interpolate_color(GREY_C, c, 0.35) for c in RING_COLORS]
        out = {k: units(v) for k, v in SITE["outlines"].items()}
        self.source = units(SITE["linac_beam"][:1], ROOF)[0]
        self.routes = [Route(k) for k in range(4)]
        self.ti8 = Route(LHC, "ti8")

        self.linac = Group(
            self.linac4(interpolate_color(GREY_C, YELLOW, 0.2)),
            self.routes[BOOSTER].lead.line(YELLOW, 4).shift(0.006 * OUT),
        )
        self.bodies = [self.booster(tint[BOOSTER]), self.wheel(tint[PS], out), Group(), Group()]
        self.rings = [
            VGroup(*(ring_track(BOOSTER, i).line(TEAL, 4) for i in range(4))),
            *(ring_track(k).line(RING_COLORS[k], 4) for k in (PS, SPS, LHC)),
        ]
        self.lines = [
            VGroup(),
            self.routes[PS].lead.line(RING_COLORS[PS], 3).shift(0.006 * OUT),
            self.routes[SPS].lead.line(RING_COLORS[SPS], 3),
            VGroup(self.routes[LHC].lead.line(RING_COLORS[LHC], 3), self.ti8.lead.line(RING_COLORS[LHC], 3)),
        ]
        self.machines = [Group(*parts) for parts in zip(self.bodies, self.lines, self.rings)]
        self.spots = {k: units([v])[0] for k, v in SITE["experiments"].items()}

    def linac4(self, color):
        """The open tunnel with its tanks, drawn four times too thick, and the closed one towards the Booster."""
        path = units(SITE["linac_beam"])
        start = path[0]
        u = normalize(path[1] - start)
        side = np.array([-u[1], u[0], 0])
        corner = lambda s, h: start + s / 100 * u + h / 100 * side
        box = lambda a, b, c, d: np.array([corner(a, c), corner(b, c), corner(b, d), corner(a, d)])
        s0, s1, w = -8, 93, 5
        walls = (box(s0, s1, w, w + 1), box(s0, s1, -w - 1, -w), box(s0 - 1, s0, -w - 1, w + 1), box(s1, s1 + 1, -w - 1, w + 1))
        tanks = Group()
        for a, b, n, tint in LINAC4:
            for k in range(n):
                p, q = (start + (a + (b - a) * (k + e) / n) / 100 * u + ROOF * OUT for e in (0.04, 0.96))
                tanks.add(Cylinder(radius=0.02, height=get_norm(q - p), axis=u, color=tint, shading=SOFT).move_to((p + q) / 2))
                tanks.add(*(annulus_disc(0.02, e, u, tint) for e in (p, q)))
        tunnel = path[(path @ u > corner(s1 - 8, 0) @ u) & (path[:, 1] < 0.03)]
        return Group(
            slab(box(s0, s1, -w, w), 0, 0.045, color),
            *(slab(b, 0, 0.075, color) for b in walls),
            slab(strip(tunnel, 0.03), 0, ROOF - 0.002, color),
            tanks,
        )

    def booster(self, color):
        """Four rings, one above the other, and the magnets of 16 equal periods, cut open along the beams."""
        x, y, r = np.array(SITE["booster"]) / 100
        c = np.array([x, y, 0])
        parts = [rim(r - 0.05, r + 0.04, -0.012, 0.0, interpolate_color(color, GREY_D, 0.6), c)]
        for k in range(16):
            for first, last, depth, tint in BOOSTER_PERIOD:
                a = np.linspace(first, last, 3) / 9.82 * TAU / 16 + k * TAU / 16
                sides = ((r - depth, a), (r - 0.002, a[::-1]))
                outline = np.concatenate([np.stack([q * np.cos(b), q * np.sin(b), 0 * b], 1) for q, b in sides])
                parts.append(slab(outline + c, 0, 0.145, tint))
        return Group(*parts)

    def wheel(self, color, out):
        """The PS, with its spokes and the small halls where they meet the ring."""
        a0 = SITE["spoke_angle"] * DEG
        r0, r1 = 0.965, 1.035
        parts = [rim(r0, r1, 0, ROOF, color)]
        for k in range(8):
            a = a0 + k * TAU / 8
            parts.append(spoke(a, 0, r0, 0.012, 0.02, 0.055, color))
            b = np.linspace(0, (12 if k % 2 else -12) * DEG, 5) + a
            arc = [np.stack([r * np.cos(t), r * np.sin(t), 0 * t], 1) for r, t in ((0.9, b), (r0, b[::-1]))]
            parts.append(slab(np.concatenate(arc), 0, ROOF - 0.01, color))
        parts += [slab(out[k], 0, ROOF - 0.004, color) for k in ("arms", "flank")]
        return Group(*parts, slab(out["box"], 0, ROOF, GREY_B))

    def view(self, k, scale=1.0):
        """Camera centre and height that frame ring k (-1 is the linac), for a camera that looks at it from an angle."""
        if k < 0:
            p = self.routes[BOOSTER].lead.points
            return (p.min(0) + p.max(0)) / 2 * [1, 1, 0] + 0.1 * RIGHT, 2.3 * scale
        zoom, x, y = ((2.2, 0, 0), (1.35, -0.08, 0.02), (1.05, -0.07, -0.07), (1.05, -0.07, -0.1))[k]  # room for the text
        h = zoom * scale * self.rings[k].get_height()
        return self.rings[k].get_center() * [1, 1, 0] + h * np.array([x, y, 0]), h

    def grand_tour(self, turns=(2, 1, 1, 40)):
        """One path through the whole chain, and the distance along it at which each machine begins."""
        parts, begins, total = [], [], 0
        for k, route in enumerate(self.routes):
            begins.append(total)
            s = np.arange(0, turns[k] * route.ring.length, route.ring.length / 720)
            if k < LHC:  # carry on to where the next line leaves
                gate = self.routes[k + 1].lead.points[0]
                lap = np.linspace(0, route.ring.length, 720)
                exit_at = lap[np.linalg.norm((route.at(lap) - gate)[:, :2], axis=1).argmin()]
                s = np.append(s, np.arange(s[-1], turns[k] * route.ring.length + exit_at, route.ring.length / 720))
            parts.append(np.concatenate([route.lead.points, route.at(s)]))
            total += Track(parts[-1]).length
        return Track(np.concatenate(parts)), begins
