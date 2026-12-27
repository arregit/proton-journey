"""The LHC's main dipole, in millimetres, after CERN's own drawings.

Coil: figure 3.1 of "The CERN Large Hadron Collider: Accelerator and Experiments", JINST 3 S08001 (2008), chapter 3.
Collars, yoke and what they hold: figure 1 of the 1999 Particle Accelerator Conference paper TUAR1.
Cryostat: "LHC dipole cross section", CERN AC/DI/MM 06-2001, in the 2003 conference's paper TOAB001.
"""

from kit3d import *

MM = 2.5 / 285  # the cold mass, 570 mm across, is drawn 5 wide
APART = 97.26  # each beam pipe from the middle, at room temperature
STEEL, IRON, COLLAR = "#a9b1bb", "#59606b", "#8e99a6"
TURN, WEDGE = "#d9722e", "#7d3f1e"

# Blocks of one quarter of a coil: number of turns, and the corners at the midplane side and at the pole side,
# each from the inner to the outer edge
BLOCKS = (
    ((5, (28.0, 0.1), (43.4, 0.1), (26.7, 9.9), (41.9, 11.6)),
     (5, (26.0, 10.5), (39.9, 17.2), (21.0, 19.0), (34.1, 27.0)),
     (3, (18.8, 20.8), (29.4, 31.8), (14.1, 24.5), (24.1, 36.2)),
     (2, (11.1, 25.8), (16.7, 40.1), (7.4, 27.1), (12.4, 41.6))),
    ((9, (43.9, 0.1), (59.3, 0.1), (41.7, 14.5), (57.0, 16.7)),
     (16, (40.9, 16.4), (54.6, 23.4), (24.9, 36.6), (36.5, 46.8))),
)  # fmt: skip


def polar(p, q, u):
    """From p to q around the middle of the pipe."""
    (r, a), (s, b) = ((math.hypot(*v), math.atan2(v[1], v[0])) for v in (p, q))
    r, a = interpolate(r, s, u), interpolate(a, b, u)
    return np.array([r * math.cos(a), r * math.sin(a)])


def four(quads):
    """The same shapes in all four quarters of a coil."""
    return [np.array(q) * [sy, sz] for sy in (1, -1) for sz in (1, -1) for q in quads]


def coil_turns():
    """Outlines of the 160 turns that one beam pipe has around it."""
    quads = []
    for layer in BLOCKS:
        for n, a, b, c, d in layer:
            for k in range(n):
                quads.append(
                    [polar(p, q, u) for p, q, u in ((a, c, k / n), (b, d, k / n), (b, d, (k + 1) / n), (a, c, (k + 1) / n))]
                )
    return four(quads)


def coil_wedges():
    """The copper wedges between the blocks."""
    return four([[low[3], low[4], high[2], high[1]] for layer in BLOCKS for low, high in pairwise(layer)])


def circle(y, z, r, n=48):
    a = np.linspace(0, TAU, n, endpoint=False)
    return np.stack([y + r * np.cos(a), z + r * np.sin(a)], 1)


def collar_outline():
    """Two round lobes with flat tops, joined in the middle."""
    r, top, waist = 101.18, 98.9, 18.0
    first, flat = math.acos((waist - APART) / r), math.asin(top / r)
    a = np.concatenate([np.linspace(first, PI - flat, 14), np.linspace(flat, 0, 24)])
    quarter = np.concatenate([[[0, 58.4], [waist, 58.4]], np.stack([APART + r * np.cos(a), r * np.sin(a)], 1)])
    right = np.concatenate([quarter, quarter[::-1] * [1, -1]])
    return np.concatenate([right, right[::-1] * [-1, 1]])


def beam_screen(s, r=23.2, flat=18.4):
    """A round pipe with a flat top and bottom."""
    a = np.linspace(-math.asin(flat / r), math.asin(flat / r), 16)
    side = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    return np.concatenate([side, -side]) + [s * APART, 0]


def sheet(outlines, x, color, edge=BLACK, width=1.0, opacity=1.0):
    """Flat shapes on the cut face, as one object. A larger x is nearer to the viewer."""
    out = VMobject()
    for shape in outlines:
        pts = np.column_stack([np.full(len(shape) + 1, x), MM * np.concatenate([shape, shape[:1]])])
        out.start_new_path(pts[0])
        out.add_points_as_corners(pts[1:])
    return out.set_fill(color, opacity).set_stroke(edge, width).apply_depth_test()


def both(shapes):
    return [np.array(s) * [m, 1] for m in (1, -1) for s in shapes]


def corners(shapes):
    return [np.array(s) * [1, m] for s in both(shapes) for m in (1, -1)]


