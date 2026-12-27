"""3D pieces of the extended version. Everything in the long video's kit.py is re-exported."""

from itertools import pairwise

from cern_map import *
from kit import *
from manimlib.renderer.drawing import Drawing, SurfaceDrawing
from manimlib.renderer.pipeline import PipelineState

SEE_THROUGH = PipelineState(depth_test=True, depth_write=False)
NORTH, SOUTH = "#8c2f39", "#1f4e79"
COPPER, COPPER_D, COPPER_L = "#d39a72", "#7d4a30", "#a86f4c"
WHEEL = ((0.01, 3.36), (0.9, 3.36), (1, 3.39), (1, 3.49), (0.9, 3.52), (0.01, 3.52))  # the hand wheel of a gas bottle
AWAY = 500 * DOWN  # behind the camera or beside the picture in every view used here


class HaloDrawing(Drawing):
    """Solid things in front hide it, but it never hides anything itself."""

    def draw_passes(self, render_pass):
        self.draw_pass(render_pass, "main", SEE_THROUGH, self.material.verts_per_record * self.records)


class GlassDrawing(SurfaceDrawing):
    def draw_passes(self, render_pass):
        count, order = (
            (self.order_count, self.order_buffer) if self.ordered else (self.material.verts_per_record * self.records, None)
        )
        self.draw_pass(render_pass, "main", SEE_THROUGH, count, order)


class Halo(GlowDots):
    drawing_class = HaloDrawing


class Glass(Surface):
    """A translucent surface made from a grid of points, which can be reshaped on every frame."""

    drawing_class = GlassDrawing

    def __init__(self, grid, color=GREY_B, opacity=0.12, shading=(0.3, 0.15, 0.2)):
        grid = np.asarray(grid, dtype=float)
        super().__init__(color=color, opacity=opacity, resolution=grid.shape[:2], shading=shading)
        self.mould(grid)

    def mould(self, grid):
        return self.set_points(np.asarray(grid).reshape(-1, 3))


