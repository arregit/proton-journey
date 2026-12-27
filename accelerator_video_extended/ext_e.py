"""Part 5: the PS. Kickers and septa, matching, islands, and the race that flips at transition."""

from kit3d import *
from long_c import L13_Transfer
from scenes_a import S04_Speed


class E14_Transfer(ExtScene, L13_Transfer):
    def construct(self):
        self.say("v0")
        self.map_stop(1, "Proton Synchrotron", ("628 m around", R"2 GeV $\to$ 26 GeV"), run_time=3.4)
        self.done(1.2)
        self.leave_map()
        self.kick()
        self.lever()
        self.landing()
        self.islands()

    def kick(self):
        """A train of bunches in 3D. The kicker fires in the gap, and the next bunches clear the wall."""
        self.look(-52, 70, 10.2, 0.7 * UP)
        start, whole = self.time, DURATIONS["v1"]["duration"]

        def circle(frame):
            """From a low view along the beam to a high one across it, which shows the two paths part."""
            a = smooth(clip((self.time - start) / whole, 0, 1))
            frame.set_euler_angles(theta=interpolate(-52, -4, a) * DEG, phi=interpolate(70, 46, a) * DEG)
            frame.set_height(interpolate(10.2, 8.0, a))

        self.frame.add_updater(circle)
        xk, x0, x1, rise = -3.9, 1.0, 4.0, 1.0
        slope = rise / (x0 - xk)
        x = np.concatenate([[-10, xk], np.linspace(x0, x1, 30), [12]])
        bend = np.clip(x - x0, 0, x1 - x0)
        y = np.where(x < xk, 0, slope * (x - xk)) + 0.09 * bend**2
        y[-1] = y[-2] + (y[-2] - y[-3]) / (x[-2] - x[-3]) * (x[-1] - x[-2])
        along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])

        plates = Group(*(block([1.5, 1.3, 0.22], YELLOW_E, [xk, 0, s * 0.62], 0.55) for s in (-1, 1)))
        field = VGroup(
            *(
                Arrow(ORIGIN, 0.85 * UP, buff=0, thickness=2.5)
                .set_color(YELLOW)
                .rotate(PI / 2, RIGHT, about_point=ORIGIN)
                .move_to([xk + dx, dy, 0])
                for dx in (-0.5, 0, 0.5)
                for dy in (-0.35, 0.35)
            )
        )
        wall = block([x1 - x0, 0.05, 1.1], GREY_A, [(x0 + x1) / 2, 0.62, 0])
        septum = Group(*(block([x1 - x0, 1.9, 0.22], SOUTH, [(x0 + x1) / 2, 1.6, s * 0.62], 0.75) for s in (-1, 1)))
        names = VGroup(
            pointer(R"\text{kicker}", YELLOW, lambda: np.array([xk, -0.7, -0.95]), self.frame, 38),
            pointer(R"\text{septum}", BLUE, lambda: np.array([2.5, 2.7, 1.1]), self.frame, 42),
            pointer(R"\text{thin wall}", GREY_A, lambda: np.array([3.2, -1.1, -0.6]), self.frame, 40),
        )
        hint = Line([3.1, -0.8, -0.5], [2.6, 0.58, -0.1]).set_stroke(GREY_A, 2)

        speed, spacing, n, gap, size = 2.7, 1.5, 9, 3.2, 100
        length = n * spacing + gap
        t = self.clock(speed)
        rng = np.random.default_rng(1)
        blob = rng.normal(0, 1, (size, 3)) * [0.17, 0.07, 0.07]
        fired = {"s": None}
        heading = np.arctan2(np.gradient(y), np.gradient(x))

        def update(m):
            s, pts = t.get_value(), []
            for rep in range(3):
                for i in range(n):
                    d = (s - i * spacing - rep * length) % (3 * length)  # distance from the left edge
                    entered = s - d
                    if fired["s"] is not None and entered + 6.1 > fired["s"]:
                        if entered > fired["s"] + length - gap - 1:
                            pts.append(np.tile(AWAY, (size, 1)))
                            continue
                        a = np.interp(d, along, heading)
                        c, k = math.cos(a), math.sin(a)
                        pts.append(
                            np.stack(
                                [
                                    np.interp(d, along, x) + c * blob[:, 0] - k * blob[:, 1],
                                    np.interp(d, along, y) + k * blob[:, 0] + c * blob[:, 1],
                                    blob[:, 2],
                                ],
                                1,
                            )
                        )
                    else:
                        pts.append(blob + [d - 10, 0, 0])
            m.put(np.concatenate(pts))

        train = Swarm(np.zeros((3 * n * size, 3)), RED, 0.045, 0.12).add_updater(update)

        self.say("v1")
        # Start so that a gap reaches the kicker just before the third beat
        t.set_value((6.1 - 0.5 * gap - speed * (self.left(2) - 1.3)) % length + 3 * length)
        self.add(plates[0], wall, septum[0], train, septum[1], plates[1])
        self.play(FadeIn(Group(plates, wall, septum)), appear(train), run_time=1.0)
        self.upto(1)
        self.play(FadeIn(names[0]), run_time=0.7)
        axes = Axes((0, 1, 1), (0, 1.25, 1), width=5.2, height=1.15, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        axes.move_to([-4.0, 2.4, 0])
        ax_lab = label("kicker field", 36, YELLOW).next_to(axes, UP, buff=0.1).align_to(axes, LEFT)
        u = np.linspace(0, 1, 600)
        lumps = sum(
            np.exp(-(((u - c) / 0.009) ** 2))
            for c in (*(0.03 + 0.051 * k for k in range(9)), *(0.57 + 0.051 * k for k in range(9)))
        )
        bunches = polyline([axes.c2p(a, 0.8 * b) for a, b in zip(u, lumps)], RED, 2.5)
        off = polyline([axes.c2p(0, 0), axes.c2p(0.5, 0)], YELLOW, 5)
        on = polyline([axes.c2p(0.5, 0), axes.c2p(0.52, 1.05), axes.c2p(1, 1.05)], YELLOW, 5)
        b_lab = label("bunches", 36, RED).next_to(axes, UP, buff=0.1).align_to(axes, RIGHT)
        for part in (axes, ax_lab, b_lab, bunches, off, on):
            part.fix_in_frame()
        first = bunches.copy().pointwise_become_partial(bunches, 0, 0.5).fix_in_frame()
        second = bunches.copy().pointwise_become_partial(bunches, 0.5, 1).fix_in_frame()
        self.play(ShowCreation(axes), FadeIn(ax_lab), FadeIn(b_lab), run_time=0.7)
        self.play(ShowCreation(off), ShowCreation(first), run_time=max(self.left(2) - 1.3, 1), rate_func=linear)
        fired["s"] = t.get_value()
        self.add(field, train, septum[1], plates[1])
        self.play(FadeIn(field), ShowCreation(on, time_span=(0, 0.35)), run_time=0.9)
        self.play(ShowCreation(second), run_time=2.6, rate_func=linear)
        self.play(FadeIn(names[2]), ShowCreation(hint), run_time=0.8)
        self.play(FadeIn(names[1]), run_time=0.8)
        self.done(1.3)
        self.fade_flat()

    def lever(self):
        """The kicked orbit in a lattice with a 90 degree cell: x = kick * sqrt(b0 b) * sin(phase)."""
        s, beta, phase, _, _ = fodo(2, 100, strength=math.sqrt(2))
        x_of = lambda u: -5.6 + 2.8 * u
        y0, size = -1.15, 0.5
        x = size * np.sqrt(beta[0] * beta) * np.sin(phase)
        axis = Line([-6.4, y0, 0], [6.4, y0, 0]).set_stroke(GREY_C, 1.5)
        lenses = VGroup(*(get_lens(4.0, k % 2 == 0, 0.26).move_to([x_of(k), y0, 0]) for k in range(5))).set_opacity(0.3)
        path = polyline(np.stack([x_of(s), y0 + x, 0 * s], 1), RED, 5)
        kicker = Rectangle(0.42, 0.9).move_to([x_of(0), y0, 0]).set_fill(YELLOW, 0.45).set_stroke(YELLOW, 2)
        k_lab = label("kicker", 40, YELLOW).move_to([x_of(0) + 0.15, y0 - 2.35, 0])
        self.say("v3")
        self.play(ShowCreation(axis), FadeIn(lenses, lag_ratio=0.1), FadeIn(kicker), FadeIn(k_lab), run_time=1.0)
        self.upto(0, 2.9)
        start = [x_of(0), y0, 0]
        arc = Arc(0, math.atan(size / 2.8), radius=1.9, arc_center=start).set_stroke(YELLOW, 4)
        angle = Tex(R"\theta", font_size=54).set_color(YELLOW).move_to([x_of(0) + 2.2, y0 + 0.16, 0])
        go = polyline(path.get_points()[:1], RED, 5)
        at = ValueTracker(0)
        go.add_updater(lambda m: m.pointwise_become_partial(path, 0, at.get_value()))
        dot = GlowDot(color=RED, radius=0.45).add_updater(lambda m: m.move_to(go.get_end()))
        self.add(go, dot)
        self.play(at.animate.set_value(0.13), FadeIn(dot), run_time=1.0, rate_func=linear)
        self.play(ShowCreation(arc), Write(angle), run_time=0.8)
        self.play(at.animate.set_value(1), run_time=max(self.left(1) - 0.2, 1.5), rate_func=linear)
        self.upto(1)

        eq = (
            Tex(
                R"x = \theta \sqrt{\beta_k\, \beta_s}\, \sin \Delta\mu",
                font_size=80,
                t2c={"x": RED, R"\theta": YELLOW, R"\beta_k": TEAL_B, R"\beta_s": TEAL_B, R"\Delta\mu": GREEN},
            )
            .to_edge(UP, buff=0.4)
            .shift(1.6 * LEFT)
        )
        root, sine = eq[R"\sqrt{\beta_k\, \beta_s}"][0], eq[R"\sin \Delta\mu"][0]
        boxes = VGroup(
            SurroundingRectangle(root, buff=0.12).set_stroke(TEAL_B, 3),
            SurroundingRectangle(sine, buff=0.14).set_stroke(GREEN, 3),
        )
        self.play(FadeOut(dot), Write(eq[:3]), run_time=1.6)
        self.upto(1, 3.0)
        rims = VGroup(*(polyline(np.stack([x_of(s), y0 + q * 0.94 * np.sqrt(beta), 0 * s], 1), TEAL_B, 3) for q in (1, -1)))
        self.play(ShowCreation(boxes[0]), Write(root), ShowCreation(rims, lag_ratio=0), run_time=1.4)
        self.upto(1, 5.6)
        dial = VGroup(Circle(radius=0.62).set_stroke(GREEN, 3)).move_to([5.6, 2.75, 0])
        at_s = ValueTracker(0.0)

        def mu():
            return float(np.interp(at_s.get_value(), s, phase))

        hand = Line().add_updater(
            lambda m: m.set_points_as_corners(
                [dial.get_center(), dial.get_center() + 0.62 * rotate_vector(RIGHT, mu())]
            ).set_stroke(WHITE, 5)
        )
        name = Tex(R"\Delta\mu", font_size=48).set_color(GREEN).next_to(dial, LEFT, buff=0.25)
        self.play(ReplacementTransform(boxes[0], boxes[1]), Write(sine), FadeIn(dial), FadeIn(hand), FadeIn(name), run_time=1.2)

        # Slide the septum along, and see how far off the kicked beam is
        def height():
            return float(np.interp(at_s.get_value(), s, x))

        blade = VMobject().add_updater(
            lambda m: m.set_points_as_corners(
                [[x_of(at_s.get_value()) - 0.3, y0 + height() - 0.22, 0], [x_of(at_s.get_value()) + 0.3, y0 + height() - 0.22, 0]]
            ).set_stroke(BLUE, 8)
        )
        reach = Line().add_updater(
            lambda m: m.set_points_as_corners(
                [[x_of(at_s.get_value()), y0, 0], [x_of(at_s.get_value()), y0 + height(), 0]]
            ).set_stroke(YELLOW, 4)
        )
        sept = label("septum", 40, BLUE).set_backstroke(BLACK, 8)
        sept.add_updater(lambda m: m.move_to([x_of(at_s.get_value()), y0 - 0.4, 0]))
        self.upto(2)
        at_s.set_value(0.35)
        self.play(FadeOut(VGroup(arc, angle)), FadeIn(blade), FadeIn(reach), FadeIn(sept), run_time=0.8)
        self.upto(2, 3.2)
        self.play(at_s.animate.set_value(2), run_time=2.4)
        one = Tex(R"= 1", font_size=80).set_color(GREEN).next_to(eq, RIGHT, buff=0.25)
        quarter = Tex(R"90^\circ", font_size=48).set_color(GREEN).next_to(dial, DOWN, buff=0.18)
        self.play(FadeIn(quarter), FadeIn(one), run_time=0.7)
        self.upto(2, 7.4)
        big = VGroup(
            *(
                Tex(R"\beta_{\max}", font_size=48).set_color(TEAL_B).move_to([x_of(k) + dx, y0 + 1.95, 0])
                for k, dx in ((0, 0.75), (2, -0.9))
            )
        )
        self.play(FadeOut(boxes[1]), FadeIn(big), root.animate.set_color(TEAL_B), run_time=0.9)
        self.done(1.6)
        for m in (blade, reach, sept, hand, go):
            m.clear_updaters()
        self.clear_all()

    def landing(self):
        """Arriving in the new ring's phase plane. On the left the cloud fits the ellipse, on the right it doesn't."""
        self.say("v2")
        places, n = (3.6 * LEFT + 0.1 * DOWN, 3.6 * RIGHT + 0.1 * DOWN), 2600
        fits = disc(n, 1.0, 7)
        planes = VGroup(*(VGroup(Line(2.6 * LEFT, 2.6 * RIGHT), Line(2.6 * DOWN, 2.6 * UP)).move_to(c) for c in places))
        rims = VGroup(*(Circle(radius=1.02).move_to(c).set_stroke(YELLOW, 2, 0.7) for c in places))
        heads = VGroup(
            label("shape fits", 46, GREEN).move_to([-3.6, 3.2, 0]), label("shape doesn't", 46, RED).move_to([3.6, 3.2, 0])
        )
        on_baseline((heads[0], 2), (heads[1], 2))
        t, rate, start = ValueTracker(0), ValueTracker(1.6), ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(rate.get_value() * dt))

        def cloud(shape, since, c):
            """Every proton circles the middle, the outer ones slightly slower."""
            turn = lambda: (t.get_value() - since()) * (1 - 0.055 * (shape**2).sum(1))
            dots = GlowDots(np.zeros((n, 3)), color=RED, radius=0.065)
            return dots.add_updater(lambda m: m.set_points(on_plane(rot(shape, turn()), c)))

        good = cloud(fits, lambda: 0, places[0])
        bad = cloud(fits * [1.9, 1 / 1.9], start.get_value, places[1])
        self.play(ShowCreation(planes.set_stroke(DIM, 1.5)), FadeIn(rims[0]), run_time=1)
        self.upto(0, 2.4)
        self.add(t)
        self.play(FadeIn(good), Write(heads[0]), run_time=1)
        self.upto(1)
        start.set_value(t.get_value())
        self.play(FadeIn(bad), FadeIn(rims[1]), Write(heads[1]), run_time=1)
        self.upto(1, 2.6)
        self.play(rate.animate.set_value(6), run_time=1.5)
        self.upto(1, 9.3)
        wide = Circle(radius=1.92).move_to(places[1]).set_stroke(ORANGE, 4)
        grown = label(R"bigger $\varepsilon$", 48, ORANGE).move_to([3.6, -3.2, 0])
        self.play(ShowCreation(wide), FadeIn(grown), run_time=1.2)
        self.done(1.0)
        self.clear_all()

    def islands(self):
        """Splitting a beam near a fourth-order resonance, from a real turn-by-turn map (the Henon map).

        Each lap is a kick p -> p + x^2 - 3 x^3 followed by a turn by the tune. Slowly moving the tune
        through a quarter traps protons in four islands. Only every fourth lap is drawn.
        """
        rng = np.random.default_rng(1)
        n, laps = 2600, 8000
        x, p = rng.normal(0, 0.056, (2, n))
        history = []
        for lap in range(laps):
            nu = TAU * (0.253 - 0.0088 * lap / laps)
            q = p + x * x - 3 * x**3
            x, p = np.cos(nu) * x + np.sin(nu) * q, -np.sin(nu) * x + np.cos(nu) * q
            if lap % 16 == 0:
                history.append(np.stack([x, p], 1))
        history = np.array(history)
        last = history[-1]
        kept = np.hypot(*last.T) < 0.4
        history, last = 6.6 * rot(history[:, kept].reshape(-1, 2), -PI / 4).reshape(len(history), -1, 2), last[kept]
        end = history[-1]
        island = np.where(np.hypot(*end.T) < 0.75, 4, np.round(np.arctan2(end[:, 1], end[:, 0]) / (PI / 2)).astype(int) % 4)
        colors = [YELLOW, ORANGE, TEAL, PURPLE_B, RED]

        # How much bigger the next ring is
        self.say("v4")
        c, unit = np.array([0, 0.6, 0]), 2.75 / 11
        route, middle = Route(SPS), ring_track(SPS).points[:-1].mean(0)
        shrink = lambda points: (points - middle) * [unit, unit, 0] + c
        big = polyline(shrink(route.ring.points), BLUE, 4)
        small = polyline(shrink(ring_track(PS).points), PURPLE_B, 4)
        line = polyline(shrink(route.lead.points), GREY_B, 3)
        one = small.copy().set_stroke(RED, 9)
        l_ps, l_sps = label("PS", 44, PURPLE_B).next_to(small, RIGHT, buff=0.25), label("SPS", 44, BLUE).move_to(c + 0.5 * UP)
        times = Tex(R"11 \times", font_size=60).next_to(l_sps, LEFT, buff=0.3)
        VGroup(times, l_sps).set_x(0)
        part = route.ring.length / 11
        pieces = VGroup(
            *(polyline(shrink(route.at(np.linspace(k + 0.07, k + 0.93, 40) * part)), RED, 10) for k in range(5)),
        )
        self.upto(0, 1.4)
        self.play(ShowCreation(small), FadeIn(l_ps), run_time=0.7)
        self.play(ShowCreation(line, time_span=(0, 0.4)), ShowCreation(big, time_span=(0.2, 1)), FadeIn(l_sps), run_time=1.0)
        self.play(Write(times), run_time=0.7)
        self.play(FadeIn(one), run_time=0.4)
        for piece in pieces:
            self.play(ShowCreation(piece), run_time=0.6, rate_func=linear)
        self.upto(1, -0.45)
        self.clear_all(0.45)

        # The beam as a rope along the ring: across it, position and angle; along it, distance
        length = ValueTracker(9.0)
        along = rng.uniform(-0.5, 0.5, kept.sum())
        t, twist, spin, push = (ValueTracker(v) for v in (0, 1, 0, 0))
        gone = np.full(len(along), np.nan)  # the moment each proton left over the wall
        kick_at, spin_at = np.zeros((2, len(along)))

        def where():
            k = min(t.get_value(), 1) * (len(history) - 1)
            i = min(int(k), len(history) - 2)
            q = history[i] + (k - i) * (history[i + 1] - history[i])
            out = ~np.isnan(gone)
            q = rot(q, -(np.where(out, spin_at, spin.get_value()) + twist.get_value() * along) * PI / 2)
            y, z = q[:, 0] + push.get_value(), q[:, 1]
            y[out] = q[out, 0] + kick_at[out] + 9.0 * (clock.get_value() - gone[out]) ** 1.3
            return np.stack([along * length.get_value(), y, z], 1)

        clock = self.clock()
        tint = np.array([color_to_rgb(c) for c in colors])[island]
        fade = ValueTracker(0)
        plain = np.tile(color_to_rgb(RED), (len(along), 1))
        self.look(38, 72, 7.6, 0.6 * RIGHT)
        rope = Swarm(where(), RED, 0.038, 0.09)
        rope.add_updater(lambda m: m.put(where()).tint(plain + fade.get_value() * (tint - plain)))
        q_lab = formula("Q =", 64, Q=YELLOW).move_to([3.4, 3.1, 0])
        q_num = DecimalNumber(6.253, num_decimal_places=3, font_size=64).fix_in_frame()
        q_num.add_updater(lambda m: m.set_value(6.253 - 0.0088 * t.get_value()).next_to(q_lab, RIGHT, buff=0.2))
        self.add(rope)
        self.play(appear(rope), FadeIn(q_lab), FadeIn(q_num), run_time=0.8)
        self.upto(1, 1.5)
        self.play(t.animate.set_value(1), fade.animate.set_value(1), run_time=max(self.left(2) - 1.0, 4), rate_func=linear)
        self.play(FadeOut(VGroup(q_lab, q_num)), run_time=0.4)

        # Look along the beam, and push it over the wall one island at a time
        self.upto(2, -0.4)
        edge = 2.2
        wall = block([1.0, 0.08, 3.4], GREY_A, [0, edge, 0])
        self.play(
            self.frame.animate.reorient(90, 90, 0, 0.5 * UP, 7.6),
            twist.animate.set_value(0),
            length.animate.set_value(1.2),
            FadeIn(wall),
            run_time=1.6,
        )
        w_lab = caption("wall", 38, GREY_A).move_to([1.7, -2.2, 0])
        lap_lab = caption("lap", 60).move_to([-5.2, 2.9, 0])
        num = Integer(1, font_size=66).set_color(YELLOW).fix_in_frame().next_to(lap_lab, RIGHT, buff=0.25)
        self.play(FadeIn(w_lab), FadeIn(lap_lab), FadeIn(num), run_time=0.4)
        order = [0, 3, 2, 1, 4]
        T = max((self.left() + 0.2) / 5, 1.0)
        for lap, which in enumerate(order):
            num.set_value(lap + 1)
            reach = 1.05 if which < 4 else 3.0
            self.play(push.animate.set_value(reach), run_time=0.42 * T)
            mine = island == which
            kick_at[mine], spin_at[mine] = reach, spin.get_value()
            gone[mine] = clock.get_value()
            moves = [push.animate.set_value(0)]
            if lap < 3:
                moves.append(spin.animate.set_value(lap + 1))
            self.play(*moves, run_time=0.58 * T)
        self.done(1.0)
        rope.clear_updaters()
        self.fade_flat()


