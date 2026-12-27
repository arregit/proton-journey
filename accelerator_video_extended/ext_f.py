"""Part 6: longitudinal motion. The bucket in 2D and as a landscape, harmonic number, phase and splitting."""

from kit3d import *


class E18_Bucket(ExtScene):
    """A bunch in its bucket on both sides of transition. x is lateness relative to the ideal proton."""

    LOW, HIGH = 30 * DEG, 150 * DEG
    SX, SY, DROP = 1.9, 1.15, -0.95  # screen units per radian of phase and per unit of energy, and the plane's y

    def energy(self, x, d):
        """The conserved quantity above transition, zero at the ideal proton."""
        s0 = self.HIGH
        return 0.5 * d * d + np.cos(x + s0) - math.cos(s0) + x * math.sin(s0)

    def height(self, x, y):
        h = self.energy(x / self.SX, (y - self.DROP) / self.SY)
        return self.lift.get_value() * 1.5 * np.tanh(h / 1.1)

    def construct(self):
        self.lift = ValueTracker(0)
        phi_s, slip, speed = ValueTracker(self.LOW), ValueTracker(-1), ValueTracker(0)
        sx, sy, y0 = self.SX, self.SY, self.DROP
        top_y, xs = 2.95, np.linspace(-3.4, 3.4, 200)
        plane = VGroup(Line([-6.6, y0, 0], [6.6, y0, 0]), Line([0, y0 - 2.5, 0], [0, y0 + 2.35, 0])).set_stroke(GREY_B, 2)
        words = VGroup(
            label("early", 38, GREY_A).move_to([-6.2, y0 - 0.32, 0]),
            label("late", 38, GREY_A).move_to([6.25, y0 - 0.32, 0]),
            label("extra energy", 38, GREY_A).move_to([-1.35, y0 + 2.2, 0]),
        )
        base = Line([-6.6, top_y, 0], [6.6, top_y, 0]).set_stroke(GREY_C, 1.5)
        wave = VMobject().add_updater(
            lambda m: m.set_points_as_corners(
                np.stack([sx * xs, top_y + 0.72 * np.sin(xs + phi_s.get_value()), 0 * xs], 1)
            ).set_stroke(E_COLOR, 4)
        )
        ride = GlowDot(color=WHITE, radius=0.4).add_updater(
            lambda m: m.move_to([0, top_y + 0.72 * math.sin(phi_s.get_value()), 0])
        )
        ideal = Ball(0.09, WHITE, 0.5).put([0, y0, 0.05])

        n = 2400
        state = {"p": disc(n, 0.62, 1) * [1.0, 0.93]}

        def paint(pts):
            return blend(YELLOW, RED, (0.62 - pts[:, 0]) / 1.24)

        def where():
            x, d = state["p"].T
            far = (np.abs(d) > 2.05) | (np.abs(x) > 3.3)
            px, py = sx * x, y0 + sy * d
            pts = np.stack([px, py, self.height(np.where(far, 0, px), np.where(far, y0, py)) + 0.05], 1)
            pts[far] = AWAY
            return pts

        def step(m, dt):
            h, s0, k = speed.get_value() * dt / 3, phi_s.get_value(), slip.get_value()
            x, d = state["p"].T.copy()
            for _ in range(3 if h > 0 else 0):
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
                x += h * k * d
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
            state["p"] = np.clip(np.stack([x, d], 1), -50, 50)
            m.put(where())

        bunch = Swarm(where(), RED, 0.034, 0.06).tint(paint(state["p"])).add_updater(step)

        self.say("t5")
        self.play(ShowCreation(plane), FadeIn(words[:2]), run_time=1.0)
        self.add(bunch)
        self.play(appear(bunch), appear(ideal), run_time=0.8)
        self.upto(0, 4.9)
        self.play(FadeIn(words[2]), run_time=0.8)
        self.upto(0, 8.0)
        where_lab = label("below transition", 42, BLUE).set_backstroke(BLACK, 8).move_to([-5.0, -3.6, 0])
        self.play(ShowCreation(base), FadeIn(wave), FadeIn(ride), Write(where_lab), run_time=1.0)
        self.upto(1)
        self.play(speed.animate.set_value(2.0), run_time=1)
        self.done(1.6)

        self.say("t6")
        above = label("above transition", 42, ORANGE).set_backstroke(BLACK, 8).move_to(where_lab)
        self.play(FadeTransform(where_lab, above), slip.animate.set_value(1), run_time=1.0)
        self.done(1.7)

        # Start again, and jump this time
        self.say("t7")
        self.play(vanish(bunch), run_time=0.4)
        speed.set_value(0)
        slip.set_value(-1)
        state["p"] = disc(n, 0.62, 2) * [1.0, 0.93]
        bunch.tint(paint(state["p"]))
        below = label("below transition", 42, BLUE).set_backstroke(BLACK, 8).move_to(above)
        self.add(bunch)
        self.play(appear(bunch), FadeTransform(above, below), speed.animate.set_value(2.0), run_time=0.8)
        self.upto(0, 3.4)
        speed.set_value(0)
        above2 = label("above transition", 42, ORANGE).set_backstroke(BLACK, 8).move_to(below)
        jump = label("jump!", 60, GREEN).set_backstroke(BLACK, 10).move_to([4.9, 1.35, 0])
        self.play(phi_s.animate.set_value(self.HIGH), FadeTransform(below, above2), FadeIn(jump, scale=1.5), run_time=1.6)
        slip.set_value(1)
        self.play(speed.animate.set_value(2.0), run_time=0.8)
        self.upto(1)
        self.play(FadeOut(jump), run_time=0.5)
        self.done(1.5)

        # The same picture as a landscape
        self.say("t8")
        gx, gy = np.linspace(-6.3, 6.3, 121), np.linspace(y0 - 2.4, y0 + 2.4, 61)
        land = Terrain(gx, gy, self.height, low="#0f2e45", high=TEAL_D, z_range=(-0.1, 1.5), ribs=(21, 11))
        land.add_updater(lambda m: m.mould(self.height))
        ideal.add_updater(lambda m: m.put([0, y0, 0.05]))
        self.play(FadeOut(VGroup(base, plane, words, above2)), FadeOut(wave), FadeOut(ride), run_time=0.6)
        self.add(land, bunch, ideal)
        self.play(
            appear(land, time_span=(0, 1.2)),
            self.lift.animate.set_value(1),
            self.frame.animate.reorient(-24, 37, 0, [0.2, y0, 0.3], 7.4),
            run_time=2.4,
        )
        phis, ds = separatrix(self.HIGH)
        ring = np.concatenate([np.stack([phis - self.HIGH, ds], 1), np.stack([phis[::-1] - self.HIGH, -ds[::-1]], 1)])
        px, py = sx * ring[:, 0], y0 + sy * ring[:, 1]
        edge = polyline(np.stack([px, py, self.height(px, py) + 0.04], 1), WHITE, 4).apply_depth_test()
        name = caption("bucket", 60).move_to([-4.6, 2.9, 0])
        self.upto(0, 5.0)
        self.play(ShowCreation(edge), Write(name), run_time=1.6)

        # Protons outside the rim drift past it
        rng = np.random.default_rng(3)
        m = 1500
        lost = {"p": np.stack([rng.uniform(-3.2, 3.2, m), rng.uniform(-2, 2, m)], 1)}
        rim = self.energy(PI - 2 * self.HIGH, 0)
        inside = (self.energy(*lost["p"].T) < 1.05 * rim) & (lost["p"][:, 0] > PI - 2 * self.HIGH)
        lost["p"] = lost["p"][~inside]

        def drift(mob, dt):
            x, d = lost["p"].T.copy()
            s0, h = self.HIGH, 2.0 * dt / 3
            for _ in range(3):
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
                x += h * d
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
            back = (x < -3.3) | (np.abs(d) > 2.05)
            x[back], d[back] = -3.2, rng.uniform(0.75, 2.0, back.sum())  # new ones keep coming in
            lost["p"] = np.stack([x, d], 1)
            qx, qy = sx * x, y0 + sy * d
            mob.put(np.stack([qx, qy, self.height(qx, qy) + 0.05], 1))

        outside = Swarm(np.zeros((len(lost["p"]), 3)), WHITE, 0.03, 0.05).add_updater(drift)
        self.upto(0, 8.6)
        self.add(outside)
        self.play(appear(outside), run_time=0.8)
        self.frame.add_ambient_rotation(3 * DEG)
        self.done(1.6)
        for mob in (land, bunch, outside, ideal):
            mob.clear_updaters()
        self.fade_flat()