class ExtScene(JourneyScene):
    """Never hurries from one line to the next, and can look at things from an angle."""

    breath = 1.0

    def done(self, pad: float = 0.3):
        super().done(max(pad, self.breath))

    def add_softly(self, *mobs):
        """Stands in for add() in parts of the first video, which put a path and a glowing dot there in one go."""
        super().add(*mobs)
        if len(mobs) == 2:
            start = self.time
            mobs[1].add_updater(lambda m: m.set_opacity(min((self.time - start) / 0.3, 1)))

    def look(self, theta=0, phi=0, height=8, center=ORIGIN):
        self.frame.reorient(theta, phi, 0, center, height)

    def glide(self, run, turn=0, tilt=0, far=1.25):
        """Come in once, from further away and to one side or above, and stay where look() put the camera.

        That last view should be the clearest one. turn and tilt say how many degrees away the move starts.
        """
        frame, start = self.frame, self.time
        frame.clear_updaters()
        theta, phi, height = frame.get_theta(), frame.get_phi(), frame.get_height()

        def come(m):
            rest = 1 - smooth(clip((self.time - start) / run, 0, 1))
            m.set_euler_angles(theta=theta + turn * DEG * rest, phi=phi + tilt * DEG * rest)
            m.set_height(height * (1 + (far - 1) * rest))

        come(frame)
        frame.add_updater(come)

    def fly(self, run, old, new):
        """Move the camera from one view to another. A view is theta, phi, height and centre."""
        start = self.time

        def go(frame):
            a = smooth(clip((self.time - start) / run, 0, 1))
            theta, phi, height, *centre = interpolate(np.array(old), np.array(new), a)
            frame.reorient(theta, phi, 0, centre, height)

        self.frame.clear_updaters()
        go(self.frame)
        self.frame.add_updater(go)

    def flat(self):
        self.frame.clear_updaters()
        self.frame.to_default_state()

    def fade_flat(self, run_time=0.5):
        self.clear_all(run_time)
        self.flat()

    def clock(self, rate=1.0):
        t = ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(rate * dt))
        self.add(t)
        return t

    def map_stop(self, k, name, facts, run_time=3.2, shift=0.0):
        """Fly over the accelerator complex to ring k, while bunches arrive from the machine before it."""
        cx = CernComplex()
        for later in range(k + 1, 4):
            VGroup(cx.rings[later], cx.lines[later]).set_stroke(opacity=0.3)
        start, end = cx.view(k - 1), cx.view(k)
        end = (end[0] + shift * end[1] * RIGHT, end[1])
        self.frame.reorient(-14, 56, 0, *start)
        self.frame.add_ambient_rotation(2.5 * DEG)
        t = self.clock()
        speed = cx.rings[k].get_height()
        routes = [Route(BOOSTER, level=i) for i in range(4)] if k == BOOSTER else [cx.routes[k]]
        if k == LHC:
            routes.append(cx.ti8)
        n = 2 if k == BOOSTER else 5

        def train(i, route):
            every = route.ring.length / n
            behind = (np.arange(n) + i / len(routes) * (k == BOOSTER)) * every

            def run(m):
                m.put(speed * (t.get_value() - 0.55 * run_time) - behind, min(t.get_value() / 0.5, 1))

            return Bunches(self.frame, route, -route.lead.length, n, size=0.02 if k == BOOSTER else 0.026).add_updater(run)

        text = VGroup(label(name, 60, RING_COLORS[k]), VGroup(*(label(f, 38, GREY_A) for f in facts)))
        text[1].arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        text.arrange(DOWN, buff=0.3, aligned_edge=LEFT).to_corner(UL, buff=0.5)
        text.set_backstroke(BLACK, 8).fix_in_frame()
        site = Group(cx.linac, *cx.machines)
        self.add(site, *(train(i, r) for i, r in enumerate(routes)))
        self.zoom(
            start,
            end,
            run_time,
            FadeIn(site, time_span=(0, 0.6)),
            FadeIn(text, time_span=(0.65 * run_time, 0.9 * run_time)),
        )

    def tour(self, cx, end, run_time, *others, labels=()):
        """Pull back from the linac to the LHC, just fast enough to keep up with a beam on its way through the chain.

        Each of the labels appears together with its machine.
        """
        start = cx.view(-1)
        rate = math.log(end[1] / start[1])
        rise = lambda u: math.expm1(rate * u) / math.expm1(rate)
        track, begins = cx.grand_tour()
        total = begins[LHC] / rise(0.93)  # the beam reaches the last transfer line shortly before the end
        when = [math.log1p(b / total * math.expm1(rate)) / rate for b in begins]
        when = [0.03, when[PS] - 0.04, when[SPS] - 0.06, 0.74]
        t = self.clock(1 / run_time)
        slope = rate * math.exp(rate) / math.expm1(rate)

        def run(m):
            u = t.get_value()
            m.put(total * (rise(u) if u < 1 else 1 + slope * (u - 1)), min(u * run_time / 0.5, 1))

        spans = [(w * run_time, w * run_time + 0.8) for w in when]
        self.add(Bunches(self.frame, track, 0, tail=22, size=0.032).add_updater(run))
        self.zoom(
            start,
            end,
            run_time,
            *(FadeIn(m, time_span=s) for m, s in zip(cx.machines, spans)),
            *(FadeIn(m, time_span=s) for m, s in zip(labels, spans)),
            *others,
        )

    def leave_map(self):
        self.fade_flat()


def caption(text, font_size=44, color=WHITE):
    """Text that stays put while the camera moves."""
    return label(text, font_size, color).set_backstroke(BLACK, 8).fix_in_frame()