def cut_face():
    """The end of the cold mass, layer by layer."""
    a = math.radians(53.8)  # where the slots for the bus-bars are
    along, out = np.array([-math.sin(a), math.cos(a)]), np.array([math.cos(a), math.sin(a)])
    slot = lambda c, w, h: [c + i * w * along + j * h * out for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mid = 254 * out
    lobe = collar_outline()
    arc = [p for p in lobe[:16] if p[0] < 70]
    insert = [[0, 117.6], [69.7, 106.4], *[p for p in arc[::-1] if p[0] > 0], [0, 58.4]]
    insert = insert + [[-y, z] for y, z in insert[-2:0:-1]]
    shim = [[APART + d, z] for d, z in ((-26, 99.6), (26, 99.6), (26, 105.5), (-26, 105.5))]
    key = [[-17.5, 262.5], [17.5, 262.5], [17.5, 272.5], [-17.5, 272.5]]
    lock = [[33, 21], [20, 34], [-20, 34], [-33, 21], [-33, -21], [-20, -34], [20, -34], [33, -21]]
    turns, wedges = ([q + [s * APART, 0] for s in (1, -1) for q in part] for part in (coil_turns(), coil_wedges()))
    flip = [np.array(insert), np.array(insert) * [1, -1]]
    return Group(
        sheet([circle(0, 0, 285, 96)], 0.01, STEEL),
        sheet([circle(0, 0, 275, 96)], 0.02, IRON),
        sheet([[[-0.4, -275], [0.4, -275], [0.4, 275], [-0.4, 275]]], 0.03, BLACK, width=0),
        sheet([*corners([slot(mid, 24, 13)]), *corners([circle(57.7, 221, 15)]), circle(0, 180.5, 30)], 0.04, BLACK, width=0),
        sheet(corners([slot(mid + s * 11.5 * along, 9.5, 9) for s in (1, -1)]), 0.05, WEDGE),
        sheet([*(np.array(key) * [1, m] for m in (1, -1)), circle(0, -180.5, 27.5), *corners([circle(91, 176.8, 8.6), circle(181.3, 120.6, 8.6)])], 0.05, STEEL),
        sheet(flip, 0.05, "#6f7783"),
        sheet(corners([shim]), 0.05, STEEL),
        sheet([lobe], 0.06, COLLAR),
        sheet([lock], 0.07, COLLAR),
        sheet([circle(0, 0, 11), *both([circle(178.3, 0, 7)]), *corners([circle(38.9, 57.7, 5), circle(156.5, 57.7, 5)])], 0.08, STEEL),
        sheet(both([circle(APART, 0, 30)]), 0.08, BLACK, width=0),
        sheet(wedges, 0.09, WEDGE, width=0.5),
        sheet(turns, 0.10, TURN, width=0.5),
        sheet(both([circle(APART, 0, 26.5)]), 0.11, STEEL),
        sheet(both([circle(APART, 0, 25)]), 0.12, BLACK, width=0),
        sheet([beam_screen(s) for s in (1, -1)], 0.13, BLACK, edge="#d8a24a", width=2.5),
    )  # fmt: skip


def ring_tube(outer, inner, front, back, color, drop=0.0):
    """A hollow cylinder along x, open at the front."""
    r, s = outer * MM, inner * MM
    shell = lathe([(r, back), (r, front)], [(r, front), (s, front)], [(s, front), (s, back)], color=color, axis=RIGHT, sides=120)
    return shell.shift(drop * MM * IN)


def dipole(long=8.0):
    """The magnet cut open at x = 0, with its cryostat cut a little further back."""
    drop = 80  # the cold mass sits above the middle of the vacuum vessel
    cold = lathe([(285 * MM, -long), (285 * MM, 0)], color=STEEL, axis=RIGHT, sides=120)
    side = lathe([(30 * MM, -long), (30 * MM, 0)], color=STEEL, axis=RIGHT).shift(MM * np.array([0, 311, -69]))
    caps = Group(
        sheet([circle(311, -69, 30)], 0.01, STEEL),
        sheet([circle(311, -69, 26)], 0.02, BLACK, width=0),
        sheet([circle(301, -80, 8), circle(321, -80, 8)], 0.03, WEDGE),
    )
    pipe = lathe([(28.6 * MM, 0), (28.6 * MM, 0.5)], color="#c98a55", axis=RIGHT).shift(180.5 * MM * OUT)
    post = lathe([(118 * MM, -(445 + drop) * MM), (118 * MM, -270 * MM)], color="#b08a4a").shift(3.0 * LEFT)
    return Group(
        ring_tube(457, 445, -2.4, -long, "#1c63b0", drop),
        ring_tube(404, 392, -1.7, -long, GREY_B, drop),
        post,
        cold,
        side,
        caps,
        cut_face(),
        pipe,
    )