class E19_Harmonic(ExtScene):
    def construct(self):
        self.ring()
        self.trade()
        self.slow()

    def ring(self):
        """h buckets around a ring, each a hollow in the same wave."""
        self.look(-20, 40, 8.0, [1.6, -0.85, 0])
        self.glide(15, turn=14, tilt=-34, far=1.35)
        R, h = 2.7, 12
        t = self.clock()
        a = np.linspace(0, TAU, 721)

        def turned(u, r, up=0.0):
            """Points on the wave, which travels around with the beam."""
            b = u - 0.35 * t.get_value()
            return np.stack(np.broadcast_arrays(r * np.cos(b), r * np.sin(b), 0.42 * np.cos(h * u) + up), -1)

        radii = np.linspace(R - 0.42, R + 0.42, 9)
        ribbon = Surface(color=TEAL_D, resolution=(len(radii), len(a)), shading=(0.15, 0.1, 0.3))
        ribbon.add_updater(lambda m: m.set_points(turned(a, radii[:, None]).reshape(-1, 3)))
        rim = VGroup(VMobject(), VMobject()).set_stroke(WHITE, 1.5, 0.5).apply_depth_test()

        def trim(m):
            for line, r in zip(m, (radii[0], radii[-1])):
                line.set_points_as_corners(turned(a, r, 0.01))

        rim.add_updater(trim)
        track = Circle(radius=R).set_stroke(GREY_B, 3)
        rng = np.random.default_rng(1)
        per = 70
        blob = rng.normal(0, 1, (h * per, 2)) * [0.045, 0.11]
        lead = np.repeat((np.arange(h) + 0.5) * TAU / h, per)

        swarm = Swarm(np.zeros((h * per, 3)), RED, 0.04, 0.1)
        swarm.add_updater(lambda m: m.put(turned(lead + blob[:, 0], R + blob[:, 1], 0.07)))
        eq = formula(R"f_{\mathrm{RF}} = h \cdot f_{\mathrm{rev}}", 72, h=YELLOW).move_to([4.6, 2.6, 0])
        self.say("n1")
        self.play(ShowCreation(track), run_time=0.8)
        self.play(FadeOut(track, time_span=(0, 0.4)), *(FadeIn(m, time_span=(0.4, 1.2)) for m in (ribbon, rim)), run_time=1.2)
        self.upto(0, 3.4)
        self.play(Write(eq), run_time=1.6)
        self.upto(1)
        self.add(swarm)
        self.play(appear(swarm), run_time=0.8)
        few = formula("h = 12", 60, h=YELLOW).move_to([4.6, 1.2, 0])
        self.play(FadeIn(few), run_time=0.6)
        self.upto(1, 3.6)
        many = VGroup(caption("LHC:", 54), formula(R"h = 35\,640", 66, h=YELLOW)).arrange(RIGHT, buff=0.3).move_to([4.5, -0.3, 0])
        self.play(FadeIn(many, 0.3 * RIGHT), run_time=1.0)
        self.done(1.3)
        self.fade_flat()

    def trade(self):
        """Left, where the ideal proton rides. Right, the bucket that is left for that phase."""
        phi = ValueTracker(PI - 0.02)
        c, w = np.array([-3.7, 0.0, 0]), 5.6
        ax = Axes(
            (0, TAU, PI), (-1.2, 1.2, 1), width=w, height=2.7, axis_config={"include_ticks": False, "stroke_color": GREY_A}
        ).move_to(c)
        wave = ax.get_graph(np.sin).set_stroke(E_COLOR, 5)
        stem = Line().add_updater(
            lambda m: m.set_points_as_corners(
                [ax.c2p(phi.get_value(), 0), ax.c2p(phi.get_value(), math.sin(phi.get_value()))]
            ).set_stroke(WHITE, 5)
        )
        dot = GlowDot(color=WHITE, radius=0.45).add_updater(
            lambda m: m.move_to(ax.c2p(phi.get_value(), math.sin(phi.get_value())))
        )
        eq = Tex(R"\Delta E = q V \sin \varphi_s", font_size=72, t2c={"V": E_COLOR, R"\varphi_s": TEAL_B, "E": P_COLOR}).move_to(
            [-3.7, 2.9, 0]
        )
        self.say("n2")
        self.play(ShowCreation(ax), ShowCreation(wave), run_time=1.0)
        self.add(stem, dot)
        self.play(Write(eq), FadeIn(dot), FadeIn(stem), run_time=1.4)
        self.upto(0, 4.4)
        self.play(phi.animate.set_value(145 * DEG), run_time=2.2)
        foot = np.array([-6.75, ax.c2p(0, 0)[1], 0])
        climb = Arrow(ORIGIN, UP, buff=0, thickness=6).set_color(P_COLOR)
        climb.add_updater(lambda m: m.put_start_and_end_on(foot, foot + max(1.4 * math.sin(phi.get_value()), 0.22) * UP))
        self.play(FadeIn(climb), run_time=0.6)
        self.upto(1, -0.5)

        bc, sx, sy = np.array([3.5, 0.35, 0]), 1.05, 0.98

        def shape(m):
            s0 = min(phi.get_value(), PI - 1e-3)
            if s0 < PI / 2 + 0.02:
                m.set_points_as_corners([bc, bc]).set_stroke(WHITE, 0)
                return
            ph, d = separatrix(s0)
            pts = np.concatenate([np.stack([ph - s0, d], 1), np.stack([ph[::-1] - s0, -d[::-1]], 1)])
            m.set_points_as_corners(on_plane(pts * [sx, sy] + [s0 - PI, 0] * np.array([sx, 1]), bc)).set_stroke(
                WHITE, 4
            ).set_fill(TEAL_E, 0.45)

        shape(bucket := VMobject())
        cross = VGroup(Line(3.4 * LEFT, 3.4 * RIGHT), Line(2.1 * DOWN, 2.1 * UP)).set_stroke(DIM, 1.5).move_to(bc)
        name = label("bucket", 48).move_to([3.5, 2.95, 0])
        self.play(FadeIn(cross), FadeIn(bucket), FadeIn(name), run_time=0.9)
        bucket.add_updater(shape)
        self.upto(1, 1.3)
        self.play(phi.animate.set_value(112 * DEG), run_time=1.4)
        self.play(phi.animate.set_value(90 * DEG), run_time=1.5, rate_func=smooth)
        none = label("no bucket left", 48, RED).move_to(bc + 0.55 * UP).set_backstroke(BLACK, 8)
        self.play(FadeIn(none), run_time=0.5)
        self.upto(2, 0.4)
        self.play(FadeOut(none), run_time=0.3)
        self.play(phi.animate.set_value(178.3 * DEG), run_time=1.7)
        left = [ax, wave, stem, dot, climb]
        offer = Rectangle(11.0, 0.62).set_fill(E_COLOR, 0.85).set_stroke(width=0)
        used = Rectangle(11.0 * 0.485 / 16, 0.62).set_fill(P_COLOR, 1).set_stroke(width=0)
        offer.move_to([0.4, -2.65, 0])
        used.move_to(offer, LEFT)
        o_lab = VGroup(label("LHC offers", 40), Tex(R"16~\mathrm{MV}", font_size=48).set_color(E_COLOR)).arrange(RIGHT, buff=0.25)
        u_lab = VGroup(label("uses", 40), Tex(R"0.5~\mathrm{MV}", font_size=48).set_color(P_COLOR)).arrange(RIGHT, buff=0.25)
        o_lab.next_to(offer, DOWN, buff=0.2)
        u_lab.next_to(used, DOWN, buff=0.2).align_to(offer, LEFT)
        self.upto(2, 4.6)
        self.play(FadeIn(o_lab), GrowFromEdge(offer, LEFT), run_time=1.2)
        self.upto(2, 7.6)
        self.play(FadeIn(u_lab), GrowFromEdge(used, LEFT), run_time=0.9)
        self.done(1.4)
        for m in (*left, bucket):
            m.clear_updaters()
        self.clear_all()

    def slow(self):
        """One proton going around its bucket while the lap counter runs."""
        c = np.array([-3.4, -0.3, 0])
        eq = Tex(
            R"Q_s = \sqrt{\frac{h\, |\eta|\, qV\, |\cos\varphi_s|}{2\pi\, \left(\frac{v}{c}\right)^2 E}}",
            font_size=66,
            t2c={"Q_s": YELLOW, "h": YELLOW, R"\eta": YELLOW, "V": E_COLOR, R"\varphi_s": TEAL_B, "E": P_COLOR, "v": V_COLOR},
        )
        eq.move_to([3.4, 1.7, 0])
        ph, d = separatrix(PI - 0.03)
        k = np.array([0.98, 1.2])
        rim = np.concatenate([np.stack([ph - PI, d], 1), np.stack([ph[::-1] - PI, -d[::-1]], 1)]) * k
        bucket = polyline(on_plane(rim, c), WHITE, 3).set_fill(TEAL_E, 0.25)
        a = ValueTracker(0)
        # A real orbit of the pendulum, not a circle
        x, p, orbit = 1.75, 0.0, []
        for _ in range(4000):
            p -= 0.002 * math.sin(x)
            x += 0.002 * p
            orbit.append((x, p))
            if len(orbit) > 1500 and p < 0 and orbit[-2][1] >= 0:
                break
        orbit = np.array(orbit) * k
        path = polyline(on_plane(orbit, c), RED, 3).set_stroke(opacity=0.5)
        dot = Ball(0.13, RED)

        def move(m):
            i = min(int((a.get_value() % 1) * (len(orbit) - 1)), len(orbit) - 1)
            m.put(on_plane(orbit[i : i + 1], c)[0])

        dot.add_updater(move)
        laps = (
            VGroup(label("laps", 46), Integer(0, font_size=66).set_color(YELLOW))
            .arrange(RIGHT, buff=0.35)
            .move_to([3.0, -1.6, 0])
        )
        laps[1].add_updater(lambda m: m.set_value(int(489 * a.get_value())).next_to(laps[0], RIGHT, buff=0.35))
        self.say("n3")
        self.play(ShowCreation(bucket), run_time=0.8)
        self.add(path, dot)
        self.play(appear(dot), FadeIn(path), run_time=0.5)
        self.upto(0, 2.2)
        self.play(Write(eq), run_time=2.2)
        self.upto(0, 6.4)
        self.play(FadeIn(laps), run_time=0.5)
        self.play(a.animate.set_value(1), run_time=max(self.left() - 1.5, 3), rate_func=linear)
        about = Tex(R"\approx 500", font_size=66).set_color(YELLOW).next_to(laps[1], RIGHT, buff=0.3)
        self.play(FadeIn(about), run_time=0.5)
        self.done(1.6)
        self.clear_all()


