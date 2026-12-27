"""Part 8: collisions and luminosity, the Higgs boson, and the end of the journey."""

from kit3d import *
from ext_f import E18_Bucket


def sphere_points(n, rng):
    """Directions spread evenly over a sphere."""
    p = rng.normal(0, 1, (n, 3))
    return p / np.linalg.norm(p, axis=1)[:, None]


class E30_Collide(ExtScene):
    def construct(self):
        self.targets()
        self.empty_space()
        self.squeeze()
        self.sixty()
        self.luminosity()
        self.crossing()
        self.lens()
        self.web()

    def targets(self):
        """One proton on a proton at rest, and then on one that comes the other way."""
        self.say("c2")
        self.look(-16, 76, 7.8)
        self.glide(16, turn=32)
        rng = np.random.default_rng(9)
        n = 320
        way = sphere_points(n, rng) * rng.uniform(0.55, 1.0, (n, 1))

        def burst(centre, drift, spread, color_far):
            """Debris that flies apart from a point, carried forward by the momentum that came in."""
            age = ValueTracker(0)
            v = way * spread + np.array([drift, 0, 0])
            out = Swarm(np.tile(AWAY, (n, 1)), YELLOW, 0.05, 0.13)
            out.tint(blend(YELLOW, color_far, rng.uniform(0, 1, n)))
            return age, out.add_updater(
                lambda m: m.put(centre + v * age.get_value() if age.get_value() > 0 else np.tile(AWAY, (n, 1)))
            )

        still = np.array([-1.4, 0, -0.2])
        start = still + 3.6 * LEFT
        target, shot, twin = (
            Ball(0.2, GREY_B, 0.3).put(still),
            Ball(0.2, RED, 0.5).put(start),
            Ball(0.2, BLUE, 0.5).put(-start * [1, 1, -1]),
        )
        aim = Arrows(2, WHITE, 5, 0.26, self.frame).put(
            [start + 0.35 * RIGHT, -start * [1, 1, -1] + 0.35 * LEFT], [start + 1.5 * RIGHT, -start * [1, 1, -1] + 1.5 * LEFT]
        )
        move = lambda m, p, q: UpdateFromAlphaFunc(m, lambda b, a: b.put(interpolate(p, q, a)), rate_func=linear)
        self.play(appear(shot, twin), FadeIn(aim), run_time=0.7)
        self.upto(0, 3.0)
        self.play(vanish(twin), FadeOut(aim[1]), appear(target), run_time=0.7)
        self.upto(0, 4.2)
        self.play(FadeOut(aim[0], time_span=(0, 0.2)), move(shot, start, still + 0.3 * LEFT), run_time=0.6)
        self.remove(shot, target)
        age, debris = burst(still, 2.1, np.array([0.25, 0.4, 0.4]), RED)
        self.add(debris)
        one = VGroup(
            formula(R"\sqrt{2\,E\,m_p c^2} \approx 113~\mathrm{GeV}", 50, E=P_COLOR), caption("one beam", 40, GREY_A)
        ).arrange(DOWN, buff=0.25)
        one.move_to([-3.9, 2.85, 0]).fix_in_frame()
        self.play(age.animate.set_value(4.4), FadeIn(one, time_span=(1.6, 2.4)), run_time=self.left(1) - 0.35, rate_func=linear)
        debris.clear_updaters()
        self.play(vanish(debris), run_time=0.3)

        mid = np.array([0, 0, -0.5])
        a, b = Ball(0.2, RED, 0.5), Ball(0.2, BLUE, 0.5)
        far = 9.8 * RIGHT  # outside the picture on both sides
        self.add(a.put(mid - far), b.put(mid + far))
        self.play(move(a, mid - far, mid + 0.2 * LEFT), move(b, mid + far, mid + 0.2 * RIGHT), run_time=1.6)
        self.remove(a, b)
        age, debris = burst(mid, 0.0, np.array([1.0, 1.0, 1.0]), BLUE)
        self.add(debris)
        two = VGroup(formula(R"2E = 13\,600~\mathrm{GeV}", 50, E=P_COLOR), caption("two beams", 40, GREY_A)).arrange(
            DOWN, buff=0.25
        )
        two.move_to([3.9, 2.85, 0]).fix_in_frame()
        more = formula(R"\times~120", 76, YELLOW).move_to([0, -3.1, 0])
        self.play(
            age.animate.set_value(2.6),
            FadeIn(two, time_span=(0.4, 1.1)),
            FadeIn(more, time_span=(3.4, 4.1)),
            run_time=self.left() + 0.4,
            rate_func=rush_from,
        )
        self.done(1.5)
        debris.clear_updaters()
        self.fade_flat()

    def pair(self, n, size, seed=2, radius=0.04):
        """Two bunches on the x axis, a distance x either side of the middle."""
        rng = np.random.default_rng(seed)
        x = ValueTracker(6.5)
        shapes = rng.normal(0, 1, (2, n, 3)) * size
        out = Group(*(Swarm(s, c, radius, 0.1) for s, c in zip(shapes, (RED, BLUE))))

        def put(m):
            for swarm, s, sign in zip(m, shapes, (-1, 1)):
                swarm.put(s + [sign * x.get_value(), 0, 0])

        return x, out.add_updater(put)

    def empty_space(self):
        self.say("x1")
        self.look(-30, 72, 8.0)
        x, both = self.pair(1300, [1.35, 0.5, 0.5])
        labs = VGroup(formula("10^{11}", 60, RED).move_to([-4.6, 2.6, 0]), formula("10^{11}", 60, BLUE).move_to([4.6, 2.6, 0]))
        x.set_value(4.6)
        self.add(both)
        self.play(appear(both), FadeIn(labs), run_time=0.9)
        miss = caption("almost all of them miss", 50).move_to([0, -3.1, 0])
        T = self.left(1) - 0.5
        self.play(
            x.animate(rate_func=linear, run_time=T).set_value(-6.0),
            self.frame.animate(run_time=0.55 * T, rate_func=smooth).reorient(-48, 74, 0, ORIGIN, 3.4),
            FadeOut(labs, time_span=(3.9, 4.6)),
            FadeIn(miss, time_span=(0.62 * T, 0.62 * T + 0.8)),
            run_time=T,
        )
        self.upto(1, -0.35)
        both.clear_updaters()
        self.fade_flat(0.35)

    def squeeze(self):
        """The last lenses. A tighter waist needs a wider beam inside them, by beta* + s^2 / beta*."""
        self.look(-24, 72, 8.8, [0, 0, 0.15])
        self.glide(9, turn=-32, far=1.2)
        lens = 4.4
        waist = ValueTracker(5.0)

        def radius(s):
            s = np.abs(s)
            b = waist.get_value()
            inside = 0.2 * np.sqrt(b + np.minimum(s, lens) ** 2 / b)
            u = np.clip((s - lens) / 2.6, 0, 1)
            return inside + (0.6 - inside) * u * u * (3 - 2 * u)

        rng = np.random.default_rng(3)
        n, long = 1270, 19.0
        t = self.clock(2.6)
        x0, yz = rng.uniform(0, long, (2, n)), rng.normal(0, 0.42, (2, n, 2))

        def beam(k, sign, color):
            def put(m):
                x = (x0[k] + sign * t.get_value()) % long - long / 2
                m.put(np.concatenate([x[:, None], radius(x)[:, None] * yz[k]], 1))

            return Swarm(np.zeros((n, 3)), color, 0.034, 0.08).add_updater(put)

        flows = [beam(0, 1, RED), beam(1, -1, BLUE)]
        xs = np.linspace(-long / 2, long / 2, 90)
        skin = Glass(sweep(xs, radius(xs)), YELLOW, 0.16).add_updater(lambda m: m.mould(sweep(xs, radius(xs))))
        quads = Group(*(quad_magnet(0.8, 1.5, 2.45, flip=k == 0).shift(s * lens * RIGHT) for k, s in enumerate((-1, 1))))
        self.add(quads, *flows, skin)
        self.play(FadeIn(quads), appear(*flows), FadeIn(skin), run_time=0.8)
        beta = formula(R"\beta(s) = \beta^* + {s^2 \over \beta^*}", 52, **{R"\beta": TEAL_B}).move_to([-4.4, 3.05, 0])
        self.upto(1, 2.0)
        self.play(FadeIn(beta), waist.animate.set_value(0.5), run_time=2.6)
        size = formula(
            R"\sigma = \sqrt{\varepsilon\,\beta^*} \approx 10~\mu\mathrm{m}",
            52,
            **{R"\sigma": YELLOW, R"\varepsilon": ORANGE, R"\beta": TEAL_B},
        ).move_to([4.1, 3.05, 0])
        self.upto(1, 5.4)
        self.play(FadeIn(size), run_time=0.8)
        # Drawn to scale: a hair 70 microns thick, and a beam of one sigma
        hair = Circle(radius=0.8).set_fill(GREY_BROWN, 0.9).set_stroke(GREY_A, 2).move_to([3.7, -2.9, 0])
        tiny = Circle(radius=0.23).set_fill(YELLOW, 1).set_stroke(width=0).move_to([5.2, -2.9, 0])
        names = VGroup(label("hair", 40).next_to(hair, LEFT, buff=0.2), label("beam", 40, YELLOW).next_to(tiny, RIGHT, buff=0.2))
        inset = VGroup(hair, tiny, names).fix_in_frame()
        self.upto(1, 8.4)
        self.play(FadeIn(inset), run_time=0.8)
        self.upto(2, -0.4)
        for m in (*flows, skin):
            m.clear_updaters()
        self.fade_flat(0.4)

    def sixty(self):
        self.look(-26, 74, 6.6)
        self.glide(8, turn=34, far=1.35)
        rng = np.random.default_rng(5)
        x, both = self.pair(1100, [0.95, 0.2, 0.2], 6)
        x.set_value(5.0)
        self.add(both)
        self.play(appear(both), run_time=0.4)
        hits = 60
        place = rng.normal(0, 1, (hits, 3)) * [0.55, 0.15, 0.15]
        when = np.sort(rng.normal(0, 0.55, hits))  # distance still to go when each pair meets
        clock = self.clock()
        born = np.full(hits, 99.0)
        sparks = Halo(np.tile(AWAY, (hits, 1)), color=YELLOW, radius=0.5, opacity=0.75)

        def shine(m):
            fresh = (born > 90) & (x.get_value() < -when)
            born[fresh] = clock.get_value()
            age = clock.get_value() - born
            m.set_points(np.where((age >= 0)[:, None], place, AWAY)).set_radii(
                np.where(age >= 0, 0.55 * np.exp(-2.2 * np.maximum(age, 0)) + 0.1, 0.01)
            )

        sparks.add_updater(shine)
        self.add(sparks)
        words = (
            VGroup(formula(R"\approx 60", 84, YELLOW), caption("collisions per crossing", 46))
            .arrange(DOWN, buff=0.25)
            .move_to([0, 2.75, 0])
            .fix_in_frame()
        )
        self.play(x.animate.set_value(0.9), run_time=1.6, rate_func=linear)
        self.play(x.animate.set_value(-0.9), FadeIn(words, time_span=(0.8, 1.6)), run_time=2.2, rate_func=linear)
        self.play(x.animate.set_value(-8.5), run_time=max(self.left() + 0.4, 2), rate_func=rush_into)
        self.done(1.5)
        for m in (both, sparks):
            m.clear_updaters()
        self.fade_flat()

    def luminosity(self):
        """Each factor of the formula, with a picture of what it does to the two beams."""
        self.say("x2")
        self.look(-20, 72, 9.0, [0, 0, 1.45])
        f = formula(
            R"L = {N_1 N_2\, n_b\, f \over 4\pi\, \sigma_x \sigma_y}",
            96,
            **{"N_1": RED, "N_2": BLUE, "n_b": GREEN, R"\sigma_x": YELLOW, R"\sigma_y": YELLOW},
        )
        f.move_to([0, 2.35, 0])
        pick = lambda: [VGroup(f["N_1"][0], f["N_2"][0]), VGroup(f["n_b"][0]), VGroup(f[R"\sigma_x"][0], f[R"\sigma_y"][0])]
        parts = pick()
        frames = [
            VGroup(*(SurroundingRectangle(p, buff=0.07).set_stroke(c, 3) for p in part)).fix_in_frame()
            for part, c in zip(parts, (WHITE, GREEN, YELLOW))
        ]
        rng = np.random.default_rng(12)
        each, most = 330, 4
        shape = rng.normal(0, 1, (2, most * each, 3)) * [0.3, 0.42, 0.42]
        index, train = np.tile(np.arange(each), most), np.repeat(np.arange(most), each)
        crowd, count, width = ValueTracker(0.22), ValueTracker(1), ValueTracker(1)

        def put(m):
            late = np.clip(train + 1 - count.get_value(), 0, 1)  # each new pair slides in from the sides
            show = (index < each * crowd.get_value()) & (late < 1)
            for swarm, s, sign in zip(m, shape, (-1, 1)):
                x = sign * (1.25 + 1.75 * train + 8 * late**2)
                pts = s * [1, width.get_value(), width.get_value()] + np.stack([x, 0 * x, 0 * x], 1)
                swarm.put(np.where(show[:, None], pts, AWAY))

        beams = Group(*(Swarm(np.zeros((most * each, 3)), c, 0.042, 0.1) for c in (RED, BLUE))).add_updater(put)
        self.add(beams)
        self.play(FadeIn(f), appear(beams), run_time=1.2)
        self.frame.add_ambient_rotation(1.2 * DEG)
        notes = [
            caption(w, 48, c).move_to([0, -3.35, 0])
            for w, c in (("protons per bunch", WHITE), ("number of bunches", GREEN), ("size of the spot", YELLOW))
        ]
        changes = (crowd.animate.set_value(1), count.animate(rate_func=linear).set_value(most), width.animate.set_value(0.38))
        for k, at in enumerate((3.6, 7.7, 10.4)):
            self.upto(0, at)
            fades = [FadeOut(VGroup(notes[k - 1], frames[k - 1]), time_span=(0, 0.3))] if k else []
            self.play(*fades, FadeIn(VGroup(notes[k], frames[k]), time_span=(0.3, 0.8)), changes[k], run_time=1.8)
        self.upto(1, -0.8)
        self.play(FadeOut(VGroup(notes[2], frames[2])), run_time=0.4)
        self.play(f.animate.shift(0.7 * DOWN), run_time=0.8)
        self.upto(1, 1.9)
        beams.clear_updaters()
        parts = pick()  # the formula has moved
        ways = (
            VGroup(
                *(Arrow(0.35 * DOWN, 0.35 * UP, buff=0, thickness=5).next_to(p, UP, buff=0.1) for p in (*parts[0], *parts[1])),
                *(Arrow(0.35 * UP, 0.35 * DOWN, buff=0, thickness=5).next_to(p, DOWN, buff=0.1) for p in parts[2]),
            )
            .set_color(GREEN)
            .fix_in_frame()
        )
        ways[2].set_y(ways[0].get_y())
        self.play(vanish(beams), run_time=0.5)
        self.play(LaggedStartMap(FadeIn, ways, lag_ratio=0.25), run_time=1.6)
        price = VGroup(
            *(
                VGroup(caption(w, 48, c), formula(e, 52)).arrange(DOWN, buff=0.35)
                for w, c, e in (
                    ("space charge", RED, R"\Delta Q \propto -{N \over \varepsilon}"),
                    ("wakes", YELLOW, R"V = -Z\,I"),
                    ("electron clouds", BLUE, R"1 \to 2 \to 4 \to 8 \dots"),
                )
            )
        )
        for p, x in zip(price, (-4.6, 0, 4.6)):
            p.move_to([x, -1.9, 0])
            p[0].set_y(-1.95)
            p[1].set_y(-3.0)
            p.fix_in_frame()
        for p, at in zip(price, (7.4, 8.5, 9.4)):
            self.upto(1, at)
            self.play(FadeIn(p, shift=0.2 * UP), run_time=0.6)
        self.done(1.8)
        self.fade_flat()

    def crossing(self):
        """Two trains that share a pipe. Bunches meet every half spacing, unless the beams cross at an angle."""
        self.say("x3")
        self.look(-10, 42, 7.8)
        self.glide(9, tilt=32, far=1.15)
        gap, speed, per = 2.3, 1.5, 60
        t = self.clock(speed)
        tilt = ValueTracker(0)
        rng = np.random.default_rng(5)
        k = np.repeat(np.arange(9) - 4, per)
        blob = rng.normal(0, 1, (2, 9 * per, 3)) * [0.2, 0.07, 0.07]

        def train(i, sign, color):
            def put(m):
                a = sign * tilt.get_value()
                s = blob[i][:, 0] + ((k + 4.5) * gap + t.get_value()) % (9 * gap) - 4.5 * gap
                y = blob[i][:, 1]
                m.put(
                    np.stack(
                        [sign * s * math.cos(a) - y * math.sin(a), sign * s * math.sin(a) + y * math.cos(a), blob[i][:, 2]], 1
                    )
                )

            return Swarm(np.zeros((9 * per, 3)), color, 0.045, 0.13).add_updater(put)

        flows = [train(0, 1, RED), train(1, -1, BLUE)]
        spots = VGroup(*(Circle(radius=0.36).move_to([i * gap / 2, 0, 0]) for i in range(-6, 7))).set_stroke(YELLOW, 3)
        self.add(*flows)
        self.play(appear(*flows), run_time=0.8)
        bar = VGroup(Line([-gap / 2, 0, 0], [gap / 2, 0, 0]), *(Line([x, -0.12, 0], [x, 0.12, 0]) for x in (-gap / 2, gap / 2)))
        bar.set_stroke(WHITE, 3).shift(1.0 * UP)
        dist = formula(R"25~\mathrm{ns} \times c = 7.5~\mathrm{m}", 54).move_to([0, 2.6, 0])
        self.upto(0, 3.2)
        self.play(FadeIn(bar), FadeIn(dist), run_time=0.7)
        self.upto(0, 5.8)
        self.play(ShowCreation(spots, lag_ratio=0.1), run_time=1.3)
        self.upto(0, 7.6)
        self.play(
            FadeOut(bar), tilt.animate.set_value(11 * DEG), *(FadeOut(c) for i, c in enumerate(spots) if i != 6), run_time=2.0
        )
        self.upto(1, -0.45)
        for m in flows:
            m.clear_updaters()
        self.fade_flat(0.45)

    def lens(self):
        """Protons of one beam are pushed outwards as they fly through a bunch of the other."""
        self.look(-32, 70, 7.0, [0.2, 0, 0.35])
        self.glide(6, turn=-28, far=1.3)
        rng = np.random.default_rng(3)
        crowd = Swarm(rng.normal(0, 1, (1300, 3)) * [0.55, 0.3, 0.3], BLUE, 0.04, 0.1)
        rays = 14
        a = TAU * np.arange(rays) / rays
        ring = np.stack([0 * a, np.cos(a), np.sin(a)], 1)
        go, seen = ValueTracker(-6.0), ValueTracker(0)

        def track(s):
            """Distance from the axis: straight in, and a smooth push outwards inside the bunch."""
            s = np.asarray(s, dtype=float)
            return 0.62 + 0.2 * 0.5 * (s + np.sqrt(s * s + 0.5))

        paths = VGroup(*(VMobject() for _ in range(rays)))

        def draw(m):
            s = np.linspace(-9, go.get_value() + 1e-3, 60)
            for line, d in zip(m, ring):
                line.set_points_as_corners(s[:, None] * RIGHT + track(s)[:, None] * d).set_stroke(RED, 3, 0.85 * seen.get_value())

        paths.add_updater(draw).apply_depth_test()
        tips = Swarm(ring, RED, 0.08, 0.2).add_updater(lambda m: m.put(go.get_value() * RIGHT + track(go.get_value()) * ring))
        self.add(crowd, paths, tips)
        self.play(appear(crowd, tips), seen.animate.set_value(1), run_time=0.6)
        other = pointer(R"\text{the other beam}", BLUE, lambda: np.array([0, 0, 1.55]), self.frame, 40)
        self.play(go.animate.set_value(6.5), FadeIn(other), run_time=2.6, rate_func=linear)
        shift = formula(
            R"\Delta Q = -{r_0\, N \over 4\pi\, \varepsilon\, \gamma}",
            62,
            **{"Q": YELLOW, "N": RED, R"\varepsilon": ORANGE, R"\gamma": GREEN},
        ).move_to([-4.3, 2.75, 0])
        self.upto(1, 4.2)
        self.play(FadeIn(shift), run_time=0.8)
        self.upto(2, 0.4)
        for m in (paths, tips):
            m.clear_updaters()
        self.fade_flat(0.45)

    def web(self):
        chart = TuneMap(ORIGIN, 7.0)
        spot = chart.to_point(*chart.quiet_spot())
        # The shift is largest in the middle of the beam and fades for wide swings, which spreads the tunes into a wedge
        rng = np.random.default_rng(5)
        jx, jy = rng.exponential(1.0, (2, 1500))
        spread = -0.62 * np.stack([1 / (1 + 0.7 * jx + 0.35 * jy), 1 / (1 + 0.35 * jx + 0.7 * jy)], 1)
        spread -= spread.mean(0)
        push = ValueTracker(0.1)
        cloud = GlowDots(np.zeros((1500, 3)), color=GREEN, radius=0.045)
        cloud.add_updater(lambda m: m.set_points(on_plane(spread * push.get_value(), spot)))
        self.play(FadeIn(chart), FadeIn(cloud), run_time=0.8)
        self.play(
            push.animate.set_value(0.75),
            self.frame.animate.set_height(3.0).move_to(spot + 0.9 * LEFT),
            run_time=self.left() - 0.4,
        )
        self.done(1.8)
        self.fade_flat()


