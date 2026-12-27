"""Part 3: optics and lattice calculations. Lenses, tune, beta, emittance, matrices."""

from kit3d import *
from long_b import L09_PhaseSpace
from scenes_b import S07_Focus

SIDE_ON = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]])  # puts a flat drawing in the y-z plane, facing +x


class E08_Focus(ExtScene, S07_Focus):
    def drift(self):
        """A beam with nothing to hold it together spreads until it hits the pipe."""
        R, length, n = 1.0, 16.0, 1100
        rng = np.random.default_rng(2)
        slope, way = rng.rayleigh(0.075, n), rng.uniform(0, TAU, n)
        u, near = rng.uniform(0, length, n), rng.normal(0, 0.07, (n, 2))
        reach = 0.97 * R / slope
        pipe = tube(R, length, rings=11)
        beam = Swarm(np.zeros((n, 3)), RED, 0.04, 0.1)
        red, orange = color_to_rgb(RED), color_to_rgb(ORANGE)

        def step(m, dt):
            u[:] = (u + 3.4 * dt) % length
            stuck = u > reach
            along = np.minimum(u, reach)
            pts = np.stack(
                [
                    along - length / 2,
                    near[:, 0] * ~stuck + slope * along * np.cos(way),
                    near[:, 1] * ~stuck + slope * along * np.sin(way),
                ],
                1,
            )
            pts[u > reach + 1.2] = AWAY
            m.put(pts).tint(np.where(stuck[:, None], orange, red))

        beam.add_updater(step)
        self.look(-26, 72, 7.2)
        self.say("f1")
        self.add(beam, pipe)
        self.play(FadeIn(pipe), appear(beam), run_time=1.2)
        self.play(self.frame.animate.reorient(-16, 74), run_time=max(self.left(1) - 0.1, 1), rate_func=linear)
        need = caption("we need a lens", 60, YELLOW).to_edge(UP, buff=0.7)
        self.play(Write(need), run_time=0.9)
        self.done(1.2)
        self.fade_flat()

    def quadrupole(self):
        front = 0.86 * RIGHT
        magnet = quad_magnet(1.6, 0.95, 2.6, flip=True)
        lines = VGroup()
        for h in (0.28, 0.52, 0.76):
            t = np.linspace(-1, 1, 40) * math.acosh(1.75 / h)
            pts = np.stack([h * np.cosh(t), h * np.sinh(t), 0 * t], 1)
            pts = pts[np.abs(2 * pts[:, 0] * pts[:, 1]) < 0.95**2 * 0.97]
            for k in range(4):
                lines.add(VMobject().set_points_as_corners(pts).rotate(k * PI / 2, about_point=ORIGIN))
        lines.set_stroke(BLUE_B, 2.5, 0.8).apply_matrix(SIDE_ON).shift(front)
        letters = (
            VGroup(
                *(
                    label("NS"[(k + 1) % 2], 54)
                    .set_backstroke(BLACK, 6)
                    .move_to(1.75 * rotate_vector(RIGHT, PI / 4 + k * PI / 2))
                    for k in range(4)
                )
            )
            .apply_matrix(SIDE_ON)
            .shift(front)
        )

        self.look(34, 70, 7.0)
        self.say("f2")
        self.play(LaggedStartMap(FadeIn, magnet, lag_ratio=0.2), run_time=1.6)
        self.play(self.frame.animate.reorient(90, 90, 0, [0, 2.7, 0], 7.4), run_time=2.0)
        self.play(ShowCreation(lines, lag_ratio=0.05), FadeIn(letters), run_time=1.6)
        x = ValueTracker(0.0)
        ball = Ball(0.09).add_updater(lambda m: m.put(front + x.get_value() * UP))

        def push(sign, axis, color):
            """Arrows along one axis of the magnet that grow with the distance from its centre."""
            out = VGroup()
            for d in (0.28, 0.56, 0.84):
                for s in (1, -1):
                    a = Arrow(s * d * axis, s * d * (1 + 0.62 * sign) * axis, buff=0, thickness=4.5).set_color(color)
                    out.add(a.apply_matrix(SIDE_ON).shift(1.02 * front))
            return out

        force = always_redraw(
            lambda: (
                Arrow(
                    x.get_value() * RIGHT,
                    (0.25 * x.get_value() - 0.02 * np.sign(x.get_value() or 1)) * RIGHT,
                    buff=0,
                    thickness=5,
                )
                .set_color(YELLOW)
                .apply_matrix(SIDE_ON)
                .shift(1.02 * front)
            )
        )
        self.upto(1)
        kick = formula(R"\Delta x' = -{x \over f}", 92, x=RED, f=YELLOW).move_to([3.7, 1.0, 0])
        words = caption("kick = distance / focal length", 38, GREY_A).next_to(kick, DOWN, buff=0.5).fix_in_frame()
        self.play(appear(ball), FadeIn(force), run_time=0.5)
        self.play(x.animate.set_value(0.85), run_time=1.8)
        self.play(x.animate.set_value(-0.85), Write(kick, time_span=(0.8, 2.2)), run_time=2.4)
        self.play(x.animate.set_value(0.5), FadeIn(words), run_time=1.6)
        self.done(1.3)

        # A round beam comes out flat
        self.say("f3")
        f, r0, n = 5.6, 0.55, 2400
        rng = np.random.default_rng(5)
        xs = rng.uniform(-8, 5, n)
        spot = disc(n, r0, 5)

        def shape(v):
            d = np.maximum(v, 0) / f
            return 1 - d, 1 + d

        def flow(m, dt):
            xs[:] = (xs + 8 + 2.6 * dt) % 13 - 8
            a, b = shape(xs)
            m.put(np.stack([xs, spot[:, 0] * a, spot[:, 1] * b], 1))

        beam = Swarm(np.zeros((n, 3)), RED, 0.032, 0.07).add_updater(flow)
        grid = np.linspace(-8, 5, 40)
        a, b = shape(grid)
        skin = Glass(sweep(grid, 1.06 * r0 * a, 1.06 * r0 * b), YELLOW, 0.14)
        force.clear_updaters()
        self.play(
            FadeOut(Group(ball, force, kick, words, lines, letters)),
            self.frame.animate.reorient(48, 72, 0, [0.6, 0, 0], 7.6),
            run_time=1.6,
        )
        self.add(beam, skin)
        rule = formula(R"{\partial B_y \over \partial x} = {\partial B_x \over \partial y}", 48, B=B_COLOR).to_corner(
            UL, buff=0.6
        )
        self.play(appear(beam), FadeIn(skin), FadeIn(rule), run_time=1.2)
        at = 3.4
        wide, tall = (1.06 * r0 * v for v in shape(np.array([at])))

        def pair(axis, near, far, color):
            return VGroup(
                *(face_arrow([at, 0, 0] + s * near * axis, [at, 0, 0] + s * far * axis, color, self.frame) for s in (1, -1))
            )

        squeeze = pair(UP, wide[0] + 1.0, wide[0] + 0.15, YELLOW)
        stretch = pair(OUT, tall[0] + 0.15, tall[0] + 1.0, ORANGE)
        f_x = formula(R"\Delta x' = -{x \over f}", 54, YELLOW).move_to([4.9, 2.7, 0])
        f_y = formula(R"\Delta y' = +{y \over f}", 54, ORANGE).move_to([4.9, 1.2, 0])
        self.upto(0, 4.6)
        self.play(FadeIn(squeeze), Write(f_x), run_time=1.2)
        self.upto(1)
        self.play(FadeIn(stretch), Write(f_y), run_time=1.2)
        self.done(1.6)
        self.fade_flat()

    def lens_pair(self):
        self.add = self.add_softly
        super().lens_pair()
        del self.add

    def fodo(self):
        self.look(-34, 40, 9.2)
        ch = Channel(cells=3, pitch=2.2)
        self.say("f6")
        self.play(LaggedStart(*(FadeIn(q, shift=0.3 * IN) for q in ch.quads), lag_ratio=0.25), run_time=1.8)
        self.add(ch.swarm, ch.envelope)
        ch.envelope.set_opacity(0)
        ch.run(1.2)
        self.play(appear(ch.swarm), run_time=0.7)
        self.upto(1, -0.4)
        self.play(ch.envelope.animate.set_opacity(0.14), run_time=0.8)
        self.play(self.frame.animate.reorient(-26, 80), run_time=max(self.left() + 1.2, 3))
        self.done(1.2)
        self.fade_flat()