class E20_Split(ExtScene):
    """One bunch into two, on the landscape H = v^2/2 + U(x) while U goes from one hollow to two."""

    SX, SY = 1.75, 1.25

    def height(self, x, y):
        s, u = self.s, x / self.SX
        h = 0.5 * (y / self.SY) ** 2 - (1 - s) * np.cos(u) + 0.5 * s * np.cos(2 * u) + 1 - 0.5 * s
        return 1.55 * np.tanh(h / 1.35)

    def construct(self):
        n, slow = 2600, 70
        state, done_t, total = {"p": disc(n, 0.92, 5)}, [0.0], ValueTracker(0)
        self.s = 0.0

        def advance(m):
            dt = 0.05
            x, v = state["p"].T.copy()
            while done_t[0] < total.get_value() - 1e-9:
                s = clip(done_t[0] / slow, 0, 1)
                v += dt / 2 * (-(1 - s) * np.sin(x) + s * np.sin(2 * x))
                x += dt * v
                v += dt / 2 * (-(1 - s) * np.sin(x) + s * np.sin(2 * x))
                done_t[0] += dt
            state["p"], self.s = np.stack([x, v], 1), clip(done_t[0] / slow, 0, 1)
            px, py = x * self.SX, v * self.SY
            m.put(np.stack([px, py, self.height(px, py) + 0.05], 1))

        self.look(-18, 45, 7.6, [0, -0.1, 0.35])
        land = Terrain(
            np.linspace(-PI, PI, 121) * self.SX,
            np.linspace(-2.5, 2.5, 61),
            self.height,
            low="#0f2e45",
            high=TEAL_D,
            z_range=(-0.1, 1.55),
            ribs=(19, 11),
        )
        bunch = Swarm(np.zeros((n, 3)), RED, 0.036, 0.07).add_updater(advance)
        land.add_updater(lambda m: m.mould(self.height))
        words = caption("arrival time", 40, GREY_A).move_to([1.2, -3.55, 0])
        self.say("w1")
        self.add(land, bunch)
        self.play(appear(land, bunch), run_time=1.0)
        self.play(FadeIn(words), total.animate.set_value(3), run_time=1.0, rate_func=linear)
        need = formula(R"25~\mathrm{ns}", 66, YELLOW).move_to([5.6, 3.2, 0])
        self.upto(0, 5.2)
        self.play(Write(need), run_time=0.8)
        self.upto(1)
        self.frame.add_ambient_rotation(1.6 * DEG)
        self.play(
            FadeOut(need, time_span=(0, 0.6)), total.animate.set_value(slow + 7), run_time=self.left(2) - 0.6, rate_func=linear
        )
        for m in (bunch, land):
            m.clear_updaters()
        self.fade_flat(0.6)
        self.count()

    def count(self):
        """1, 3, 6, 12 bunches, drawn as rows."""
        self.upto(2, -0.2)
        counts, wide = (1, 3, 6, 12), 10.5
        rows = VGroup(
            *(
                VGroup(
                    *(
                        Ellipse(width=0.72 * wide / k, height=0.75)
                        .move_to([(i + 0.5) / k * wide - wide / 2 - 0.8, y, 0])
                        .set_fill(interpolate_color(BLACK, RED, 0.75), 1)
                        .set_stroke(WHITE, 1.5)
                        for i in range(k)
                    )
                )
                for k, y in zip(counts, (2.4, 0.9, -0.6, -2.1))
            )
        )
        nums = VGroup(*(Integer(k, font_size=60).move_to([5.8, r.get_y(), 0]) for k, r in zip(counts, rows)))
        nums[-1].set_color(YELLOW)
        self.play(FadeIn(rows[0]), FadeIn(nums[0]), run_time=0.5)
        beat = max(self.left() / 3, 1.0)
        for a, b, na, nb in zip(rows[:-1], rows[1:], nums[:-1], nums[1:]):
            each = len(b) // len(a)
            self.play(*(TransformFromCopy(a[i // each], b[i]) for i in range(len(b))), TransformFromCopy(na, nb), run_time=0.8)
            self.wait(max(beat - 0.8, 0.05))
        self.done(1.6)
        self.clear_all()