def formula(tex, font_size=60, tint=WHITE, **t2c):
    """A formula that stays put while the camera moves. Colours are given per symbol."""
    return (
        Tex(tex, font_size=font_size, t2c=t2c)
        .set_color(tint)
        .set_color_by_tex_to_color_map(t2c)
        .set_backstroke(BLACK, 8)
        .fix_in_frame()
    )


class Bunches(Halo):
    """Bunches with a short tail, whose size follows the camera. where(s) gives points, and s < start is out of sight."""

    def __init__(self, frame, track, start, count=1, color=WHITE, size=0.026, tail=9, gap=0.008):
        self.frame, self.track, self.start, self.size_, self.gap = frame, track, start, size, gap
        self.fall = np.tile(np.linspace(1, 0.25, tail), count)
        self.back = np.tile(np.arange(tail), count)
        self.tail = tail
        super().__init__(np.zeros((count * tail, 3)), color=color)

    def put(self, s, shown=1.0):
        """s holds the distance along the track of every bunch, and shown goes from 0 to 1 to fade them in."""
        h = self.frame.get_height()
        s = np.repeat(np.atleast_1d(s), self.tail) - self.back * self.gap * h
        # Lifted a little, so that no roof cuts the glow in half
        self.set_points(self.track.at(np.maximum(s, self.start)) + min(0.6 * self.size_ * h, 0.02) * OUT)
        self.set_radii(shown * self.size_ * h * self.fall * np.clip((s - self.start) / (0.05 * h), 1e-4, 1))
        return self


class Swarm(Group):
    """Many protons as small lit balls with a faint glow. Add it after anything solid it can pass behind."""

    def __init__(self, points, color=RED, radius=0.045, glow=0.1):
        points = np.asarray(points, dtype=float)
        self.glow = Halo(points, color=color, radius=5 * radius, opacity=glow)
        self.balls = DotCloud(points, color=color, radius=radius).make_3d(0.15, 0.1, 0.3)
        super().__init__(self.glow, self.balls)
        self.halo, self.size = glow, radius

    def put(self, points):
        for m in self:
            m.set_points(points)
        return self

    def show(self, a):
        """Half faded balls would still hide any glass behind them, so a swarm fades by the size of its dots."""
        self.glow.set_radius(5 * self.size * a)
        self.balls.set_radius(self.size * a)

    def tint(self, rgb):
        """One colour per proton, as an array of rgb rows."""
        for m, alpha in zip(self, (self.halo, 1.0)):
            m.set_rgba_array(np.concatenate([rgb, np.full((len(rgb), 1), alpha)], 1))
        return self


class Fade(UpdateFromAlphaFunc):
    """Keeps no copy of the mobject. Manim updates the copy as well, so a mobject that keeps its own time would run double."""

    def create_starting_mobject(self):
        return self.mobject


def appear(*mobs, out=False, **kwargs):
    """Fade in swarms, balls or landscapes without getting in the way of whatever moves them.

    A group whose own updater moves its members has to be passed whole, or it would be taken apart.
    """

    def update(group, a):
        for m in group.get_family():
            if isinstance(m, (Swarm, Ball, Terrain)):
                m.show(1 - a if out else a)

    return Fade(mobs[0] if len(mobs) == 1 else Group(*mobs), update, **kwargs)


def vanish(*mobs, **kwargs):
    return appear(*mobs, out=True, remover=True, **kwargs)


def blend(a, b, t):
    """Rows of rgb between two colours, for t in 0..1."""
    return color_to_rgb(a) + np.clip(t, 0, 1)[:, None] * (color_to_rgb(b) - color_to_rgb(a))


def sweep(x, ry, rz=None, sides=48):
    """Grid of points on a tube along x whose half width and half height vary along it."""
    u = np.linspace(0, TAU, sides + 1)
    ry, rz = np.broadcast_to(ry, len(x)), np.broadcast_to(ry if rz is None else rz, len(x))
    return np.stack([np.repeat(np.asarray(x)[:, None], sides + 1, 1), np.outer(ry, np.cos(u)), np.outer(rz, np.sin(u))], -1)