class E15_Speed(ExtScene, S04_Speed):
    def construct(self):
        self.add = self.add_softly
        super().construct()


class E16_Transition(ExtScene):
    def construct(self):
        self.race()
        self.slip()

    def race(self):
        """Two protons on one ring of magnets. The one with extra momentum runs wide."""
        R, theta, periods = 2.55, -14, 8
        side = rotate_vector(RIGHT, theta * DEG)
        self.look(theta, 50, 7.4, 2.2 * side)
        err, lap, ratio = ValueTracker(0), ValueTracker(0), ValueTracker(1.12)

        def orbit(a, d):
            r = R + d * (1 + 0.38 * np.cos(periods * a))
            return np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1)

        a = np.linspace(0, TAU, 300)
        magnets = Group(
            *(
                sector_block(R - 0.55, R + 0.95, TAU * (k + 0.2) / periods, TAU * (k + 0.8) / periods, -0.5, -0.3)
                for k in range(periods)
            )
        )
        ideal = polyline(orbit(a, 0), WHITE, 3)
        wide = VMobject().set_stroke(YELLOW, 4).add_updater(lambda m: m.set_points_as_corners(orbit(a, err.get_value())))
        line = block([1.7, 0.09, 0.05], GREEN, [R + 0.2, 0, -0.04])
        balls = Group(Ball(0.12, WHITE), Ball(0.12, YELLOW))

        def run(m):
            for ball, pace, d in zip(m, (1, ratio.get_value()), (0, err.get_value())):
                ball.put(orbit(np.array(-TAU * min(pace * lap.get_value(), 1)), d) + 0.06 * OUT)

        balls.add_updater(run)
        key = VGroup(formula("p", 54), formula(R"p + \Delta p", 54, YELLOW)).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        key.move_to([5.0, 2.8, 0]).fix_in_frame()
        plus, minus = caption("faster", 48, GREEN), caption("longer path", 48, RED)
        VGroup(plus, minus).arrange(DOWN, buff=0.4).move_to([4.9, 0.6, 0]).fix_in_frame()

        self.say("t1")
        self.play(FadeIn(magnets), ShowCreation(ideal), FadeIn(line), run_time=1.2)
        self.play(appear(balls), FadeIn(key), run_time=0.7)
        self.upto(0, 6.3)
        self.play(Write(plus), run_time=0.7)
        self.upto(0, 8.0)
        self.add(wide, balls)
        self.play(FadeIn(wide, time_span=(0, 0.4)), err.animate.set_value(0.5), Write(minus), run_time=1.5)

        def go(words, color, k, big, small, until):
            lap.set_value(0)  # both are at the line, before the first lap and after the last one
            ratio.set_value(k)
            verdict = (
                VGroup(*(caption(w, 50, color) for w in words)).arrange(DOWN, buff=0.25).move_to([4.9, -2.1, 0]).fix_in_frame()
            )
            self.play(FadeIn(verdict), plus.animate.set_height(big), minus.animate.set_height(small), run_time=0.6)
            self.play(lap.animate.set_value(1 / max(k, 1)), run_time=max(self.left(until) - 1.4, 2.6), rate_func=linear)
            first = GlowDot(orbit(np.array(0.0), 0.5 if k > 1 else 0), color=YELLOW if k > 1 else WHITE, radius=0.3)
            self.play(
                first.animate.set_radius(1.5).set_opacity(0), lap.animate(rate_func=linear).set_value(1 / min(k, 1)), run_time=0.6
            )
            return verdict

        self.upto(1)
        was = go(("low energy:", "home early"), YELLOW, 1.12, 0.62, 0.3, 2)
        self.upto(2)
        self.play(FadeOut(was), run_time=0.2)
        go(("high energy:", "home late"), ORANGE, 0.88, 0.2, 0.68, None)
        self.done(1.3)
        for m in (balls, wide):
            m.clear_updaters()
        self.fade_flat()

    def slip(self):
        eq = Tex(
            R"{\Delta f \over f} = \eta\, {\Delta p \over p}", font_size=78, t2c={R"\eta": YELLOW, R"\Delta p": ORANGE}
        ).move_to([-3.6, 2.75, 0])
        eta = Tex(
            R"\eta = {1 \over \gamma^2} - \alpha", font_size=78, t2c={R"\eta": YELLOW, R"\gamma": P_COLOR, R"\alpha": RED}
        ).move_to([3.3, 2.75, 0])
        one, alpha = eta[R"{1 \over \gamma^2}"][0], eta[R"\alpha"][0]
        self.say("t1b")
        self.play(Write(eq), run_time=1.8)
        self.upto(0, 5.0)
        self.play(FadeIn(eta[:2], 0.3 * RIGHT), run_time=0.8)
        gt = 6.08
        axes = Axes(
            (0, 12, 1), (0, 0.115, 0.05), width=11.6, height=3.7, axis_config={"include_ticks": False, "stroke_color": GREY_A}
        )
        axes.move_to([0, -1.05, 0])

        def spot(g, v):
            return axes.c2p(g - 3, v)

        g_lab = VGroup(label("energy", 38, P_COLOR), Tex(R"\gamma", font_size=48).set_color(P_COLOR)).arrange(RIGHT, buff=0.2)
        g_lab.next_to(axes.x_axis.get_right(), DOWN, buff=0.18).shift(0.9 * LEFT)
        fall = polyline([spot(g, 1 / g**2) for g in np.linspace(3.05, 15, 240)], P_COLOR, 5)
        flat = Line(spot(3, 1 / gt**2), spot(15, 1 / gt**2)).set_stroke(RED, 5)
        self.upto(1)
        self.play(Write(eta[2:-1]), ShowCreation(axes), FadeIn(g_lab), run_time=1.0)
        speed = label("extra speed", 42, P_COLOR).move_to(spot(5.3, 0.088))
        self.play(ShowCreation(fall), FadeIn(speed), run_time=1.6)
        self.upto(1, 4.3)
        path = label("longer path", 42, RED).move_to(spot(13.2, 0.037))
        self.play(Write(alpha), ShowCreation(flat), FadeIn(path), run_time=1.3)

        self.upto(2)
        at = ValueTracker(3.05)
        bar = Line().add_updater(
            lambda m: m.set_points_as_corners(
                [spot(at.get_value(), 1 / gt**2), spot(at.get_value(), 1 / at.get_value() ** 2)]
            ).set_stroke(YELLOW, 8)
        )
        rider = GlowDot(color=WHITE, radius=0.35).add_updater(lambda m: m.move_to(spot(at.get_value(), 1 / at.get_value() ** 2)))
        e_lab = Tex(R"\eta", font_size=54).set_color(YELLOW).set_backstroke(BLACK, 8)
        e_lab.add_updater(lambda m: m.move_to(spot(at.get_value() - 0.28, 0.5 / at.get_value() ** 2 + 0.5 / gt**2)))
        self.add(bar, rider, e_lab)
        self.play(FadeIn(bar), FadeIn(rider), FadeIn(e_lab), one.animate.set_color(P_COLOR), run_time=0.6)
        self.play(
            at.animate.set_value(gt),
            FadeOut(e_lab, time_span=(1.0, 2.0)),
            one.animate.set_opacity(0.45),
            run_time=max(self.left(3) - 2.8, 3.4),
        )
        cross = spot(gt, 1 / gt**2)
        name = label("transition", 60, YELLOW).set_backstroke(BLACK, 8).move_to(cross + 1.5 * UP + 1.7 * RIGHT)
        zero = Tex(R"\eta = 0", font_size=54, t2c={R"\eta": YELLOW}).next_to(name, RIGHT, buff=0.5)
        arrow = Arrow(name.get_bottom() + 0.6 * LEFT, cross, buff=0.12).set_color(YELLOW)
        self.play(Write(name), GrowArrow(arrow), FadeIn(zero), run_time=1.2)
        self.upto(3)
        value = Tex(R"\gamma_t \approx 6", font_size=54, t2c={R"\gamma_t": P_COLOR}).next_to(spot(gt, 0), DOWN, buff=0.15)
        drop = DashedLine(cross, spot(gt, 0)).set_stroke(GREY_A, 2)
        ps = label("PS", 44, PURPLE_B).next_to(value, LEFT, buff=0.35)
        self.play(ShowCreation(drop), FadeIn(value), FadeIn(ps), run_time=0.9)
        self.play(at.animate.set_value(14.6), run_time=max(self.left() - 0.2, 2), rate_func=linear)
        self.done(1.3)
        for m in (bar, rider):
            m.clear_updaters()
        self.clear_all()