class E31_Higgs(ExtScene):
    def construct(self):
        self.say("c3")
        self.look(-52, 70, 12.2, [0, 0, 0.85])
        self.frame.add_ambient_rotation(2.2 * DEG)
        rng = np.random.default_rng(21)
        shells = Group(*(tube(r, w, c, 0.045, 3) for r, w, c in ((1.15, 5.0, BLUE), (2.2, 6.4, GREEN), (3.2, 7.6, GREY_B))))
        a, b = Ball(0.15, RED, 0.5), Ball(0.15, BLUE, 0.5)
        near = ValueTracker(9.0)
        pair = Group(a, b)

        def come(m):
            m[0].put(near.get_value() * LEFT)
            m[1].put(near.get_value() * RIGHT)

        pair.add_updater(come)
        self.add(pair, shells)
        self.play(appear(pair, time_span=(0, 0.6)), FadeIn(shells), near.animate.set_value(0.1), run_time=2.3, rate_func=linear)
        self.remove(pair)

        # Charged particles curl in the field along the beam, the slow ones most
        def helix(k):
            bend, phi, climb, sign = rng.uniform(0.9, 6.0), rng.uniform(0, TAU), rng.normal(0, 0.75), rng.choice((-1, 1))
            s = np.linspace(0, min(6.5, 2.6 * bend), 500)  # enough for the tips to move smoothly
            y, z = (
                bend * (np.sin(phi + sign * s / bend) - math.sin(phi)) * sign,
                -bend * (np.cos(phi + sign * s / bend) - math.cos(phi)) * sign,
            )
            pts = np.stack([climb * s, y, z], 1)
            return pts[(np.hypot(y, z) < 3.2) & (np.abs(pts[:, 0]) < 3.8)]

        curves = [helix(k) for k in range(64)]
        colors = rng.choice((YELLOW, ORANGE, TEAL, BLUE_B, RED_B), 64)
        tracks = VGroup(*(VMobject().set_stroke(c, 2.5, 0.9) for c in colors))
        grow = ValueTracker(0)

        def draw(m):
            for line, pts in zip(m, curves):
                line.set_points_as_corners(pts[: max(2, int(grow.get_value() * len(pts)))])

        tracks.add_updater(draw)
        flash = Halo(np.zeros((1, 3)), color=WHITE, radius=0.01, opacity=0.9)
        rule = formula(R"E = mc^2", 80, E=P_COLOR, m=RED).move_to([-4.9, 2.9, 0])
        self.add(tracks, flash, shells)
        self.play(
            grow.animate.set_value(1),
            UpdateFromAlphaFunc(flash, lambda m, u: m.set_radius(2.4 * there_and_back(u) + 0.01)),
            FadeIn(rule, time_span=(0.6, 1.3)),
            run_time=2.2,
        )
        tracks.clear_updaters()
        self.upto(1, 0.3)
        # The decay into two photons: straight lines, as light has no charge to be bent
        way = normalize(np.array([0.35, 0.75, 0.6]))
        photons = VGroup(*(DashedLine(ORIGIN, s * 3.6 * way, dash_length=0.16).set_stroke(YELLOW, 7) for s in (1, -1)))
        name = VGroup(
            caption("Higgs boson", 60, YELLOW),
            formula(R"H \to \gamma\gamma, \quad 125~\mathrm{GeV}", 48),
            caption("2012", 48, GREY_A),
        ).arrange(DOWN, buff=0.28)
        name.move_to([4.7, 2.45, 0]).fix_in_frame()
        self.play(
            tracks.animate.set_stroke(opacity=0.22),
            ShowCreation(photons, lag_ratio=0),
            FadeIn(name, time_span=(0.5, 1.3)),
            run_time=1.5,
        )
        self.done(2.2)
        self.fade_flat(0.8)