def tube(radius, length, color=GREY_B, opacity=0.1, rings=9):
    """A see-through beam pipe along x: its wall and its hoops. Add it after what it contains.

    The hoops come second, because a line hides any glass drawn after it, even while it is still fading in.
    """
    xs = np.linspace(-length / 2, length / 2, rings)
    hoops = VGroup(*(Circle(radius=radius).rotate(PI / 2, UP).move_to(x * RIGHT) for x in xs))
    hoops.set_stroke(color, 1.5, 0.45).apply_depth_test()
    return Group(Glass(sweep(np.linspace(xs[0], xs[-1], 7), radius), color, opacity), hoops)


def lathe(*profiles, color=GREY_B, span=(0, TAU), axis=OUT, shading=(0.25, 0.25, 0.35), sides=48):
    """A solid of revolution. Each profile is a list of (radius, height), and a new profile makes a sharp edge."""
    a = np.linspace(*span, sides + 1)
    parts = Group()
    for profile in profiles:
        r, h = np.array(profile, dtype=float).T
        grid = np.stack([np.outer(r, np.cos(a)), np.outer(r, np.sin(a)), np.repeat(h[:, None], len(a), 1)], -1)
        if np.allclose(axis, RIGHT):
            grid = grid[..., [2, 0, 1]]
        parts.add(Surface(color=color, resolution=grid.shape[:2], shading=shading).set_points(grid.reshape(-1, 3)))
    return parts


def cutaway(points, color):
    """The half behind the x axis, seen from -y, of a solid of revolution with a closed outline of (x, r)."""
    corners = [*points, points[0]]
    walls = lathe(*([(r, x) for x, r in pair] for pair in pairwise(corners)), color=color, span=(-PI / 2, PI / 2), axis=RIGHT)
    for s in (1, -1):
        face = VMobject().set_points_as_corners([[x, 0, s * r] for x, r in corners])
        walls.add(face.set_fill(interpolate_color(color, WHITE, 0.25), 1).set_stroke(WHITE, 1, 0.4).apply_depth_test())
    return walls


HOSE = np.array([1.02, 0, 3.02])  # where the hose leaves the regulator of a gas_bottle


