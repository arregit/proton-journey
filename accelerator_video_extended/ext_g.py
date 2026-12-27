"""Part 7: instabilities, first half. Wakes and impedance, Robinson, coupled bunches, head and tail."""

from kit3d import *
from long_c import L20_Instability


class E21_Wakes(ExtScene):
    def construct(self):
        self.alone()
        self.pipe()
        self.ohm()

    def alone(self):
        self.say("y0")
        self.map_stop(2, "Super Proton Synchrotron", ("6.9 km around", R"26 GeV $\to$ 450 GeV"), run_time=3.4)
        self.upto(1, -0.55)
        self.leave_map()
        self.look(-30, 68, 6.4)
        rng = np.random.default_rng(2)
        pts = rng.normal(0, 1, (1500, 3)) * [1.45, 0.5, 0.5]
        cloud = Swarm(pts, RED, 0.05, 0.1)
        hero = np.array([0.35, -1.0, 0.45])
        one = Ball(0.14, WHITE, 0.6).put(hero)
        self.play(appear(cloud), appear(one), run_time=0.8)
        self.frame.add_ambient_rotation(3 * DEG)
        # The protons nearest to seven spots spread around it
        aims = hero + 1.25 * np.array([[math.cos(a), 0.3, math.sin(a)] for a in TAU * (np.arange(7) + 0.3) / 7])
        away = np.array([pts[np.linalg.norm(pts - a, axis=1).argmin()] for a in aims])
        push = Arrows(7, YELLOW, 4, 0.2, self.frame)
        ends = hero - 0.3 * (hero - away) / np.linalg.norm(hero - away, axis=1)[:, None]
        grow = ValueTracker(0)
        push.add_updater(lambda m: m.put(away, away + max(grow.get_value(), 0.01) * (ends - away)))
        self.upto(None, -3.0)
        self.add(push)
        self.play(grow.animate.set_value(1), run_time=1.4)
        self.done(1.2)
        self.fade_flat()

    def pipe(self):
        """A bunch drags its mirror charge along the wall, and leaves a ringing field behind in a cavity."""
        self.look(-22, 66, 7.2, 0.2 * RIGHT)
        self.glide(20, turn=-36, far=1.2)
        R, xc, half, deep, v = 1.0, 0.9, 0.95, 1.15, 3.6
        t, cav, wobble = self.clock(), ValueTracker(0), ValueTracker(0)
        starts = {"t": []}  # the moments at which each bunch enters on the left
        xs = np.array([-8, xc - half, xc - half, xc + half, xc + half, 18])
        inside = np.array([0, 0, 1, 1, 0, 0])

        def wall(x):
            return R + deep * cav.get_value() * (np.abs(x - xc) < half)

        pipe = Glass(sweep(xs, R + 0 * xs), GREY_B, 0.13)
        pipe.add_updater(lambda m: m.mould(sweep(xs, R + deep * cav.get_value() * inside)))
        hoops = VGroup(*(VMobject().set_stroke(GREY_B, 2, 0.6) for _ in range(6))).apply_depth_test()
        u = np.linspace(0, TAU, 61)

        def rims(m):
            for ring, x, k in zip(m, xs, inside):
                r = R + deep * cav.get_value() * k
                ring.set_points_as_corners(np.stack([x + 0 * u, r * np.cos(u), r * np.sin(u)], 1))

        hoops.add_updater(rims)
        rng = np.random.default_rng(1)
        n, slots = 420, 4
        blob = rng.normal(0, 1, (n, 3)) * [0.42, 0.16, 0.16]
        turn = rng.uniform(0, TAU, n)

        def places():
            now = t.get_value()
            return [(-8.6 + v * (now - s)) if 0 <= now - s < 26 / v else None for s in (starts["t"] + [1e9] * slots)[:slots]]

        def beam(m):
            pts = []
            for k, x in enumerate(places()):
                if x is None:
                    pts.append(np.tile(AWAY, (n, 1)))
                    continue
                side = 0.0
                if k > 0 and x > xc:
                    side = wobble.get_value() * 0.42 * math.sin(2.6 * (x - xc)) * min(1, (x - xc) / 0.8)
                pts.append(blob + [x, side, 0.4 * side])
            m.put(np.concatenate(pts))

        def image(m):
            pts = []
            for x in places():
                if x is None:
                    pts.append(np.tile(AWAY, (n, 1)))
                    continue
                at = x + 1.15 * blob[:, 0]
                r = wall(at)
                pts.append(np.stack([at, r * np.cos(turn), r * np.sin(turn)], 1))
            m.put(np.concatenate(pts))

        bunches = Swarm(np.zeros((slots * n, 3)), RED, 0.045, 0.1).add_updater(beam)
        mirror = Swarm(np.zeros((slots * n, 3)), BLUE, 0.04, 0.12).add_updater(image)

        self.say("y1")
        starts["t"] = [t.get_value() + s for s in (0.6, 3.6, 6.6)]
        self.add(bunches, mirror, pipe, hoops)
        self.play(FadeIn(pipe), FadeIn(hoops), run_time=0.8)
        self.upto(0, 3.4)
        eq = formula(
            R"I_{\mathrm{wall}} = -I_{\mathrm{beam}}", 64, **{R"I_{\mathrm{wall}}": BLUE, R"I_{\mathrm{beam}}": RED}
        ).move_to([-3.6, 3.0, 0])
        self.play(Write(eq), run_time=1.4)
        self.upto(1, -0.4)
        self.play(FadeOut(eq), run_time=0.4)
        # The first bunch crosses the cavity early in this beat, and the second one early in the next
        now, cross = t.get_value(), (8.6 + xc) / v
        fresh = [now + 2.6 - cross, now + self.left(2) + 1.0 - cross]
        starts["t"] = fresh + starts["t"][-1:]  # the last one is still on its way out
        hits = [s + cross for s in fresh]
        spots = [np.array([0.0, a, b]) for a, b in ((0, 1.45), (0, -1.45), (1.45, 0), (-1.45, 0), (0, 0.72), (0, -0.72))]

        def field(m):
            f = sum(
                math.exp(-0.13 * (t.get_value() - h)) * math.sin(5.0 * (t.get_value() - h)) for h in hits if t.get_value() > h
            )
            reach = np.array([0.8 * clip(f, -1, 1), 0, 0])
            mid = np.array([[xc, 0, 0]]) + spots
            m.put(mid - reach, mid + reach)
            m.set_opacity(min(1, 4 * abs(f)))

        ring = Arrows(6, YELLOW, 5, 0.26, self.frame).add_updater(field)
        self.play(cav.animate.set_value(1), run_time=1.2)
        self.add(ring)
        wake = caption("wake", 60, YELLOW).move_to([1.2, 3.35, 0])
        self.upto(1, 5.4)
        self.play(Write(wake), run_time=0.8)
        wobble.set_value(1)
        self.done(1.9)
        self.fade_flat()

    def ohm(self):
        eq = Tex(R"V = -Z\, I", font_size=120, t2c={"V": YELLOW, "Z": TEAL_B, "I": RED}).move_to(1.7 * UP)
        parts = [eq["V"][0], eq["-"][0], eq["Z"][0], eq["I"][0]]
        words = VGroup(label("wake voltage", 42, YELLOW), label("impedance", 42, TEAL_B), label("beam current", 42, RED))
        for w, part, dx in zip(words, (parts[0], parts[2], parts[3]), (-1.2, 0.0, 1.5)):
            w.next_to(part, DOWN, buff=0.45).shift(dx * RIGHT)
        self.say("y1b")
        self.upto(0, 1.6)
        self.play(Write(eq), run_time=1.6)
        self.play(LaggedStartMap(FadeIn, words, lag_ratio=0.5), run_time=1.8)
        self.upto(1)
        pays = label("the beam pays", 48, ORANGE).next_to(eq, UP, buff=0.35)
        self.play(Indicate(parts[1], color=ORANGE, scale_factor=1.8), parts[1].animate.set_color(ORANGE), run_time=1.0)
        self.play(FadeIn(pays, 0.2 * UP), run_time=0.7)
        self.upto(2, -0.1)
        full = Tex(R"V(f) = -Z(f)\, I(f)", font_size=78, t2c={"V": YELLOW, "Z": TEAL_B, "I": RED, "-": ORANGE}).to_edge(
            UP, buff=0.4
        )
        ax = Axes((0, 10, 1), (0, 1.15, 1), width=11.5, height=3.6, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        ax.move_to(1.0 * DOWN)

        def z_of(f):
            return 0.9 / (1 + ((f - 2.6) / 0.09) ** 2) + 0.55 / (1 + ((f - 4.9) / 0.07) ** 2) + 0.3 / (1 + ((f - 7.2) / 1.7) ** 2)

        curve = polyline([ax.c2p(f, z_of(f)) for f in np.linspace(0, 10, 900)], TEAL_B, 5)
        labs = VGroup(
            label("frequency", 38).next_to(ax.x_axis.get_right(), DOWN, buff=0.2).shift(0.9 * LEFT),
            Tex("Z", font_size=54).set_color(TEAL_B).next_to(ax.y_axis, LEFT, buff=0.2),
        )
        names = VGroup(
            label("cavities", 42, TEAL_B).move_to(ax.c2p(3.75, 0.85)),
            label("rest of the pipe", 42, TEAL_B).move_to(ax.c2p(7.6, 0.45)),
        )
        self.play(FadeOut(words), FadeOut(pays), ReplacementTransform(eq, full), ShowCreation(ax), FadeIn(labs), run_time=0.9)
        self.play(ShowCreation(curve), run_time=1.6, rate_func=linear)
        self.play(FadeIn(names, lag_ratio=0.5), run_time=0.9)
        self.done(1.5)
        self.clear_all()


class E22_Robinson(ExtScene):
    """One bunch wobbling in its bucket. What it loses in the cavity depends on how fast it goes round.

    The state is x (lateness) and d (extra energy). Above transition a proton with d > 0 has a lower
    lap rate, so it sees the cavity's resonance curve at f0 - c d. It loses more where that curve is higher.
    """

    WIDTH, SHIFT, GAIN = 0.55, 0.42, 0.33

    def z_of(self, f):
        return 1 / (1 + ((f - self.peak.get_value()) / self.WIDTH) ** 2)

    def construct(self):
        self.peak, power = ValueTracker(-0.55), ValueTracker(0)
        th = -22
        side = rotate_vector(RIGHT, th * DEG)
        self.look(th, 50, 7.6, 2.7 * side + 0.2 * OUT)
        self.glide(33, turn=36, tilt=-16)
        sx, sy = 1.15, 1.2

        def height(x, y):
            h = 0.5 * (y / sy) ** 2 + 1 - np.cos(np.clip(x / sx, -PI, PI))
            return 1.6 * np.tanh(h / 1.6)

        land = Terrain(
            np.linspace(-2.7, 2.7, 61),
            np.linspace(-2.5, 2.5, 57),
            height,
            low="#0f2e45",
            high=TEAL_D,
            z_range=(-0.1, 1.6),
            ribs=(13, 13),
        )
        state = {"q": np.array([0.99, 0.05]), "trail": [], "push": 0.0, "shown": 1.0}
        blob = disc(420, 0.24, 1)

        def spot(q, up=0.06):
            p = np.asarray(q, dtype=float) * [sx, sy]
            return np.column_stack([p, height(p[..., 0], p[..., 1]) + up]) if p.ndim > 1 else np.array([*p, height(*p) + up])

        def step(m, dt):
            x, d = state["q"]
            push = min(dt, state["push"])  # seconds of a gentle push that are left
            state["push"] -= push
            d += 0.7 * push
            if max(abs(x * sx) / 2.7, abs(d * sy) / 2.5) > 1:  # over the edge, where it flies on and fades
                state["shown"] = max(state["shown"] - 3 * dt, 0)
                m.show(state["shown"])
                state["trail"] = state["trail"][8:]
                if state["shown"] == 0:
                    return
            for _ in range(10):
                h = 2.3 * dt / 10
                lost = self.z_of(-self.SHIFT * d) - self.z_of(0.0)
                d += h * (-math.sin(x) - power.get_value() * lost)
                x += h * d
            state["q"] = np.array([x, d])
            state["trail"] = (state["trail"] + [state["q"]])[-int(2.2 / max(dt, 1e-3)) :] if dt > 0 else state["trail"]
            m.put(spot(blob + state["q"]))

        bunch = Swarm(spot(blob + state["q"]), RED, 0.038, 0.1).add_updater(step)
        tail = VMobject().add_updater(
            lambda m: m.set_points_as_corners(
                spot(np.array(state["trail"][-400:] if len(state["trail"]) > 1 else [state["q"]] * 2), 0.05)
            ).set_stroke(YELLOW, 3, 0.8)
        )
        up_lab = pointer(R"\text{extra energy}", GREY_A, lambda: np.array([-0.2, 2.9, 1.95]), self.frame, 40)
        late = pointer(R"\text{late}", GREY_A, lambda: np.array([2.9, -1.3, 1.7]), self.frame, 40)

        # Fixed panel: the resonance curve, and where the bunch's rhythm sits on it
        ax = Axes((-2, 2, 1), (0, 1.15, 1), width=5.4, height=3.0, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        ax.move_to([3.9, -0.3, 0])
        ax.y_axis.set_opacity(0)
        f_lab = caption("lap rate", 38).move_to([5.7, -2.2, 0])
        curve = VMobject().set_stroke(TEAL_B, 5)
        curve.add_updater(lambda m: m.set_points_as_corners([ax.c2p(f, self.z_of(f)) for f in np.linspace(-2, 2, 200)]))
        beat = lambda: -self.SHIFT * state["q"][1]
        needle, loss = VMobject().set_stroke(RED, 3, 0.8), VMobject().set_stroke(ORANGE, 11)
        needle.add_updater(lambda m: m.set_points_as_corners([ax.c2p(beat(), 0), ax.c2p(beat(), 1.12)]))
        loss.add_updater(lambda m: m.set_points_as_corners([ax.c2p(beat(), 0), ax.c2p(beat(), self.z_of(beat()))]))
        centre = DashedLine(ax.c2p(0, 0), ax.c2p(0, 1.12)).set_stroke(GREY_B, 1.5)
        l_lab = caption("energy lost", 38, ORANGE).move_to([5.6, 2.0, 0])
        for part in (ax, curve, needle, loss, centre):
            part.fix_in_frame()

        self.say("y2r")
        self.play(FadeIn(land), run_time=0.9)
        self.add(bunch, tail)
        self.play(appear(bunch), FadeIn(up_lab), FadeIn(late), run_time=0.7)
        self.upto(0, 5.4)
        slow = formula(R"\text{more energy} \Rightarrow \text{slower laps}", 48).move_to([3.6, 2.9, 0])
        self.play(ShowCreation(ax.x_axis), FadeIn(centre), FadeIn(needle), FadeIn(f_lab), Write(slow), run_time=1.4)
        self.upto(1)
        self.play(FadeIn(curve), FadeOut(slow), run_time=0.8)
        name = caption("cavity tuned below", 46, GREEN).move_to([3.7, 3.1, 0])
        self.play(Write(name), run_time=0.8)
        self.upto(1, 3.4)
        self.play(FadeIn(loss), FadeIn(l_lab), power.animate.set_value(self.GAIN * 2.2), run_time=0.8)
        dies = caption("wobble dies", 46, GREEN).move_to([3.9, -3.1, 0])
        self.upto(2, -2.6)
        self.play(Write(dies), run_time=0.8)
        self.upto(2)
        power.set_value(0)
        state["push"] = 0.5
        above = caption("cavity tuned above", 46, RED).move_to(name)
        self.play(
            self.peak.animate.set_value(0.55),
            FadeOut(name, time_span=(0, 0.4)),
            FadeIn(above, time_span=(0.4, 1.0)),
            FadeOut(dies),
            run_time=1.3,
        )
        power.set_value(self.GAIN * 1.35)
        self.upto(2, 5.2)
        grows = caption("Robinson instability", 50, RED).move_to([3.9, -3.1, 0])
        self.upto(None, -4.6)
        self.play(Write(grows), run_time=1.0)
        self.done(1.5)
        for m in self.mobjects:
            m.clear_updaters()
        self.fade_flat()


class E23_CoupledBunches(ExtScene, L20_Instability):
    def construct(self):
        self.patterns()
        self.feedback()

    def patterns(self):
        """M bunches on a ring. Height stands for how far each one is off its ideal energy."""
        M, R, w = 8, 2.75, 4.2
        self.look(-12, 60, 7.6, 1.8 * RIGHT + 0.1 * OUT)
        self.glide(26, turn=-16, tilt=-40, far=1.3)
        t = self.clock()
        modes = [ValueTracker(0) for _ in range(4)]
        chain, mix = ValueTracker(0), ValueTracker(0)
        spin = 0.22

        def lift(u):
            """Height of the pattern a fraction u of the way around the ring."""
            return sum(a.get_value() * np.cos(TAU * n * u + w * t.get_value()) for n, a in enumerate(modes))

        def off(k):
            grown = clip(chain.get_value() - k, 0, 1)
            return lift(k / M) + mix.get_value() * 0.42 * grown * math.sin(w * t.get_value() - 0.9 * k)

        def on_ring(u, z):
            a = spin * t.get_value() - TAU * u  # bunch k + 1 runs behind bunch k, where the wake of k can reach it
            return np.stack([R * np.cos(a), R * np.sin(a), z + 0 * a], -1)

        ring = Circle(radius=R).set_stroke(GREY_B, 3).apply_depth_test()
        rng = np.random.default_rng(3)
        n = 150
        blob = rng.normal(0, 1, (n, 3)) * [0.13, 0.1, 0.1]
        beam = Swarm(np.zeros((M * n, 3)), RED, 0.045, 0.14)
        beam.add_updater(lambda m: m.put(np.concatenate([blob + on_ring(np.array(k / M), off(k)) for k in range(M)])))
        stems = VGroup(*(VMobject() for _ in range(M)))

        def drop(m):
            for k, line in enumerate(m):
                line.set_points_as_corners([on_ring(np.array(k / M), 0.0), on_ring(np.array(k / M), off(k))]).set_stroke(
                    WHITE, 2, 0.6
                )

        stems.add_updater(drop)
        wakes = VGroup(*(VMobject() for _ in range(M)))

        def ripple(m):
            v = np.linspace(0.14, 0.86, 50)
            for k, line in enumerate(m):
                on = mix.get_value() * clip(chain.get_value() - k, 0, 1)
                z = 0.16 * on * np.sin(TAU * 5 * v - 9 * t.get_value()) * (1.1 - v)
                line.set_points_as_corners(on_ring((k + v) / M, z)).set_stroke(YELLOW, 3, on)

        wakes.add_updater(ripple)
        wave = VMobject().set_stroke(YELLOW, 4)
        wave.add_updater(lambda m: m.set_points_as_corners(on_ring(np.linspace(0, 1, 240), lift(np.linspace(0, 1, 240)))))

        self.say("y2")
        self.play(ShowCreation(ring), run_time=0.8)
        self.add(stems, wakes, beam)
        self.play(appear(beam), run_time=0.6)
        mix.set_value(1)
        self.play(chain.animate.set_value(2.2), run_time=max(self.left(1) - 0.3, 2), rate_func=linear)
        closed = caption("closed loop", 50, YELLOW).move_to([4.8, 2.9, 0])
        self.play(chain.animate.set_value(M + 1), run_time=3.6, rate_func=linear)
        self.play(Write(closed), run_time=0.8)
        self.upto(2)
        self.play(mix.animate.set_value(0), FadeOut(closed), run_time=0.8)
        eq = formula(R"\Delta\varphi = 2\pi\, {n \over M}", 76, n=YELLOW, M=RED).move_to([4.4, 2.5, 0])
        size = formula("M = 8", 56, M=RED).move_to([4.7, 0.9, 0])
        n_lab = formula("n =", 72, n=YELLOW).move_to([4.4, -0.4, 0])
        num = Integer(0, font_size=72).set_color(YELLOW).fix_in_frame().next_to(n_lab, RIGHT, buff=0.25)
        self.add(wave, beam)
        self.play(FadeIn(wave), modes[0].animate.set_value(0.55), FadeIn(n_lab), FadeIn(num), run_time=0.9)
        self.upto(2, 2.9)
        self.play(FadeIn(size), run_time=0.6)
        self.upto(2, 4.2)
        num.set_value(1)
        self.play(modes[0].animate.set_value(0), modes[1].animate.set_value(0.55), run_time=0.9)
        self.play(Write(eq), run_time=1.4)
        self.upto(2, 7.4)
        num.set_value(2)
        self.play(modes[1].animate.set_value(0), modes[2].animate.set_value(0.55), run_time=0.9)
        self.upto(2, 9.6)
        num.set_value(3)
        self.play(modes[2].animate.set_value(0), modes[3].animate.set_value(0.55), run_time=0.9)
        self.upto(3)
        # A bit of every pattern to begin with. Only one of them grows
        marks = (
            VGroup(*(formula(f"n = {k}", 52, n=YELLOW) for k in range(4)))
            .arrange(DOWN, buff=0.35)
            .move_to([4.2, -0.6, 0])
            .fix_in_frame()
        )
        ways = VGroup(
            *(
                Arrow(0.28 * DOWN, 0.28 * UP, buff=0, thickness=5).set_color(RED)
                if k == 3
                else Arrow(0.28 * UP, 0.28 * DOWN, buff=0, thickness=5).set_color(GREEN)
                for k in range(4)
            )
        )
        for way, mark in zip(ways, marks):
            way.next_to(mark, RIGHT, buff=0.4).fix_in_frame()
        self.play(
            FadeOut(VGroup(size, n_lab, num), time_span=(0, 0.4)),
            FadeIn(marks, time_span=(0.4, 0.9)),
            *(m.animate.set_value(v) for m, v in zip(modes, (0.3, 0.32, 0.3, 0.16))),
            run_time=0.9,
        )
        self.play(
            FadeIn(ways), *(m.animate.set_value(v) for m, v in zip(modes, (0, 0, 0, 0.95))), run_time=max(self.left() - 0.3, 2.4)
        )
        self.done(1.5)
        for m in (beam, stems, wakes, wave):
            m.clear_updaters()
        self.fade_flat()


class E24_HeadTail(ExtScene):
    def construct(self):
        self.sideways()
        self.head_tail()
        self.swings()

    def sideways(self):
        """An off-centre bunch and its uneven mirror charge, then the kick it hands on."""
        R = 1.55
        self.look(62, 76, 6.6)
        rng = np.random.default_rng(5)
        n = 700
        blob = rng.normal(0, 1, (n, 3)) * [0.55, 0.16, 0.16]
        off = ValueTracker(0)
        far, spread = rng.normal(0, 0.62, 1100), rng.uniform(0, 1, 1100)

        def charge(m):
            # Angles drawn from the exact charge density on a round pipe, (1 - q^2) / (1 + q^2 - 2 q cos a)
            q = off.get_value() / R
            a = 2 * np.arctan((1 - q) / (1 + q) * np.tan(PI * (spread - 0.5)))
            m.put(np.stack([far, R * np.cos(a), R * np.sin(a)], 1))

        bunch = Swarm(blob, RED, 0.045, 0.1).add_updater(lambda m: m.put(blob + [0, off.get_value(), 0]))
        mirror = Swarm(np.zeros((1100, 3)), BLUE, 0.04, 0.14).add_updater(charge)
        pipe = tube(R, 5.0, GREY_B, 0.12, 7)
        self.say("y4a")
        self.add(bunch, mirror, pipe)
        self.play(FadeIn(pipe), appear(bunch, mirror), run_time=0.9)
        self.frame.add_ambient_rotation(2 * DEG)
        self.upto(0, 2.2)
        self.play(off.animate.set_value(0.72), run_time=1.6)
        near = caption("stronger on the near side", 44, BLUE).to_edge(UP, buff=0.5)
        self.upto(0, 4.2)
        self.play(Write(near), run_time=0.9)
        self.upto(1, -0.2)
        for m in (bunch, mirror):
            m.clear_updaters()
        self.fade_flat()

        # Two bunches seen from above in the frame that moves with them. The second is driven by the first
        self.look(0, 30, 6.8)
        t = self.clock()
        w, x1, x2, v = 3.3, 3.6, -1.6, 2.4
        width, grow = 1.75, 0.16

        def first(s):
            return 0.35 * np.cos(w * s)

        def second(s):
            s = np.maximum(s, 0)
            return 0.35 * grow * w * s * np.sin(w * s)

        pair = Swarm(np.zeros((2 * n, 3)), RED, 0.045, 0.1)
        pair.add_updater(
            lambda m: m.put(np.concatenate([blob + [x1, first(t.get_value()), 0], blob + [x2, second(t.get_value()), 0]]))
        )
        trails = VGroup(VMobject(), VMobject())

        def draw(m):
            s = np.linspace(0, 3.2, 120)
            for line, f, x, c in zip(m, (first, second), (x1, x2), (YELLOW, ORANGE)):
                back = np.minimum(s, t.get_value())
                line.set_points_as_corners(np.stack([x - v * back, f(t.get_value() - back), 0 * s], 1)).set_stroke(c, 3, 0.8)

        trails.add_updater(draw)
        kick = Arrows(1, YELLOW, 7, 0.3, self.frame)
        kick.add_updater(
            lambda m: m.put(
                [[x2, second(t.get_value()), 0.3]], [[x2, second(t.get_value()) + 1.1 * math.cos(w * t.get_value()), 0.3]]
            )
        )
        walls = Group(*(block([15, 0.06, 0.7], GREY_C, [0, s * width, 0], 0.6) for s in (-1, 1)))
        z_perp = formula(R"Z_\perp(f)", 66, Z=TEAL_B).move_to([-5.4, 3.0, 0])
        self.add(walls, trails, pair, kick)
        self.play(FadeIn(walls), appear(pair), FadeIn(trails), FadeIn(kick), FadeIn(z_perp), run_time=0.7)
        self.done(1.3)
        for m in (pair, trails, kick):
            m.clear_updaters()
        self.fade_flat()

    def head_tail(self):
        rng = np.random.default_rng(4)
        n = 1700
        x, v, y, z = rng.normal(0, 1, (4, n))
        t, amp, flip = self.clock(), ValueTracker(0), ValueTracker(0)
        self.look(-16, 70, 6.8, 0.2 * OUT)

        def shape(size=1.0):
            a = flip.get_value()
            return 1.35 * size * (x * math.cos(a) + v * math.sin(a))

        def points():
            along = shape()
            lag = np.clip((1.5 - along) / 3.0, 0, 1.5)
            return np.stack([along, 0.24 * y, 0.24 * z + amp.get_value() * lag * math.sin(4.2 * t.get_value())], 1)

        tint = np.where((x > 0)[:, None], color_to_rgb(YELLOW), color_to_rgb(RED))
        bunch = Swarm(points(), RED, 0.045, 0.09).tint(tint).add_updater(lambda m: m.put(points()))
        head, tail = caption("head", 50, YELLOW).move_to([3.6, 2.7, 0]), caption("tail", 50, RED).move_to([-3.6, 2.7, 0])
        go = Arrow(0.9 * LEFT, 0.9 * RIGHT).set_color(GREY_A).move_to([0, 2.7, 0]).fix_in_frame()
        self.say("y4")
        self.add(bunch)
        self.play(appear(bunch), run_time=0.7)
        self.play(FadeIn(head), FadeIn(tail), FadeIn(go), run_time=0.7)
        self.play(amp.animate.set_value(1.25), run_time=max(self.left(1) - 0.3, 1.5))
        self.upto(1, 1.0)
        turn = (
            VGroup(arc_arrow([2.7, -2.0, 0], [-2.7, -2.0, 0], -0.5), arc_arrow([-2.7, -2.6, 0], [2.7, -2.6, 0], 0.5))
            .set_color(GREY_A)
            .fix_in_frame()
        )
        self.play(amp.animate.set_value(0.35), flip.animate.set_value(PI), ShowCreation(turn, lag_ratio=0), run_time=3.2)
        self.play(amp.animate.set_value(1.25), FadeOut(turn), run_time=1.4)
        self.upto(2, -0.5)
        bunch.clear_updaters()
        self.play(vanish(bunch), FadeOut(VGroup(head, tail, go)), run_time=0.45)

        # Standing patterns with zero, one and two still points
        self.look(-10, 80, 8.0)
        flip.set_value(0)
        few = 900
        long = 2.7 * (np.arange(few) / few * 2 - 1)
        body = np.sqrt(np.clip(1 - (long / 2.75) ** 2, 0, 1))
        shapes = [lambda u: 0.5 + 0 * u, lambda u: 0.85 * np.sin(PI * u / 2 * 0.98), lambda u: 0.85 * np.cos(PI * u * 0.98)]
        rows, marks, nodes = Group(), VGroup(), Group()
        for k, (f, up, still) in enumerate(zip(shapes, (2.45, 0.0, -2.45), ((), (0,), (-0.51, 0.51)))):

            def where(f=f, up=up, k=k):
                return np.stack(
                    [long + 0.6, 0.2 * body * y[:few], up + 0.2 * body * z[:few] + f(long / 2.7) * math.sin(4.2 * t.get_value())],
                    1,
                )

            row = Swarm(where(), RED, 0.045, 0.09).tint(blend(RED, YELLOW, (long + 2.7) / 5.4))
            row.where = where
            rows.add(row.add_updater(lambda m: m.put(m.where())))
            marks.add(caption(f"mode {k}", 50).move_to([-5.6, 0.92 * up, 0]))
            nodes.add(Group(*(Ball(0.1, WHITE, 0.6).put([0.6 + 2.7 * s, 0, up]) for s in still)))
        self.add(rows[0])
        self.play(appear(rows[0]), FadeIn(marks[0]), run_time=0.6)
        self.upto(2, 2.6)
        self.add(rows[1])
        self.play(appear(rows[1]), FadeIn(marks[1]), run_time=0.6)
        self.upto(2, 5.4)
        self.play(appear(*nodes[1]), run_time=0.5)
        self.upto(2, 7.2)
        self.add(rows[2])
        self.play(appear(rows[2]), FadeIn(marks[2]), run_time=0.6)
        self.play(appear(*nodes[2]), run_time=0.5)
        self.done(1.4)
        for m in rows:
            m.clear_updaters()
        self.fade_flat()

    def swings(self):
        """A swing pushed along its velocity grows, and one pushed against it dies."""
        self.look(-10, 80, 7.8, 0.35 * IN)
        s = ValueTracker(0)
        length, top, turns = 3.0, 2.1, 5
        x0 = (-3.3, 3.3)
        cols = (RED, GREEN)

        def angle(k):
            u = s.get_value()
            size = 0.1 + 0.62 * u if k == 0 else 0.72 - 0.62 * u
            return size * math.sin(TAU * turns * u)

        def seat(k):
            a = angle(k)
            return np.array([x0[k] + length * math.sin(a), 0, top - length * math.cos(a)])

        bars = Group(*(Prism(2.6, 0.35, 0.16, color=GREY_D, shading=SOFT).move_to([x, 0, top + 0.08]) for x in x0))
        rods = VGroup(VMobject(), VMobject())
        balls = Group(*(Ball(0.26, c) for c in cols))

        def hang(m):
            for k, rod in enumerate(m):
                rod.set_points_as_corners([[x0[k], 0, top], seat(k)]).set_stroke(GREY_A, 4)

        def carry(m):
            for k, ball in enumerate(m):
                ball.put(seat(k))

        rods.add_updater(hang)
        balls.add_updater(carry)
        push = Arrows(2, YELLOW, 7, 0.3, self.frame)

        def shove(m):
            f = 1.0 * math.cos(TAU * turns * s.get_value())
            ends = [seat(k) + np.array([0, 0, -0.55]) for k in range(2)]
            m.put(ends, [e + np.array([f * w, 0, 0]) for e, w in zip(ends, (1, -1))])

        push.add_updater(shove)
        words = VGroup(
            caption("push ahead: grows", 46, RED).move_to([-3.3, 3.3, 0]),
            caption("push behind: dies", 46, GREEN).move_to([3.3, 3.3, 0]),
        )
        self.say("y4b")
        self.play(FadeIn(bars), FadeIn(rods), appear(balls), run_time=0.8)
        self.add(push)
        self.play(FadeIn(words[0]), FadeIn(push), run_time=0.6)
        eq = formula(
            R"{\Delta Q \over Q} = \xi\, {\Delta p \over p}", 68, **{R"\xi": YELLOW, "Q": RED, R"\Delta p": ORANGE}
        ).move_to([0, -2.95, 0])
        T = self.left() - 0.2
        self.play(
            s.animate.set_value(1),
            FadeIn(words[1], time_span=(3.2, 3.8)),
            Write(eq, time_span=(T - 3.4, T - 1.8)),
            run_time=T,
            rate_func=linear,
        )
        self.done(1.3)
        for m in (rods, balls, push):
            m.clear_updaters()
        self.fade_flat()