def face_arrow(start, end, color, frame, thickness=5):
    """A flat arrow between two points in space, turned so that its broad side faces the camera."""
    start, end = np.array(start, dtype=float), np.array(end, dtype=float)
    d = end - start
    size = get_norm(d)
    d /= size
    look = frame.get_orientation().as_matrix()[:, 2]
    side = normalize(np.cross(look, d))
    arrow = Arrow(ORIGIN, size * RIGHT, buff=0, thickness=thickness).set_color(color)
    return arrow.apply_matrix(np.stack([d, side, np.cross(d, side)], 1), about_point=ORIGIN).shift(start)


class E09_Tune(ExtScene, L09_PhaseSpace):
    def construct(self):
        self.wiggle()
        self.hill()
        self.envelope()
        self.portrait()
        self.cloud()
        self.size()
        self.damping()

    def wiggle(self):
        R, amp, Q, theta = 2.7, 0.42, 6.22, -12
        side = rotate_vector(RIGHT, theta * DEG)
        self.look(theta, 54, 7.4, 2.1 * side)
        path = DashedVMobject(Circle(radius=R), num_dashes=80).set_stroke(GREY_A, 1.5)
        n = 24
        lenses = Group(
            *(
                sector_block(
                    R - 0.62, R + 0.62, TAU * (k - 0.16) / n, TAU * (k + 0.16) / n, -0.5, -0.32, (NORTH, SOUTH)[k % 2], 3
                )
                for k in range(n)
            )
        )
        s = ValueTracker(0)

        def pos(u):
            r = R + amp * np.cos(TAU * Q * u)
            return np.stack([r * np.sin(TAU * u), r * np.cos(TAU * u), 0 * u], -1)

        proton = Ball(0.11).add_updater(lambda m: m.put(pos(np.array(s.get_value()))))
        tail = VMobject().add_updater(
            lambda m: m.set_points_as_corners(
                pos(np.linspace(max(0, s.get_value() - 1), max(s.get_value(), 1e-3), 300))
            ).set_stroke(RED, 4)
        )
        self.say("q1")
        self.play(FadeIn(lenses), ShowCreation(path), run_time=1.2)
        self.add(tail)
        self.play(appear(proton), run_time=0.4)
        name = caption("betatron oscillation", 44).move_to([4.3, 2.6, 0])
        self.play(
            s.animate.set_value(1), Write(name, time_span=(4.4, 5.8)), run_time=max(self.left(1) - 0.2, 6), rate_func=linear
        )
        tune = formula("Q = 6.22", 84, Q=YELLOW).move_to([4.4, 0.9, 0])
        what = caption("wiggles per lap", 42).next_to(tune, DOWN, buff=0.35).fix_in_frame()
        lhc = formula(R"\text{LHC:} \quad Q \approx 62.3", 56, Q=YELLOW).next_to(what, DOWN, buff=0.8).fix_in_frame()
        self.play(Write(tune), Write(what), run_time=1.4)
        self.play(s.animate.set_value(1.36), run_time=2.0, rate_func=linear)
        self.play(FadeIn(lhc, 0.2 * UP), s.animate.set_value(1.5), run_time=0.8, rate_func=linear)
        self.play(s.animate.set_value(2), run_time=max(self.left() + 0.4, 1.5), rate_func=linear)
        self.done(1.0)
        self.fade_flat()

    def hill(self):
        """Hill's equation as a landscape: valleys pull back to the centre, ridges push away."""
        half, pitch, K0 = 6.6, 2.2, 0.55
        ss, ys = np.linspace(-half, half, 133), np.linspace(-1.7, 1.7, 31)
        blend_in = ValueTracker(0)

        def strength(s):
            k = np.floor((s + half) / pitch)
            d = s + half - (k + 0.5) * pitch
            bump = 0.5 * (np.tanh((d + 0.55) / 0.13) - np.tanh((d - 0.55) / 0.13))
            m = blend_in.get_value()
            return K0 * ((1 - m) * 0.6 + m * bump * np.where(k % 2 == 0, 1, -1))

        def height(s, y):
            return 0.9 * strength(s) * y**2

        land = Terrain(ss, ys, height, low="#12354f", high=TEAL_B, z_range=(-1.2, 1.4), ribs=(25, 7))
        state = {"s": -half, "y": 0.72, "v": 0.0, "old": 0.0}
        history = []
        ball, trail, old = Ball(0.13), VMobject(), VMobject()  # old: the trace of the run before, while it fades

        def roll(m, dt):
            for _ in range(8):
                h = 2.5 * dt / 8
                state["v"] -= float(strength(np.array(state["s"]))) * state["y"] * h
                state["y"] += state["v"] * h
                state["s"] += h
                if state["s"] > half:
                    state["s"] -= 2 * half
                    state["old"] = 1.0
                    old.set_points_as_corners(history)
                    history.clear()
            z = float(height(np.array(state["s"]), state["y"]))
            history.append([state["s"], state["y"], z + 0.05])
            m.put([state["s"], state["y"], z + 0.14])
            m.show(clip((half - abs(state["s"])) / 0.9, 0, 1))  # it comes and goes at the ends of the valley
            if len(history) > 1:
                trail.set_points_as_corners(history).set_stroke(RED, 4)
            state["old"] = max(state["old"] - 2 * dt, 0)
            old.set_stroke(RED, 4, state["old"])
            if state["old"] == 0:
                old.clear_points()

        self.look(-36, 54, 8.6, 0.5 * OUT)
        eq0 = formula(R"x'' + K\,x = 0", 72, x=RED, K=TEAL_B).to_edge(UP, buff=0.45)
        eq1 = formula(R"x'' + K(s)\,x = 0", 72, x=RED, K=TEAL_B).to_edge(UP, buff=0.45)
        self.say("e1")
        self.play(FadeIn(land), run_time=1.0)
        ball.add_updater(roll)
        self.add(old, trail, ball)
        self.play(Write(eq0, time_span=(0.3, 1.8)), run_time=1.8)
        self.upto(1)
        self.play(TransformMatchingTex(eq0, eq1), run_time=1.0)
        land.add_updater(lambda m: m.mould(height))
        self.play(blend_in.animate.set_value(1), run_time=1.8)
        land.clear_updaters()
        self.play(self.frame.animate.reorient(-22, 52), run_time=max(self.left(2) - 0.1, 1), rate_func=linear)
        name = caption("Hill's equation", 54, YELLOW).next_to(eq1, DOWN, buff=0.3).fix_in_frame()
        self.play(Write(name), run_time=0.9)
        self.done(1.6)
        ball.clear_updaters()
        self.fade_flat()

    def envelope(self):
        """The general solution, drawn with the true beta function of a row of thin lenses."""
        s, beta, phase, _, _ = fodo(12, 30, strength=1.6, thick=0.7)
        x = np.interp(s, (0, 24), (-6.3, 6.3))
        y0, a = -0.75, 0.98

        def wave(f, size=1.0):
            return np.stack([x, y0 + a * size * np.sqrt(beta) * np.cos(phase + f), 0 * x], 1)

        axis = Line([-6.6, y0, 0], [6.6, y0, 0]).set_stroke(GREY_C, 1.5)
        lenses = VGroup(*(get_lens(4.3, k % 2 == 0, 0.2).move_to([-6.3 + k * 12.6 / 24, y0, 0]) for k in range(25)))
        lenses.set_opacity(0.22)
        eq = Tex(
            R"x(s) = \sqrt{\varepsilon\,\beta(s)}~\cos\big(\varphi(s) + \varphi_0\big)",
            font_size=66,
            t2c={"x": RED, R"\beta": YELLOW, R"\varepsilon": ORANGE, R"\varphi": TEAL_B},
        ).to_edge(UP, buff=0.45)
        root = eq[R"\sqrt{\varepsilon\,\beta(s)}"][0]
        cos = VGroup(*(m for m in eq if m.get_x() > root.get_right()[0]))
        box = SurroundingRectangle(cos, buff=0.12).set_stroke(TEAL_B, 3)
        box2 = SurroundingRectangle(root, buff=0.12).set_stroke(YELLOW, 3)
        self.say("e2")
        self.play(ShowCreation(axis), FadeIn(lenses, lag_ratio=0.05), run_time=0.8)
        hero = polyline(wave(-1.2), RED, 5)
        self.play(Write(eq), ShowCreation(hero, rate_func=linear), run_time=2.6)
        self.play(ShowCreation(box), run_time=0.6)
        self.upto(1)
        rims = VGroup(*(polyline(np.stack([x, y0 + sgn * a * np.sqrt(beta), 0 * x], 1), YELLOW, 4) for sgn in (1, -1)))
        self.play(ReplacementTransform(box, box2), ShowCreation(rims, lag_ratio=0), run_time=2.4)
        self.wait(1.2)
        b_word = label(R"$\beta(s)$: the ring's own shape", 40, YELLOW).to_edge(DOWN, buff=0.3)
        self.play(Write(b_word), run_time=1.2)
        self.upto(2)
        rng = np.random.default_rng(4)
        crowd = VGroup(
            *(
                polyline(wave(rng.uniform(0, TAU), q), interpolate_color(RED, ORANGE, q), 1.6)
                for q in np.sqrt(rng.uniform(0.02, 1, 34))
            )
        ).set_stroke(opacity=0.6)
        self.play(FadeOut(box2), LaggedStartMap(ShowCreation, crowd, lag_ratio=0.05), run_time=3.4, rate_func=linear)
        inner = VGroup(
            *(
                polyline(np.stack([x, y0 + sgn * q * a * np.sqrt(beta), 0 * x], 1), WHITE, 3)
                for q in (0.66, 0.33)
                for sgn in (1, -1)
            )
        )
        self.play(crowd.animate.set_stroke(opacity=0.18), LaggedStartMap(ShowCreation, inner, lag_ratio=0.2), run_time=1.8)
        self.done(1.2)

        # The phase runs fast where beta is small
        self.say("e3")
        pace = Tex(R"{d\varphi \over ds} = {1 \over \beta(s)}", font_size=62, t2c={R"\beta": YELLOW, R"\varphi": TEAL_B})
        pace.move_to(eq).shift(1.2 * LEFT)
        dial = Circle(radius=0.72).set_stroke(TEAL_B, 3).move_to([3.2, eq.get_y() - 0.05, 0])
        u = ValueTracker(9)
        now = lambda curve: np.interp(u.get_value(), s, curve)
        hub, height = dial.get_center(), wave(-1.2)[:, 1]
        hand, gate = VMobject().set_stroke(WHITE, 5), VMobject().set_stroke(YELLOW, 4)
        ride = GlowDot(color=WHITE, radius=0.35)
        hand.add_updater(lambda m: m.set_points_as_corners([hub, hub + 0.68 * rotate_vector(RIGHT, 0.6 - now(phase))]))
        gate.add_updater(lambda m: m.set_points_as_corners([[now(x), y0 + q * a * math.sqrt(now(beta)), 0] for q in (-1, 1)]))
        ride.add_updater(lambda m: m.move_to([now(x), now(height), 0]))
        self.play(
            FadeOut(VGroup(inner, crowd, b_word)),
            FadeOut(eq, time_span=(0, 0.4)),
            FadeIn(pace, time_span=(0.4, 0.9)),
            FadeIn(dial),
            run_time=0.9,
        )
        self.play(FadeIn(gate), FadeIn(hand), FadeIn(ride), run_time=0.7)
        self.play(u.animate.set_value(15), run_time=max(self.left() + 0.8, 5), rate_func=linear)
        self.done(1.0)
        self.fade_flat()

    def portrait(self):
        """One dot per lap. The dots land on a tilted ellipse."""
        c, R, amp, Q = 3.6 * LEFT, 2.2, 0.4, 6.22
        pc, scale = 2.85 * RIGHT + 0.2 * DOWN, 1.75
        tilt = scale * np.array([[1.15, 0], [-0.62, 1 / 1.15]])
        ring = DashedVMobject(Circle(radius=R), num_dashes=70).move_to(c).set_stroke(GREY_B, 1.5)
        s = ValueTracker(0)

        def pos(u):
            r = R + amp * np.cos(TAU * Q * u)
            return c + np.stack([r * np.sin(TAU * u), r * np.cos(TAU * u), 0 * u], -1)

        def spot(k):
            return pc + np.append(tilt @ [math.cos(TAU * Q * k), -math.sin(TAU * Q * k)], 0)

        proton = get_proton(0.11).add_updater(lambda m: m.move_to(pos(np.array(s.get_value()))))
        tail = VMobject().add_updater(
            lambda m: m.set_points_as_corners(
                pos(np.linspace(max(0, s.get_value() - 0.8), max(s.get_value(), 1e-3), 220))
            ).set_stroke(RED, 3)
        )
        gate = Line(c + (R - 0.75) * UP, c + (R + 0.75) * UP).set_stroke(YELLOW, 4)
        plane = phase_axes(pc, 2.6, "$x$: how far off", "$x'$: heading", 34)
        plane[1][0].next_to([6.95, pc[1], 0], UL, buff=0.1)  # below the axis the ellipse would cross it
        self.say("q2")
        self.play(ShowCreation(ring), ShowCreation(gate), run_time=0.9)
        self.add(tail)
        self.play(FadeIn(proton), ShowCreation(plane[0]), run_time=0.7)
        self.play(s.animate.set_value(1), run_time=2.6, rate_func=linear)
        self.upto(0, 5.4)
        self.play(FadeIn(plane[1][0]), run_time=0.7)
        self.upto(0, 7.2)
        self.play(FadeIn(plane[1][1]), run_time=0.7)
        self.upto(1, -0.1)
        a = np.linspace(0, TAU, 100)
        ellipse = polyline(pc + on_plane(np.stack([np.cos(a), np.sin(a)], 1) @ tilt.T), WHITE, 2)
        n, T = 9, self.left() - 1.9
        for k in range(1, n + 1):  # the lap that has just ended
            d = GlowDot(spot(k), color=RED, radius=0.32)
            anims = [FadeIn(d, scale=2)]
            if k == 4:
                anims.append(ShowCreation(ellipse, run_time=T / n))
            if k > 1:
                arc = np.linspace(k - 1, k, 30) * (Q % 1)
                hop = polyline(
                    np.array([pc + np.append(tilt @ [math.cos(TAU * v), -math.sin(TAU * v)], 0) for v in arc]), YELLOW, 4
                )
                anims.append(ShowCreation(hop))
            if k < n:
                anims.append(s.animate.set_value(k + 1))
            self.play(*anims, run_time=T / n, rate_func=linear)
        jump = Tex(R"\mu = 2\pi Q", font_size=56, t2c={"Q": YELLOW, R"\mu": YELLOW}).move_to(pc + 2.75 * DOWN + 1.6 * LEFT)
        self.play(Write(jump), run_time=0.8)
        self.done(1.2)
        self.clear_all()

    def cloud(self):
        """The whole beam in the phase plane. Lenses reshape it, but only a mistake makes it bigger."""
        self.say("q3")
        c = 1.2 * LEFT
        plane = phase_axes(c, 3.0)
        pts = disc(1500, 1.35, 4)
        ring = 1.38 * np.array([[math.cos(a), math.sin(a)] for a in np.linspace(0, TAU, 80)])
        t, k, grow = ValueTracker(0), ValueTracker(0), ValueTracker(1)
        t.add_updater(lambda m, dt: m.increment_value(1.1 * dt))

        def lens(p):
            e = math.exp(k.get_value())
            return grow.get_value() * rot(rot(p, t.get_value()) * [e, 1 / e], 0.5 * k.get_value())

        dots = GlowDots(on_plane(pts, c), color=RED, radius=0.08)
        dots.add_updater(lambda m: m.set_points(on_plane(lens(pts), c)))
        shape = VMobject().set_stroke(YELLOW, 3).add_updater(lambda m: m.set_points_as_corners(on_plane(lens(ring), c)))
        self.add(t)
        self.play(ShowCreation(plane[0]), FadeIn(plane[1]), FadeIn(dots), run_time=1)
        self.play(k.animate.set_value(0.6), run_time=1.4)
        self.play(k.animate.set_value(-0.6), run_time=1.6)
        self.upto(1)
        same = label("same area, always", 42).move_to([4.5, 2.0, 0])
        self.play(FadeIn(shape), Write(same), k.animate.set_value(0.5), run_time=1.2)
        name = label("emittance", 60, YELLOW).next_to(same, DOWN, buff=0.45)
        eq = Tex(R"\varepsilon = {\text{area} \over \pi}", font_size=66, t2c={R"\varepsilon": ORANGE}).next_to(
            name, DOWN, buff=0.45
        )
        self.play(Write(name), k.animate.set_value(0), run_time=1.2)
        self.play(Write(eq), k.animate.set_value(-0.6), run_time=1.3)
        self.play(k.animate.set_value(0.0), run_time=max(self.left(2) - 0.1, 0.6))
        undo = label("can't be undone", 42, RED).move_to(same)
        self.play(
            grow.animate.set_value(1.6),
            name.animate.set_color(RED),
            FadeOut(same, time_span=(0, 0.4)),
            FadeIn(undo, time_span=(0.4, 0.9)),
            run_time=1.6,
        )
        self.done(0.4)
        self.clear_all()
        self.remove(t)

    def size(self):
        self.look(-30, 66, 9.0, 0.6 * OUT)
        ch = Channel(cells=3, pitch=2.2, seed=3)
        for q in ch.quads:
            q.set_opacity(0.55)
        eq = formula(R"\sigma(s) = \sqrt{\varepsilon\,\beta(s)}", 84, **{R"\varepsilon": ORANGE, R"\beta": YELLOW}).to_edge(
            UP, buff=0.4
        )
        self.say("e4")
        self.add(ch.quads, ch.swarm, ch.envelope)
        ch.run(1.0)
        self.frame.add_ambient_rotation(1.5 * DEG)
        self.play(FadeIn(ch.quads), appear(ch.swarm), FadeIn(ch.envelope), run_time=1.1)
        self.upto(0, 3.0)
        self.play(Write(eq), run_time=1.4)
        self.upto(1)
        notes = VGroup(
            caption("the beam", 44, ORANGE).move_to([-3.4, 2.05, 0]), caption("the magnets", 44, YELLOW).move_to([4.6, 2.05, 0])
        )
        self.play(FadeIn(notes[0], 0.2 * UP), run_time=0.8)
        self.upto(1, 2.1)
        self.play(FadeIn(notes[1], 0.2 * UP), run_time=0.8)
        self.done(1.4)
        self.fade_flat()

    def damping(self):
        """Forward momentum grows, sideways momentum doesn't, so the beam gets thinner."""
        n, half = 3000, 8.5
        rng = np.random.default_rng(1)
        xs, yz = rng.uniform(-half, half, n), rng.normal(0, 1, (n, 2))
        grow, p = ValueTracker(0), ValueTracker(1.6)

        def width(x):
            return 0.34 / np.sqrt(1 + 8 * np.clip((x + 6) / 12, 0, 1) * grow.get_value())

        def flow(m, dt):
            xs[:] = (xs + half + 3 * dt) % (2 * half) - half
            w = width(xs)
            m.put(np.stack([xs, yz[:, 0] * w, yz[:, 1] * w], 1))

        beam, pipe = Swarm(np.zeros((n, 3)), RED, 0.035, 0.08).add_updater(flow), tube(1.05, 2 * half, rings=13)
        o = np.array([-6.2, 1.75, 0])

        def arrow(start, end, color):
            out = Arrow(ORIGIN, RIGHT, buff=0, thickness=4).set_color(color).fix_in_frame()
            return out.add_updater(lambda m: m.put_start_and_end_on(start(), end()))

        tip = lambda: o + p.get_value() * RIGHT
        fwd, side = arrow(lambda: o, tip, P_COLOR), arrow(tip, lambda: tip() + 0.8 * UP, ORANGE)
        total = arrow(lambda: o, lambda: tip() + 0.8 * UP, WHITE)
        tilt = formula(R"x' = {p_\perp \over p}", 60, **{R"p_\perp": ORANGE}).move_to([5.3, 0.95, 0])
        shrink = formula(R"\varepsilon \propto {1 \over p}", 72, YELLOW).move_to([5.3, 0.95, 0])
        self.look(-14, 72, 8.0, 1.35 * OUT)
        self.say("q4")
        self.add(beam, pipe)
        self.play(appear(beam), FadeIn(pipe), FadeIn(fwd), FadeIn(side), FadeIn(total), run_time=1.1)
        self.upto(0, 3.4)
        self.play(FadeIn(tilt), run_time=0.8)
        self.play(p.animate.set_value(9.3), grow.animate.set_value(1), run_time=max(self.left() - 1.9, 3))
        self.play(FadeOut(tilt, time_span=(0, 0.36)), FadeIn(shrink, time_span=(0.36, 0.9)), run_time=0.9)
        self.done(1.4)
        self.fade_flat()