def gas_bottle(side=1):
    """A hydrogen cylinder, 3.5 tall, that stands on the origin and faces -y. Its regulator is on the side of +x or -x."""
    brass, steel = "#b8a06a", GREY_B
    u = np.linspace(0, PI / 2, 9)
    shoulder = [(0.17 + 0.43 * math.cos(t), 2.0 + 0.45 * math.sin(t)) for t in u]
    body = lathe([(0.001, 0), (0.57, 0)], [(0.57, 0), (0.6, 0.04), (0.6, 1.0), *shoulder, (0.17, 2.6)], color="#d5281c")
    valve = lathe(
        [(0.22, 2.55), (0.22, 2.67)],
        [(0.22, 2.67), (0.13, 2.67)],
        [(0.13, 2.67), (0.13, 3.25)],
        [(0.13, 3.25), (0.001, 3.25)],
        [(0.05, 3.25), (0.05, 3.42)],
        color=brass,
    )
    ribs = np.linspace(0, TAU, 97)
    edge = 0.21 + 0.018 * np.cos(8 * ribs)
    grid = np.stack([np.stack([k * edge * np.cos(ribs), k * edge * np.sin(ribs), 0 * ribs + z], 1) for k, z in WHEEL])
    wheel = Surface(color=brass, resolution=grid.shape[:2], shading=SOFT).set_points(grid.reshape(-1, 3))
    rod = lambda a, b, r, c: Cylinder(radius=r, height=get_norm(np.subtract(b, a)), axis=np.subtract(b, a), color=c, shading=SOFT)
    link = lambda a, b, r, c: rod(a, b, r, c).move_to((np.array(a) + b) / 2)
    regulator = Group(
        link([side * 0.1, 0, 3.0], [side * 0.8, 0, 3.0], 0.045, brass),
        link([side * 0.14, 0, 3.0], [side * 0.3, 0, 3.0], 0.08, brass),
        Sphere(radius=0.15, color=brass, shading=SOFT).move_to([side * 0.8, 0, 3.0]),
        link([side * 0.8, 0, 3.0], [side * 1.02, 0, 3.02], 0.045, brass),
        link([side * 0.8, 0, 2.88], [side * 0.8, 0, 2.7], 0.06, brass),
        lathe(
            [(0.001, 2.42), (0.07, 2.42)], [(0.07, 2.42), (0.1, 2.5), (0.08, 2.72)], [(0.08, 2.72), (0.001, 2.72)], color=GREY_E
        ).shift(0.8 * side * RIGHT),
    )
    for x, turn in ((0.61, 0.9), (0.99, -0.5)):
        c = np.array([side * x, 0, 3.36])
        regulator.add(link([side * 0.8, 0, 3.05], c, 0.035, brass), link(c + 0.05 * UP, c + 0.07 * DOWN, 0.17, steel))
        dial = VGroup(Circle(radius=0.168).set_fill(GREY_A, 1).set_stroke(steel, 2))
        dial.add(
            *(Line(0.11 * v, 0.14 * v).set_stroke(BLACK, 1.5) for v in (rotate_vector(UP, t) for t in np.arange(-2, 2.1, 0.5)))
        )
        dial.add(Line(ORIGIN, 0.1 * rotate_vector(UP, turn)).set_stroke(RED_E, 2.5))
        regulator.add(dial.rotate(PI / 2, RIGHT, about_point=ORIGIN).shift(c + 0.075 * DOWN).apply_depth_test())
    name = Tex(R"\textbf{H}_2").set_height(0.42).center()
    name.apply_function(lambda p: [0.63 * math.sin(p[0] / 0.63), -0.63 * math.cos(p[0] / 0.63), 1.55 + p[1]])
    name.set_fill(GREY_A, 1).set_stroke(width=0).apply_depth_test()
    return Group(body, valve, wheel, regulator, name)


def bottle_on_map(cx):
    """The bottle beside the start of Linac4, far too big, and its hose."""
    foot, size = cx.source * [1, 1, 0] + [0.36, 0.1, 0], 0.11
    bottle = gas_bottle(-1).rotate(-20 * DEG, OUT, about_point=ORIGIN).scale(size, about_point=ORIGIN).shift(foot)
    a, b = foot + size * rotate_vector(HOSE * [-1, 1, 1], -20 * DEG), cx.source
    hose = VMobject().set_points_smoothly([a, a + [-0.035, 0, -0.03], (a + b) / 2 + 0.06 * IN, b])
    return Group(bottle, hose.set_stroke(GREY_B, 3).apply_depth_test())


def block(size, color=SOUTH, center=ORIGIN, opacity=1.0):
    return Prism(*size, color=color, opacity=opacity, shading=SOFT).move_to(center)


def extrude(outline, depth, color, opacity=1.0, edge=WHITE):
    """Turn a flat outline in the y-z plane into a solid along x."""
    face = VMobject().set_points_as_corners(outline).set_fill(color, opacity).set_stroke(edge, 0.8, 0.5)
    return Prismify(face, depth, RIGHT, shading=SOFT)