class E32_Outro(ExtScene):
    def construct(self):
        self.recap()
        self.bucket()
        self.credits()

    def recap(self):
        cx = CernComplex()
        frame = self.frame
        start, end = cx.view(-1), cx.view(LHC, 1.05)
        end = (end[0] + 0.07 * end[1] * RIGHT, end[1])
        frame.reorient(-14, 56, 0, *start)
        frame.add_ambient_rotation(2 * DEG)
        self.say("o0")
        self.tour(cx, end, self.left(1) - 0.1, FadeIn(Group(cx.linac, bottle_on_map(cx)), time_span=(0, 0.6)))
        out = cx.rings[LHC].get_center()
        spots, names = Group(), VGroup()
        for name, p in cx.spots.items():
            spots.add(GlowDot(p, color=YELLOW, radius=0.03 * end[1]))
            q = p + 0.075 * end[1] * normalize(p - out) * [1.35, 1.6 if p[1] > out[1] else 1.2, 0]
            size = 40 + 0.4 * (p - out)[1]  # larger further away, so that they all look alike
            names.add(pointer(Rf"\text{{{name}}}", GREY_A, lambda q=q: q, frame, size * end[1] / 8))
        self.play(FadeIn(spots), FadeIn(names), run_time=0.7)
        words = VGroup(label("push", 66, E_COLOR), label("bend", 66, B_COLOR), label("focus", 66, GREEN)).arrange(RIGHT, buff=0.6)
        on_baseline((words[1], 0), (words[0], 1), (words[2], 0))
        words.move_to(3.0 * UP).set_backstroke(BLACK, 8).fix_in_frame()
        self.play(LaggedStartMap(FadeIn, words, lag_ratio=0.9), run_time=max(self.left() - 0.2, 2))
        self.done(1.5)
        self.leave_map()

    def bucket(self):
        """A cloud held together by its own errors."""
        s0, sx, sy = E18_Bucket.HIGH, 2.0, 1.3
        energy = lambda x, d: E18_Bucket.energy(E18_Bucket, x, d)
        height = lambda x, y: 1.6 * np.tanh(energy(x / sx, y / sy) / 1.1)
        rng = np.random.default_rng(4)
        x, d = rng.uniform(-2.2, 1.4, 6000), rng.uniform(-1.6, 1.6, 6000)
        depth = energy(x, d) / energy(PI - 2 * s0, 0)
        keep = (depth < 0.8) & (x > PI - 2 * s0)
        state = [np.stack([x[keep], d[keep]], 1)[:2600]]
        depth = depth[keep][:2600]
        land = Terrain(
            np.linspace(-6.6, 6.0, 121),
            np.linspace(-3.0, 3.0, 61),
            height,
            low="#0f2e45",
            high=TEAL_D,
            z_range=(-0.1, 1.6),
            ribs=(21, 11),
        )

        def where():
            px, py = sx * state[0][:, 0], sy * state[0][:, 1]
            return np.stack([px, py, height(px, py) + 0.05], 1)

        def step(m, dt):
            x, d = state[0].T.copy()
            h = 1.3 * dt / 3
            for _ in range(3 if h > 0 else 0):
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
                x += h * d
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
            state[0] = np.stack([x, d], 1)
            m.put(where())

        cloud = Swarm(where(), RED, 0.036, 0.06).tint(blend(YELLOW, RED, depth / 0.8)).add_updater(step)
        self.look(-30, 42, 10.4, [-0.3, 0, 0.1])
        self.frame.add_ambient_rotation(1.6 * DEG)
        self.say("o1")
        self.add(land, cloud)
        self.play(FadeIn(land), appear(cloud), run_time=1.6)
        self.upto(1, -0.8)
        quote = VGroup(
            caption("Don't demand perfection.", 54), caption("Arrange the forces so the mistakes fix themselves.", 54, YELLOW)
        )
        quote.arrange(DOWN, buff=0.28).move_to([0, -3.05, 0]).fix_in_frame()
        self.play(self.frame.animate.set_height(8.8).move_to([-0.3, -0.75, -0.55]), run_time=1.0)
        self.upto(1, 0.3)
        self.play(FadeIn(quote[0]), run_time=1.0)
        self.upto(1, 3.0)
        self.play(FadeIn(quote[1]), run_time=1.2)
        self.done(3.0)
        cloud.clear_updaters()
        self.fade_flat(1.2)

    def credits(self):
        lines = VGroup(
            label("Animated with ManimGL", 46),
            label(
                "Journey and shape of the accelerators after CERN's film ``From Linac to the LHC'' (2014), Linac4 and LHC dipole after CERN's drawings",
                36,
                GREY_A,
            ),
            label(
                "Physics: CERN AXEL lectures, R. Steerenberg (2023); CERN, JACoW, arXiv and accelerator school papers", 36, GREY_A
            ),
            label("Original score synthesised in Python, narration by Kokoro TTS", 36, GREY_A),
            label("Inspired by Grant Sanderson's 3Blue1Brown work", 36, GREY_A),
        ).arrange(DOWN, buff=0.38)
        self.play(FadeIn(lines, lag_ratio=0.1), run_time=1)
        self.wait(6)
        self.play(FadeOut(lines), run_time=1)
        self.wait(0.3)