def half_cell_map(k, start=0.5):
    """One cell of a row of thin lenses of strength k, one unit apart, starting between two of them."""

    def drift(d):
        return np.array([[1, d], [0, 1]])

    def lens(q):
        return np.array([[1, 0], [-q, 1]])

    return drift(1 - start) @ lens(k) @ drift(1) @ lens(-k) @ drift(start)


def matrix_tex(a, b, c, d):
    return Rf"\begin{{pmatrix}} {a} & {b} \\ {c} & {d} \end{{pmatrix}}"


def state_tex(where="", font_size=54):
    """The column vector of offset and angle."""
    sub = Rf"_{{\mathrm{{{where}}}}}" if where else ""
    out = Tex(R"\begin{pmatrix} x \\ x' \end{pmatrix}" + sub, font_size=font_size)
    out[1].set_color(RED)
    out[2:4].set_color(ORANGE)
    return out


class E10_Lattice(ExtScene):
    def construct(self):
        self.two_numbers()
        self.shears()
        self.one_lap()
        self.trace()
        self.too_strong()
        self.tune()
        self.dispersion()

    def two_numbers(self):
        y0, xs, xl = 1.75, -5.6, 1.3
        f, slope, start = 4.2, 0.13, 0.42
        axis = Line([-6.6, y0, 0], [6.6, y0, 0]).set_stroke(GREY_B, 2)
        lens = get_lens(3.0, True, 0.4).move_to([xl, y0, 0])
        at_lens = start + slope * (xl - xs)
        out = slope - at_lens / f
        points = [[xs, y0 + start, 0], [xl, y0 + at_lens, 0], [6.3, y0 + at_lens + out * (6.3 - xl), 0]]
        first, second = polyline(points[:2], RED, 4), polyline(points[1:], RED, 4)
        proton = Group(get_proton(0.11)).move_to(points[0])
        kw = {"font_size": 54, "t2c": {"L": YELLOW, "f": BLUE_B}}
        self.say("m1")
        row = VGroup(*(get_lens(3.0, k % 2 == 0, 0.34).move_to([-5.6 + 1.4 * k, y0, 0]) for k in range(9)))
        turn = Tex(R"\Rightarrow \quad M_9\, M_8 \cdots M_2\, M_1", font_size=66).move_to(1.3 * DOWN)
        self.play(ShowCreation(axis), LaggedStartMap(FadeIn, row, shift=0.3 * RIGHT, lag_ratio=0.12), run_time=2.0)
        self.upto(0, 3.3)
        self.play(FadeIn(turn, 0.3 * DOWN), run_time=0.8)
        self.upto(1, 0.7)
        self.play(FadeOut(row), FadeOut(turn), FadeIn(proton), run_time=0.7)
        off = Line([xs, y0, 0], points[0]).set_stroke(RED, 7)
        x_lab = Tex("x", font_size=54).set_color(RED).next_to(off, LEFT, buff=0.15)
        ray = DashedLine(points[0], np.array(points[0]) + 3.0 * RIGHT).set_stroke(GREY_A, 1.5)
        lean = Line(points[0], np.array(points[0]) + 3.0 * np.array([1, slope * 2.2, 0])).set_stroke(ORANGE, 3)
        arc = Arc(0, math.atan(2.2 * slope), radius=2.5, arc_center=points[0]).set_stroke(ORANGE, 4)
        xp_lab = Tex("x'", font_size=54).set_color(ORANGE).next_to(arc, RIGHT, buff=0.35)
        state = state_tex(font_size=72).move_to(1.5 * DOWN)
        self.upto(1, 3.0)
        self.play(ShowCreation(off), Write(x_lab), run_time=0.9)
        self.play(ShowCreation(ray), ShowCreation(lean), ShowCreation(arc), Write(xp_lab), run_time=1.1)
        self.play(FadeIn(state, 0.2 * UP), run_time=0.8)

        self.upto(2)
        span = Brace(Line([xs, y0, 0], [xl, y0, 0]), DOWN, buff=0.1)
        l_lab = Tex("L", font_size=54).set_color(YELLOW).next_to(span, DOWN, buff=0.1)
        drift = Tex(matrix_tex("1", "L", "0", "1"), **kw)
        d_eq = VGroup(state_tex("out"), Tex("="), drift, state_tex("in")).arrange(RIGHT, buff=0.2)
        d_eq.move_to([-3.5, -2.1, 0])
        self.play(FadeOut(VGroup(ray, lean, arc, xp_lab, state)), GrowFromCenter(span), FadeIn(l_lab), run_time=0.9)
        self.play(ShowCreation(first), MoveAlongPath(proton, first), run_time=2.4, rate_func=linear)
        self.play(FadeIn(VGroup(d_eq[0], d_eq[1], d_eq[3])), run_time=0.8)
        self.play(Write(drift), run_time=1.2)
        self.play(FlashAround(drift, color=YELLOW), run_time=1.0)
        self.upto(3)
        thin = Tex(matrix_tex("1", "0", R"-{1 \over f}", "1"), **kw)
        l_eq = VGroup(d_eq[0].copy(), Tex("="), thin, d_eq[3].copy()).arrange(RIGHT, buff=0.2).move_to([3.6, -2.1, 0])
        self.play(FadeIn(lens, scale=0.7), run_time=0.6)
        self.play(ShowCreation(second), MoveAlongPath(proton, second), run_time=1.6, rate_func=linear)
        self.play(FadeIn(l_eq), run_time=0.9)
        self.play(FlashAround(thin, color=YELLOW), run_time=0.9)
        self.done(1.4)
        self.clear_all()

    def shears(self):
        """The two matrices act on the whole plane of offset and angle."""
        c = 2.2 * LEFT
        a = ValueTracker(0)
        b = ValueTracker(0)
        u = np.linspace(-4.4, 4.4, 23)

        def act(p):
            """p holds rows of (x, x'). First the drift, then the lens."""
            x, q = p[:, 0] + a.get_value() * p[:, 1], p[:, 1]
            return np.stack([x, q - b.get_value() * x], 1)

        still = VGroup(*(Line([v, -4.4, 0], [v, 4.4, 0]) for v in u), *(Line([-4.4, v, 0], [4.4, v, 0]) for v in u))
        still.set_stroke(GREY_D, 1).shift(c)
        base = [np.array([[v, -4.4], [v, 4.4]]) for v in u] + [np.array([[-4.4, v], [4.4, v]]) for v in u]
        grid = VGroup(*(VMobject() for _ in base)).set_stroke(BLUE, 2, 0.75)

        def bend(m):
            for line, ends in zip(m, base):
                line.set_points_as_corners(on_plane(act(ends), c))

        grid.add_updater(bend)
        pts = disc(700, 1.15, 3)
        rim = np.stack([np.cos(np.linspace(0, TAU, 90)), np.sin(np.linspace(0, TAU, 90))], 1) * 1.18
        beam = GlowDots(on_plane(pts, c), color=RED, radius=0.09).add_updater(lambda m: m.set_points(on_plane(act(pts), c)))
        edge = VMobject().set_stroke(YELLOW, 4).add_updater(lambda m: m.set_points_as_corners(on_plane(act(rim), c)))
        cover = Rectangle(6, 9).set_fill(BLACK, 1).set_stroke(width=0).move_to([5.45, 0, 0])
        labs = VGroup(
            Tex("x", font_size=48).set_color(RED).move_to(c + 4.2 * RIGHT + 0.35 * DOWN),
            Tex("x'", font_size=48).set_color(ORANGE).move_to(c + 3.65 * UP + 0.4 * RIGHT),
        ).set_backstroke(BLACK, 8)
        axes = VGroup(Line(c + 4.4 * LEFT, c + 4.4 * RIGHT), Line(c + 4 * DOWN, c + 4 * UP)).set_stroke(GREY_A, 2)
        kw = {"font_size": 60, "t2c": {"L": YELLOW, "f": BLUE_B}}
        m1 = Tex(matrix_tex("1", "L", "0", "1"), **kw).move_to([4.8, 2.6, 0])
        m2 = Tex(matrix_tex("1", "0", R"-{1 \over f}", "1"), **kw).move_to([4.8, 0.0, 0])
        self.say("m2")
        self.add(still, grid, axes, beam, cover)
        self.play(*(FadeIn(m) for m in (still, grid, axes, beam, labs)), FadeIn(m1), run_time=0.9)
        self.upto(0, 1.9)
        self.play(a.animate.set_value(0.75), run_time=1.9)
        self.play(FadeIn(m2), run_time=0.4)
        self.play(b.animate.set_value(0.7), run_time=1.9)
        self.upto(1)
        same = VGroup(*(Tex(R"\det = 1", font_size=48).set_color(YELLOW).next_to(m, DOWN, buff=0.2) for m in (m1, m2)))
        self.play(FadeIn(edge), run_time=0.9)
        self.play(FadeIn(same[0], 0.2 * UP), FadeIn(same[1], 0.2 * UP), a.animate.set_value(-0.6), run_time=1.4)
        self.play(b.animate.set_value(-0.5), run_time=1.2)
        self.upto(2)
        law = Tex(R"\det M = 1 ~\Rightarrow~ \varepsilon = \text{const}", font_size=41, t2c={R"\varepsilon": ORANGE})
        law.move_to([4.75, -2.6, 0])
        self.play(Write(law), a.animate.set_value(0.5), b.animate.set_value(0.5), run_time=1.8)
        self.play(a.animate.set_value(0.0), b.animate.set_value(0.0), run_time=max(self.left(), 1.2))
        self.done(1.6)
        self.clear_all()

    def one_lap(self):
        self.say("m3")
        small = VGroup()
        for k in range(14):
            tex = (
                matrix_tex("1", "L", "0", "1"),
                matrix_tex("1", "0", R"-{1 \over f}", "1"),
                matrix_tex("1", "L", "0", "1"),
                matrix_tex("1", "0", R"+{1 \over f}", "1"),
            )[k % 4]
            small.add(Tex(tex, font_size=34, t2c={"L": YELLOW, "f": BLUE_B}))
        small.arrange_in_grid(2, 7, h_buff=0.22, v_buff=0.6).set_width(13.2).move_to(1.5 * UP)
        dots = Tex(R"\cdots", font_size=72).next_to(small, DOWN, buff=0.35)
        self.play(LaggedStartMap(FadeIn, small, shift=0.3 * LEFT, lag_ratio=0.15), run_time=3.0)
        self.play(FadeIn(dots), run_time=0.5)
        self.upto(0, 5.4)
        whole = Tex(R"M = " + matrix_tex("a", "b", "c", "d"), font_size=96, t2c={"M": YELLOW}).move_to(0.6 * UP)
        self.play(
            *(m.animate.scale(0.2).move_to(whole).set_opacity(0) for m in small),
            FadeOut(dots),
            FadeIn(whole, scale=0.6, time_span=(0.7, 1.7)),
            run_time=1.7,
        )
        lap = label("one lap", 48, GREY_A).next_to(whole, DOWN, buff=0.7)
        self.play(FadeIn(lap), run_time=0.6)
        self.upto(1)
        power = Tex(R"M^{\,100{,}000{,}000} = \,?", font_size=96, t2c={"M": YELLOW}).move_to(whole)
        many = label("two and a half hours in the LHC", 48, GREY_A).move_to(lap)
        self.upto(1, 2.4)
        self.play(
            FadeOut(whole, 0.4 * UP, time_span=(0, 0.5)),
            FadeIn(power, 0.4 * UP, time_span=(0.5, 1.2)),
            FadeOut(lap, time_span=(0, 0.5)),
            FadeIn(many, time_span=(0.5, 1.2)),
            run_time=1.2,
        )
        self.upto(2)
        whole.move_to(1.2 * UP)
        self.play(FadeOut(VGroup(power, many), time_span=(0, 0.35)), FadeIn(whole, time_span=(0.35, 0.8)), run_time=0.8)
        rings = VGroup(*(Circle(radius=0.45).set_stroke(TEAL, 5).move_to(whole[k]) for k in (3, 6)))  # a and d
        tr = Tex(R"\operatorname{Tr} M = a + d", font_size=84, t2c={"M": YELLOW, "a": TEAL, "d": TEAL}).move_to(1.7 * DOWN)
        self.play(ShowCreation(rings), run_time=0.9)
        self.play(TransformFromCopy(rings, VGroup(tr["a"], tr["d"])), FadeIn(tr), run_time=1.0)
        self.done(1.6)
        self.clear_all()

    def trace(self):
        """Iterate two real one-cell maps, one inside the stable range and one outside."""
        self.say("m4")
        cs = (3.5 * LEFT + 0.55 * DOWN, 3.6 * RIGHT + 0.55 * DOWN)
        maps = half_cell_map(0.88), np.array([[1.11, 1.055], [0.22, 1.11]])  # the second one only has a defocusing lens
        scale = 1.15
        axes = [phase_axes(c, 2.5, "$x$", "$x'$", 40) for c in cs]
        axes[0][1][0].next_to(axes[0][0][0].get_right(), UL, buff=0.1)  # below the axis the ellipse would cross it
        heads = [
            Tex(t, font_size=62, t2c={"M": YELLOW}).move_to([c[0], 3.35, 0])
            for t, c in zip((R"-2 < \operatorname{Tr} M < 2", R"|\operatorname{Tr} M| > 2"), cs)
        ]
        m = maps[0]
        mu = math.acos(np.trace(m) / 2)
        beta, alpha = m[0, 1] / math.sin(mu), (m[0, 0] - m[1, 1]) / (2 * math.sin(mu))
        x0, p0 = 1.25, 0.25
        eps = (1 + alpha**2) / beta * x0**2 + 2 * alpha * x0 * p0 + beta * p0**2
        t = np.linspace(0, TAU, 120)
        curve = math.sqrt(eps * beta) * np.cos(t), -math.sqrt(eps / beta) * (np.sin(t) + alpha * np.cos(t))
        ellipse = polyline(on_plane(np.stack(curve, 1), cs[0], scale), WHITE, 2.5)
        p = np.array([x0, p0])
        orbit = [p.copy()]
        for _ in range(13):
            p = m @ p
            orbit.append(p.copy())
        dots = Group(*(GlowDot(on_plane([q], cs[0], scale)[0], color=RED, radius=0.32) for q in orbit))
        self.play(ShowCreation(axes[0]), Write(heads[0]), run_time=1.3)
        self.upto(0, 2.2)
        self.play(FadeIn(dots[0], scale=2), run_time=0.4)
        self.play(
            LaggedStart(*(FadeIn(d, scale=2) for d in dots[1:]), lag_ratio=0.55),
            ShowCreation(ellipse, time_span=(1.4, 4.0)),
            run_time=4.8,
        )
        rule = Tex(R"\operatorname{Tr} M = 2\cos\mu", font_size=58, t2c={"M": YELLOW, R"\mu": YELLOW}).move_to(
            [cs[0][0], -3.6, 0]
        )
        self.play(Write(rule), run_time=1.2)
        self.upto(1)

        n = maps[1]
        values, vectors = np.linalg.eig(n)
        (grow, u), (fall, v) = sorted(zip(values, vectors.T), reverse=True)
        u, v = u * np.sign(u[0]), -v * np.sign(v[0])
        path = [0.2 * (grow**k * u + fall**k * v) for k in range(-3, 6)]
        t = np.linspace(-4, 5.6, 120)
        branch = polyline(on_plane(0.2 * (grow ** t[:, None] * u + fall ** t[:, None] * v), cs[1], scale), WHITE, 2.5)
        runaway = Group(*(GlowDot(on_plane([q], cs[1], scale)[0], color=ORANGE, radius=0.32) for q in path))
        self.play(ShowCreation(axes[1]), Write(heads[1]), run_time=1.0)
        self.play(
            LaggedStart(*(FadeIn(d, scale=2) for d in runaway), lag_ratio=0.6),
            ShowCreation(branch, rate_func=linear),
            run_time=2.6,
        )
        gone = label("lost", 54, ORANGE).move_to([cs[1][0], -3.6, 0])
        self.play(Write(gone), run_time=0.6)
        self.done(1.6)
        self.clear_all()

    def too_strong(self):
        """Rays through a row of thin lenses while their focal length f shrinks. Cells are two units long."""
        self.say("m5")
        cells, x0, width = 8, -6.2, 12.4
        ratio = ValueTracker(0.52)  # f / L
        rng = np.random.default_rng(6)
        n = 30
        y0 = 0.55
        axis = Line([-6.6, y0, 0], [6.6, y0, 0]).set_stroke(GREY_C, 1.5)
        lenses = VGroup(
            *(get_lens(3.6, k % 2 == 0, 0.24).move_to([x0 + k * width / (2 * cells), y0, 0]) for k in range(2 * cells + 1))
        ).set_opacity(0.45)
        start, slope = 0.42 * rng.normal(0, 1, n), 0.13 * rng.normal(0, 1, n)
        rays = VGroup(*(VMobject().set_stroke(interpolate_color(RED, YELLOW, j / n), 2, 0.8) for j in range(n)))

        def trace(m):
            k = 1 / (2 * ratio.get_value())  # strength when half a cell is one unit
            y, v = start.copy(), slope - 0.5 * k * start
            rows = [y.copy()]
            for i in range(1, 2 * cells + 1):
                y = y + v
                rows.append(y.copy())
                v = v - (k if i % 2 == 0 else -k) * y
            rows = np.clip(np.array(rows), -30, 30)
            xs = x0 + np.arange(2 * cells + 1) * width / (2 * cells)
            for j, line in enumerate(m):
                line.set_points_as_corners(np.stack([xs, y0 + rows[:, j], 0 * xs], 1))

        rays.add_updater(trace)
        cell = Brace(Line([x0 + width / cells, 0, 0], [x0 + 2 * width / cells, 0, 0]), UP, buff=0.05).move_to(
            [x0 + 1.5 * width / cells, 2.75, 0]
        )
        cell_lab = Tex("L", font_size=48).set_color(YELLOW).next_to(cell, UP, buff=0.1)
        rule = Tex(R"f > {L \over 4}", font_size=80, t2c={"L": YELLOW, "f": BLUE_B}).move_to([-4.3, -2.7, 0])
        tr = Tex(R"\operatorname{Tr} M = 2 - {L^2 \over 4 f^2}", font_size=52, t2c={"M": WHITE, "L": YELLOW, "f": BLUE_B})
        tr.move_to([-4.3, -2.7, 0])
        # A gauge for f / L
        g0, g1, gy = 0.4, 6.0, -2.55
        gauge = Line([g0, gy, 0], [g1, gy, 0]).set_stroke(GREY_A, 3)

        def at(r):
            return np.array([interpolate(g0, g1, r / 0.6), gy, 0])

        bad = Line(at(0), at(0.25)).set_stroke(RED, 12, 0.7)
        good = Line(at(0.25), at(0.6)).set_stroke(GREEN, 12, 0.7)
        mark = Triangle().set_height(0.26).rotate(PI).set_fill(WHITE, 1).set_stroke(width=0)
        mark.add_updater(lambda m: m.move_to(at(ratio.get_value()) + 0.3 * UP))
        f_lab = Tex("f", font_size=50).set_color(BLUE_B).add_updater(lambda m: m.next_to(mark, UP, buff=0.12))
        quarter = Tex(R"{L \over 4}", font_size=44, t2c={"L": YELLOW}).next_to(at(0.25), DOWN, buff=0.2)
        floor = Rectangle(15, 2.4).set_fill(BLACK, 1).set_stroke(width=0).move_to([0, -2.95, 0])
        self.play(ShowCreation(axis), FadeIn(lenses), run_time=0.8)
        self.add(rays, floor)
        self.play(FadeIn(rays), FadeIn(cell), FadeIn(cell_lab), FadeIn(tr, time_span=(0, 0.6)), run_time=1.2)
        self.upto(0, 4.6)
        self.play(
            FadeOut(tr, 0.3 * UP, time_span=(0, 0.4)),
            Write(rule, time_span=(0.4, 1.4)),
            FadeIn(VGroup(gauge, good, bad)),
            FadeIn(mark),
            FadeIn(f_lab),
            FadeIn(quarter),
            run_time=1.4,
        )
        self.play(ratio.animate.set_value(0.34), run_time=max(self.left(1) - 0.2, 2))
        self.upto(1)
        self.play(ratio.animate.set_value(0.262), run_time=2.2)
        self.play(ratio.animate.set_value(0.235), run_time=1.6)
        self.play(FlashAround(rule, color=RED), run_time=1.0)
        self.done(1.8)
        rays.clear_updaters()
        self.clear_all()

    def tune(self):
        self.say("m6")
        kw = {"font_size": 60, "t2c": {R"\mu": YELLOW, R"\beta": TEAL_B}}
        twiss = Tex(
            "M = " + matrix_tex(R"\cos\mu + \alpha\sin\mu", R"\beta\sin\mu", R"-\gamma\sin\mu", R"\cos\mu - \alpha\sin\mu"), **kw
        ).move_to(1.6 * UP)
        q = Tex(R"Q = {\mu \over 2\pi}", font_size=92, t2c={R"\mu": YELLOW, "Q": YELLOW}).move_to(1.4 * DOWN)
        self.play(Write(twiss), run_time=1.8)
        self.upto(0, 2.8)
        self.play(Write(q), run_time=1.2)
        self.upto(1, 0.5)

        cells = 16
        s, beta, phase, _, _ = fodo(cells, 30, strength=1.2, thick=0.6)
        x = np.interp(s, (0, s[-1]), (-6.3, 6.3))
        top, bottom = 0.3, -2.9
        b_curve = polyline(np.stack([x, top + 0.42 * beta, 0 * x], 1), TEAL_B, 4)
        i_curve = polyline(np.stack([x, bottom + 2.2 / beta, 0 * x], 1), YELLOW, 4)
        lines = VGroup(*(Line([-6.4, y, 0], [6.4, y, 0]) for y in (top, bottom))).set_stroke(GREY_B, 2)
        b_lab = Tex(R"\beta(s)", font_size=46).set_color(TEAL_B).move_to([-5.8, 2.6, 0])
        i_lab = Tex(R"1 / \beta(s)", font_size=46).set_color(YELLOW).move_to([-5.6, -0.5, 0])
        eq = Tex(R"Q = {1 \over 2\pi} \oint {ds \over \beta(s)}", font_size=66, t2c={"Q": YELLOW, R"\beta": TEAL_B}).move_to(
            [-0.6, 2.95, 0]
        )
        u = ValueTracker(0.001)

        def fill(m):
            k = max(int(np.searchsorted(s, u.get_value() * s[-1])), 2)
            pts = np.stack([x[:k], bottom + 2.2 / beta[:k], 0 * x[:k]], 1)
            m.set_points_as_corners([*pts, [x[k - 1], bottom, 0], [x[0], bottom, 0], pts[0]])

        area = VMobject().set_fill(YELLOW, 0.45).set_stroke(width=0).add_updater(fill)
        count = DecimalNumber(0, num_decimal_places=2, font_size=66).set_color(YELLOW)
        tag = Tex("=", font_size=66)
        tag.next_to(eq, RIGHT, buff=0.3)
        count.add_updater(lambda m: m.set_value(np.interp(u.get_value() * s[-1], s, phase) / TAU).next_to(tag, RIGHT, buff=0.25))
        self.play(
            FadeOut(twiss, time_span=(0, 0.4)),
            ReplacementTransform(q, eq, time_span=(0.4, 1.3)),
            ShowCreation(lines, lag_ratio=0),
            run_time=1.3,
        )
        self.play(ShowCreation(b_curve), FadeIn(b_lab), run_time=1.2)
        self.play(TransformFromCopy(b_curve, i_curve), FadeIn(i_lab), run_time=1.3)
        self.add(area, i_curve)
        self.play(FadeIn(tag), FadeIn(count), run_time=0.4)
        self.play(u.animate.set_value(1), run_time=max(self.left() - 0.2, 3), rate_func=linear)
        self.done(1.5)
        self.clear_all()

    def dispersion(self):
        R, theta, periods = 2.65, -14, 8
        side = rotate_vector(RIGHT, theta * DEG)
        self.look(theta, 50, 7.4, 2.1 * side)
        err = ValueTracker(0)
        t = self.clock()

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
        other = VMobject().set_stroke(ORANGE, 4).add_updater(lambda m: m.set_points_as_corners(orbit(a, err.get_value())))
        balls = Group(Ball(0.1, WHITE), Ball(0.1, ORANGE))

        def run(m):
            m[0].put(orbit(np.array(-1.1 * t.get_value()), 0))
            m[1].put(orbit(np.array(-1.1 * t.get_value()), err.get_value()))

        balls.add_updater(run)
        self.say("m7")
        self.play(FadeIn(magnets), ShowCreation(ideal), run_time=1.3)
        self.play(appear(balls), run_time=0.5)
        self.upto(0, 6.2)
        self.add(other, balls)
        key = VGroup(formula("p", 50), formula(R"p + \Delta p", 50, ORANGE)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        key.move_to([5.2, 2.7, 0])
        self.play(FadeIn(key.fix_in_frame()), FadeIn(other), run_time=0.6)
        self.play(err.animate.set_value(0.5), run_time=2.6)
        self.upto(1)
        eq = formula(R"\Delta x = D(s)\, {\Delta p \over p}", 64, **{"D": YELLOW, R"\Delta p": ORANGE}).move_to([4.1, 0.9, 0])
        self.play(Write(eq), run_time=1.6)
        self.upto(2)
        longer = formula(
            R"{\Delta L \over L} = \alpha\, {\Delta p \over p}", 64, **{R"\alpha": YELLOW, R"\Delta p": ORANGE}
        ).move_to([4.1, -1.2, 0])
        self.play(Write(longer), run_time=1.6)
        self.upto(2, 3.2)
        self.play(longer.animate.scale(1.12), run_time=0.8)
        self.done(1.6)
        self.fade_flat()