def multipole(n, length=1.6, bore=0.8, outer=2.3, opacity=1.0, flip=False):
    """n poles around the x axis, alternately north and south. With m = n / 2 their faces follow r^m cos(m a) = bore^m."""
    m = n / 2
    u = np.linspace(-1, 1, 13) * 57.7 * DEG / m
    r = bore * np.cos(m * u) ** (-1 / m)
    tip = np.stack([r * np.cos(u), r * np.sin(u)], 1)
    half = 0.85 * u[-1]
    back = [[outer * math.cos(half), outer * math.sin(half)], [outer * math.cos(half), -outer * math.sin(half)]]
    shape = np.concatenate([tip, back, tip[:1]])
    poles = Group()
    for k in range(n):
        a = PI / n + k * TAU / n
        y = shape[:, 0] * math.cos(a) - shape[:, 1] * math.sin(a)
        z = shape[:, 0] * math.sin(a) + shape[:, 1] * math.cos(a)
        color = NORTH if (k + flip) % 2 == 0 else SOUTH
        poles.add(extrude(np.stack([0 * y - length / 2, y, z], 1), length, color, opacity))
    return poles


def quad_magnet(*args, **kwargs):
    return multipole(4, *args, **kwargs)


class Terrain(Group):
    """A surface over a grid that can be reshaped on every frame, coloured by height."""

    def __init__(self, x, y, height, low=BLUE_E, high=TEAL_B, z_range=(0.0, 1.0), ribs=(15, 11)):
        self.gx, self.gy = np.meshgrid(x, y, indexing="ij")
        self.low, self.high, self.z_range, self.alpha = low, high, z_range, 1.0
        self.skin = Surface(resolution=self.gx.shape, shading=(0.15, 0.1, 0.3))
        self.cuts = [np.linspace(0, n - 1, k).astype(int) for n, k in zip(self.gx.shape, ribs)]
        self.ribs = VGroup(*(VMobject() for _ in range(sum(ribs)))).set_stroke(WHITE, 1, 0.3)
        self.ribs.apply_depth_test()
        self.mould(height)
        super().__init__(self.skin, self.ribs)

    def mould(self, height):
        z = height(self.gx, self.gy)
        pts = np.stack([self.gx, self.gy, z], -1)
        self.skin.set_points(pts.reshape(-1, 3))
        a, b = self.z_range
        rgb = blend(self.low, self.high, (z.ravel() - a) / (b - a))
        self.skin.set_rgba_array(np.concatenate([rgb, np.full((len(rgb), 1), self.alpha)], 1))
        lift = pts + 0.012 * OUT
        lines = [lift[i] for i in self.cuts[0]] + [lift[:, j] for j in self.cuts[1]]
        for rib, line in zip(self.ribs, lines):
            rib.set_points_as_corners(line)
        return self

    def show(self, a):
        self.alpha = a
        self.skin.set_opacity(a)
        self.ribs.set_stroke(opacity=0.3 * a)


def fodo(cells=3, points=60, strength=0.75, thick=0.0):
    """Periodic optics of a row of lenses one unit apart, each with 1/f = strength.

    Returns s, and for both planes the beta function and the phase. Lenses sit at whole numbers and
    focus in x at the even ones. They are thin, or else fill that fraction of the space between centres.
    """
    n = 2 * points  # steps in one cell
    s = np.arange(cells * n + 1) / points
    mid = (np.arange(n) + 0.5) / points
    d = np.abs((mid + 0.5) % 1 - 0.5)
    sign = np.where(np.round(mid).astype(int) % 2 == 0, 1.0, -1.0)
    width = max(thick, 2 / points)  # a thin lens takes the two steps next to its centre
    k = np.where(d < width / 2, sign * strength / width, 0.0)
    out = []
    for plane in (1, -1):
        steps = []
        for q in plane * k:
            h, w = 1 / points, math.sqrt(abs(q))
            if q > 0:
                steps.append(np.array([[math.cos(w * h), math.sin(w * h) / w], [-w * math.sin(w * h), math.cos(w * h)]]))
            elif q < 0:
                steps.append(np.array([[math.cosh(w * h), math.sinh(w * h) / w], [w * math.sinh(w * h), math.cosh(w * h)]]))
            else:
                steps.append(np.array([[1, h], [0, 1]]))
        m = np.eye(2)
        for step in steps:
            m = step @ m
        mu = math.acos((m[0, 0] + m[1, 1]) / 2)
        b, a = m[0, 1] / math.sin(mu), (m[0, 0] - m[1, 1]) / (2 * math.sin(mu))
        beta = [b]
        for (m11, m12), (m21, m22) in steps:
            g = (1 + a * a) / b
            b, a = (
                m11 * m11 * b - 2 * m11 * m12 * a + m12 * m12 * g,
                -m11 * m21 * b + (m11 * m22 + m12 * m21) * a - m12 * m22 * g,
            )
            beta.append(b)
        beta = np.concatenate([np.tile(beta[:-1], cells), beta[:1]])
        out += [beta, np.concatenate([[0], np.cumsum(np.diff(s) * 0.5 * (1 / beta[1:] + 1 / beta[:-1]))])]
    return s, *out