class E17_AboveTransition(ExtScene):
    """The ring with its cavity, and the voltage each proton finds there. Arriving late is now the safe side."""

    def construct(self):
        R, theta, stable = 2.45, -14, 150 * DEG
        pace = 2.284  # seconds per lap, chosen so that the arrivals meet their words
        self.look(theta, 50, 8.4, 3.35 * rotate_vector(RIGHT, theta * DEG) + 0.55 * IN)
        lap = ValueTracker(0)

        def place(laps, d):
            """Where a proton is some laps after the cavity, on an orbit d wider than the ideal one."""
            a = PI / 2 - TAU * np.asarray(laps)
            r = R + d * (1 + 0.38 * np.cos(8 * a))
            return np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1)

        def orbit(d, color):
            return polyline(place(np.linspace(0, 1, 300), d), color, 3)

        magnets = Group(
            *(sector_block(R - 0.55, R + 0.95, TAU * (k + 0.2) / 8, TAU * (k + 0.8) / 8, -0.5, -0.3) for k in range(8))
        )
        cavity = tube(0.72, 0.5, YELLOW, 0.2, 2).shift(R * UP)
        cav_lab = pointer(R"\text{cavity}", YELLOW, lambda: np.array([0, R + 0.2, 1.3]), self.frame, 42)
        path = orbit(0, WHITE)
        ideal = Ball(0.12, WHITE).add_updater(lambda m: m.put(place(lap.get_value(), 0)))

        ax = Axes((0, TAU, PI), (-1.3, 1.3, 1), width=6.1, height=3.6, axis_config={"include_ticks": False})
        ax.set_stroke(GREY_A).move_to([3.75, -0.2, 0])
        wave = ax.get_graph(np.sin).set_stroke(E_COLOR, 5)
        labs = VGroup(
            label("arrival time", 38).next_to(ax.x_axis.get_right(), UP, buff=0.2).shift(0.9 * LEFT),
            label("voltage", 38, E_COLOR).next_to(ax.y_axis, UP, buff=0.15),
        )
        VGroup(ax, wave, labs).fix_in_frame()

        def slope(a, b, color):
            return ax.get_graph(np.sin, x_range=(a, b, 0.05)).set_stroke(color, 13, 0.8).fix_in_frame()

        def mark(phase, color, name, laps):
            """A phase on the wave. It flares up each time its proton arrives."""
            p = ax.c2p(phase, math.sin(phase))
            dot = GlowDot(p, color=color, radius=0.35).fix_in_frame()
            dot.add_updater(lambda m: m.set_radius(0.35 + 0.35 * math.exp(-7 * (laps() % 1))))
            stem = Line(ax.c2p(phase, 0), p).set_stroke(color, 5).fix_in_frame()
            return Group(stem, dot, caption(name, 40, color).next_to(p, UR, buff=0.12))

        def stray(color, d):
            """A proton with the wrong energy, at first right beside the ideal one."""
            d, lag = ValueTracker(d), ValueTracker(0)
            laps = lambda: lap.get_value() - lag.get_value()
            return Ball(0.12, color).add_updater(lambda m: m.put(place(laps(), d.get_value()))), d, lag, laps

        def part(ball, d, lag, color, sign):
            """Move it to an orbit of its own. The lap after the next arrival is then longer or shorter."""
            own = orbit(0.5 * sign, color)
            self.add(own, ball, cavity)
            rest = -lap.get_value() % 1 * pace  # until the next arrival
            self.play(
                ShowCreation(own, time_span=(0, 1.2)),
                d.animate(time_span=(0, 1.2)).set_value(0.5 * sign),
                lag.animate(time_span=(rest, rest + pace), rate_func=linear).set_value(0.07 * sign),
                run_time=rest + pace,
            )
            return own

        self.say("t2")
        self.play(FadeIn(magnets), ShowCreation(path), ShowCreation(ax), FadeIn(labs), run_time=1.3)
        self.add(cavity)
        self.play(ShowCreation(wave), FadeIn(cavity), FadeIn(cav_lab), run_time=1.6)
        above = caption("above transition", 44, ORANGE).move_to([-4.6, 3.35, 0])
        eta = formula(R"\eta < 0", 60, **{R"\eta": YELLOW}).next_to(above, RIGHT, buff=0.5).fix_in_frame()
        self.upto(0, 3.9)
        self.play(FadeIn(above), FadeIn(eta), run_time=0.8)
        self.upto(1, -0.3)
        lap.set_value(-1.8 / pace)
        lap.add_updater(lambda m, dt: m.increment_value(dt / pace))
        self.add(lap, ideal, cavity)
        self.play(appear(ideal), run_time=0.4)
        self.upto(1, 1.5)
        right = mark(stable, WHITE, "ideal", lap.get_value)
        self.play(FadeIn(right), run_time=0.5)
        self.done(1.0)

        self.say("t3")
        extra, d, lag, laps = stray(RED, 0.26)
        name = caption("extra energy", 44, RED).move_to([-5.0, -3.5, 0])
        self.upto(0, 0.6)
        self.add(extra, cavity)
        self.play(appear(extra), FadeIn(name), run_time=0.8)
        same = formula(R"v \approx c", 60, v=V_COLOR).move_to([-1.5, -3.5, 0])
        self.upto(0, 4.2)
        self.play(FadeIn(same), run_time=0.8)
        self.upto(1, 0.5)
        wide = part(extra, d, lag, RED, 1)
        late = mark(stable + 0.42, RED, "late", laps)
        self.play(FadeIn(late), run_time=0.6)
        small = caption("smaller push", 46, RED).move_to([3.75, -2.7, 0])
        self.upto(2, 2.2)
        self.play(FadeIn(small), run_time=0.8)
        fall = slope(PI / 2, PI, ORANGE)
        self.upto(2, 4.0)
        self.add(fall, wave, right, late)
        self.play(ShowCreation(fall), run_time=1.0)
        self.done(1.0)

        self.say("t4")
        self.play(vanish(extra), FadeOut(VGroup(wide, name, same, small)), run_time=0.5)
        little, d, lag, laps = stray(BLUE, -0.26)
        name = caption("too little energy", 44, BLUE).move_to([-4.6, -3.5, 0])
        self.add(little, cavity)
        self.play(appear(little), FadeIn(name), run_time=0.7)
        self.upto(0, 2.0)
        part(little, d, lag, BLUE, -1)
        early = mark(stable - 0.6, BLUE, "early", laps)
        self.play(FadeIn(early), run_time=0.5)
        self.upto(0, 5.8)
        self.play(FadeIn(caption("bigger push", 46, BLUE).move_to(small)), run_time=0.8)
        a, b, c = (m[1].get_center() for m in (early, right, late))
        back = VGroup(
            CurvedArrow(c + 0.3 * RIGHT + 0.15 * UP, b + 0.12 * UR, angle=1.2),
            CurvedArrow(a + 0.12 * UP, b + 0.2 * UP, angle=-1.2),
        )
        self.upto(1, 0.2)
        self.play(
            FadeOut(VGroup(right[2], late[2], early[2]), time_span=(0, 0.4)),
            ShowCreation(back.set_color(GREEN).fix_in_frame(), lag_ratio=0),
            run_time=1.0,
        )
        self.upto(1, 2.3)
        self.play(fall.animate(rate_func=there_and_back).set_stroke(width=26), run_time=1.0)
        rise = slope(0, PI / 2, BLUE)
        below = VGroup(
            formula(R"\eta > 0", 60, **{R"\eta": YELLOW}).move_to([1.75, 3.45, 0]),
            caption("below transition", 44, BLUE).move_to([1.75, 2.75, 0]),
        )
        self.upto(1, 3.7)
        self.add(rise, wave, *right[:2], *late[:2], *early[:2])
        self.play(
            ShowCreation(rise),
            FadeIn(below, time_span=(0.7, 1.2)),  # once the other caption has passed
            eta.animate.move_to([5.35, 3.45, 0]),
            above.animate.move_to([5.35, 2.75, 0]),
            run_time=1.2,
        )
        self.play(GrowArrow(Arrow([2.9, 3.45, 0], [4.2, 3.45, 0], buff=0).fix_in_frame()), run_time=0.6)
        self.done(1.6)
        self.fade_flat()