def face_camera(mob, frame):
    """Turn flat things, such as arrows and letters, towards the camera."""
    return mob.apply_matrix(frame.get_orientation().as_matrix(), about_point=mob.get_center())


def arrow3d(start, end, color=YELLOW, width=0.05, tip=0.22):
    """A solid arrow, readable from any side."""
    start, end = np.array(start, dtype=float), np.array(end, dtype=float)
    d = end - start
    size = max(get_norm(d), 1e-3)
    tip = min(tip, 0.6 * size)
    neck = end - tip * d / size
    shaft = Line3D(start, neck, width=width, color=color, shading=SOFT, resolution=(9, 2))
    head = Cone(radius=1.7 * tip / 3.4, height=tip, axis=d / size, color=color, shading=SOFT, resolution=(17, 2))
    return Group(shaft, head.move_to((neck + end) / 2))


class Arrows(VGroup):
    """Light arrows that can be moved on every frame. Their heads always face the camera."""

    def __init__(self, n, color=YELLOW, width=5, head=0.24, frame=None):
        super().__init__(
            *(VGroup(VMobject().set_stroke(color, width), VMobject().set_stroke(width=0).set_fill(color, 1)) for _ in range(n))
        )
        self.head, self.frame = head, frame

    def put(self, starts, ends):
        view = self.frame.get_orientation().as_matrix()[:, 2] if self.frame is not None else OUT
        for (shaft, tip), a, b in zip(self, np.asarray(starts, dtype=float), np.asarray(ends, dtype=float)):
            size = max(get_norm(b - a), 1e-4)
            d = (b - a) / size
            h = min(self.head, 0.7 * size)
            side = 0.45 * h * normalize(np.cross(d, view))
            neck = b - h * d
            shaft.set_points_as_corners([a, neck])
            tip.set_points_as_corners([b, neck + side, neck - side, b])
        return self


def annulus(r0, r1, z=0.0, color=GREY_A, opacity=0.35, axis=OUT):
    """A flat see-through disc, or ring if r0 > 0, centred on an axis at height z."""
    u = np.linspace(0, TAU, 61)
    grid = np.stack([np.stack([r * np.cos(u), r * np.sin(u), 0 * u + z], 1) for r in np.linspace(r0, r1, 4)])
    if np.allclose(axis, RIGHT):
        grid = grid[..., [2, 0, 1]]
    return Glass(grid, color, opacity)


class Ball(Group):
    """One particle, solid with a glow."""

    def __init__(self, radius=0.13, color=RED, glow=0.4):
        super().__init__(
            Sphere(radius=radius, color=color, shading=(0.4, 0.3, 0.4), resolution=(31, 16)),
            Halo(np.zeros((1, 3)), color=color, radius=4 * radius, opacity=glow),
        )
        self.halo = glow

    def show(self, a):
        self[0].set_opacity(a)
        self[1].set_opacity(self.halo * a)

    def put(self, p):
        for m in self:
            m.move_to(p)
        return self


def sector_block(r0, r1, a0, a1, z0, z1, color=SOUTH, n=7):
    """A bending magnet: a piece of a ring with a rectangular cross-section."""
    a = np.linspace(a0, a1, n)
    ring = [np.stack([r * np.cos(b), r * np.sin(b), 0 * b + z0], 1) for r, b in ((r0, a), (r1, a[::-1]))]
    face = VMobject().set_points_as_corners([*ring[0], *ring[1], ring[0][0]])
    return Prismify(face.set_fill(color, 1).set_stroke(WHITE, 0.6, 0.4), z1 - z0, OUT, shading=SOFT)


def pointer(tex, color, where, frame, font_size=46):
    """A letter that follows a point and always faces the camera."""
    base = Tex(tex, font_size=font_size).set_color(color).set_backstroke(BLACK, 8).center()
    turned = lambda: face_camera(base.copy(), frame).move_to(where())

    def follow(m):  # moves the outlines only, so that the label can still be faded
        for old, new in zip(m.get_family(), turned().get_family()):
            old.set_points(new.get_points())

    return turned().add_updater(follow)


class Stream(Swarm):
    """Particles flowing along a path. where tells, from the distances along it, which of them are drawn."""

    def __init__(self, path, color, clock, n=240, spread=0.07, speed=3.0, where=None, seed=0, **kw):
        pts = np.array([path.quick_point_from_proportion(t) for t in np.linspace(0, 1, 200)])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        slope = np.gradient(pts, axis=0)
        slope /= np.linalg.norm(slope, axis=1)[:, None]
        rng = np.random.default_rng(seed)
        u0, (a, b) = rng.uniform(0, d[-1], n), rng.normal(0, spread, (2, n))

        def points():
            u = (u0 + speed * clock.get_value()) % d[-1]
            x, y, dx, dy = (np.interp(u, d, v) for v in (pts[:, 0], pts[:, 1], slope[:, 0], slope[:, 1]))
            out = np.stack([x - a * dy, y + a * dx, b], 1)
            if where:
                out[~where(u)] = AWAY
            return out

        super().__init__(points(), color, **kw)
        self.add_updater(lambda m: m.put(points()))


class Channel(Group):
    """A row of alternating quadrupoles with a matched beam running through it towards +x."""

    def __init__(self, cells=3, pitch=2.1, size=0.42, n=2400, strength=1.5, seed=1, radius=0.035):
        self.s, *self.optics = fodo(cells, strength=strength)
        self.pitch, self.size, self.cells = pitch, size, cells
        rng = np.random.default_rng(seed)
        self.along = rng.uniform(0, 2 * cells, n)
        self.amp, self.phase = rng.rayleigh(0.5, (2, n)), rng.uniform(0, TAU, (2, n))
        # Protons go towards +x, so a magnet with its north poles at 45 degrees squeezes them vertically
        self.quads = Group(
            *(quad_magnet(0.28, 1.0, 1.75, flip=k % 2 == 0).shift((k - cells) * pitch * RIGHT) for k in range(2 * cells + 1))
        )
        self.swarm = Swarm(self.where(), RED, radius, 0.07)
        self.envelope = Glass(self.outline(), YELLOW, 0.13)
        super().__init__(self.quads, self.swarm, self.envelope)

    def where(self):
        bx, px, by, py = (np.interp(self.along, self.s, v) for v in self.optics)
        y, z = (self.size * a * np.sqrt(b) * np.cos(p + f) for a, b, p, f in zip(self.amp, (bx, by), (px, py), self.phase))
        return np.stack([(self.along - self.cells) * self.pitch, y, z], 1)

    def outline(self, sigmas=2.5):
        s = self.s[::4]
        ry, rz = (0.5 * sigmas * self.size * np.sqrt(self.optics[i][::4]) for i in (0, 2))
        return sweep((s - self.cells) * self.pitch, ry, rz)

    def run(self, speed=1.0):
        def step(m, dt):
            self.along = (self.along + speed * dt) % (2 * self.cells)
            m.put(self.where())

        self.swarm.add_updater(step)
        return self
