"""Part 1: the question, the source, the first push, the linac and why its bunches hold together."""

from kit3d import *
from long_a import L01_Hook, L05_Stability
from scenes_a import S02_Push, lightning, plate


class E01_Hook(ExtScene, L01_Hook):
    def race(self):
        x0, x1 = -5.0, 5.8
        tracks = VGroup(*(Line(x0 * RIGHT, x1 * RIGHT) for _ in range(2)))
        tracks.arrange(DOWN, buff=1.6).set_stroke(GREY_C, 2).set_x((x0 + x1) / 2)
        light = GlowDot(tracks[0].get_start(), color=YELLOW, radius=0.6)
        proton = get_proton().move_to(tracks[1].get_start())
        names = VGroup(label("light", 42, YELLOW), label("proton", 42, RED))
        for n, tr in zip(names, tracks):
            n.next_to(tr, LEFT, buff=0.35)
        dist, unit = Integer(0, font_size=60), label("metres", 48)
        unit.move_to([2.9, 2.9, 0])

        def count(m):
            m.set_value(int(299_792_458 * (light.get_x() - x0) / (x1 - x0))).next_to(unit, LEFT, buff=0.25)
            on_baseline((unit, 0), (m, 0))

        dist.add_updater(count)

        self.say("h2")
        self.play(ShowCreation(tracks, lag_ratio=0), Write(names), FadeIn(light), FadeIn(proton), run_time=1.5)
        self.upto(1)
        self.play(FadeIn(dist), FadeIn(unit), run_time=0.4)
        tails = [
            TracingTail(m, time_traced=0.6, stroke_color=c, stroke_width=(0, 6)) for m, c in ((light, YELLOW), (proton, RED))
        ]
        self.add(*tails)
        self.play(light.animate.set_x(x1), proton.animate.set_x(x1), run_time=max(self.left(2) - 1.5, 1), rate_func=linear)
        dist.clear_updaters()
        dist.set_value(299_792_458)  # positions are float32, so land on the exact value
        dist.next_to(unit, LEFT, buff=0.25)
        on_baseline((unit, 0), (dist, 0))
        self.upto(2)

        lens = Circle(radius=2.6).set_stroke(WHITE, 3).set_fill(BLACK, 1).move_to(0.6 * DOWN)
        seed = Circle(radius=0.12).set_stroke(WHITE, 2).move_to(tracks.get_right())
        big_light = GlowDot(lens.get_center() + 1.6 * RIGHT + 0.5 * UP, color=YELLOW, radius=1.0)
        big_proton = get_proton(0.24).move_to(lens.get_center() + 1.6 * LEFT + 0.5 * UP)
        brace = Brace(Line(big_proton.get_center(), big_light.get_center()), DOWN, buff=0.45)
        lag = Tex(R"\approx 3 \text{ m}", font_size=60).next_to(brace, DOWN)
        for tail in tails:
            tail.clear_updaters()
        self.play(FadeOut(Group(tracks, names, light, proton, *tails)), ReplacementTransform(seed, lens), run_time=0.9)
        self.play(FadeIn(big_light), FadeIn(big_proton), GrowFromCenter(brace), Write(lag), run_time=1)
        self.done(1.6)
        self.play(FadeOut(Group(lens, big_light, brace, lag, dist, unit)), big_proton.animate.move_to(ORIGIN), run_time=0.8)
        self.proton = big_proton

    def journey(self):
        cx = CernComplex()
        frame = self.frame
        start, end = cx.view(-1), cx.view(LHC, 1.05)
        frame.reorient(-20, 60, 0, *start)
        bottle = bottle_on_map(cx)
        names = ("hydrogen", "linac", "Booster", "PS", "SPS", "LHC")
        rows = VGroup(*(label(t, 46, c) for t, c in zip(names, (RED, YELLOW, *RING_COLORS))))
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT).to_edge(LEFT, buff=0.6).fix_in_frame()
        rows.set_backstroke(BLACK, 8)

        self.say("i1")
        frame.add_ambient_rotation(1.5 * DEG)
        self.play(FadeIn(bottle), FadeIn(cx.linac[0]), FadeIn(rows[0]), run_time=1)
        self.upto(1)
        end = (end[0] + 0.17 * end[1] * LEFT, end[1])
        self.tour(
            cx,
            end,
            self.left(2) - 0.4,
            ShowCreation(cx.linac[1], time_span=(0, 0.9)),
            FadeIn(rows[1], time_span=(0.2, 0.9)),
            labels=rows[2:],
        )
        self.upto(2)
        troubles = VGroup(
            *(label(t, 34, GREY_A) for t in ("stragglers", "resonances", "transition", "instabilities", "sheer energy"))
        )
        for t, row in zip(troubles, rows[1:]):
            t.next_to(row, RIGHT, buff=0.4)
        troubles.fix_in_frame().set_backstroke(BLACK, 10)
        self.play(LaggedStartMap(FadeIn, troubles, shift=0.2 * RIGHT, lag_ratio=0.6), run_time=3.6)
        self.done(1.4)
        self.fade_flat()


class E02_Source(ExtScene):
    def construct(self):
        self.plasma()
        self.h_minus()

    def plasma(self):
        rng = np.random.default_rng(3)
        x0, x1, R = -3.4, 1.0, 1.15
        foot = np.array([-7.3, -0.6, -2.6])
        self.look(-22, 76, 5.0, foot + [0.5, 0, 2.1])
        bottle = gas_bottle().rotate(-15 * DEG, OUT, about_point=ORIGIN).shift(foot)
        a = foot + rotate_vector(HOSE, -15 * DEG)
        hose = VMobject().set_points_smoothly([a, a + [0.35, 0, -0.25], [-5.6, -0.3, -0.7], [-5.0, 0, -0.45], [-4.6, 0, 0]])
        hose.add_line_to([x0, 0, 0]).set_stroke(GREY_B, 7).apply_depth_test()
        housing, chamber, coil, electrodes, dump = self.source_parts(x0, x1, R)

        n = 520
        r, a = R * 0.93 * np.sqrt(rng.uniform(0, 1, n)), rng.uniform(0, TAU, n)
        pos = np.stack([rng.uniform(x0 + 0.1, x1 - 0.1, n), r * np.cos(a), r * np.sin(a)], 1)
        vel = rng.normal(0, 0.75, (n, 3))
        epos, evel = pos.copy(), rng.normal(0, 1.9, (n, 3))
        side = normalize_along_axis(rng.normal(0, 1, (n, 3)), 1)
        split = ValueTracker(0)
        state = {"open": False}
        out, eout = np.zeros((2, n), bool)
        protons, electrons = Swarm(pos, WHITE, 0.055, 0.05), Swarm(epos, WHITE, 0.04, 0.05)

        def bounce(p, v, inside):
            for lo in (x0 + 0.08, x1 - 0.02):
                hit = inside & ((p[:, 0] < lo) if lo < 0 else (p[:, 0] > lo))
                v[hit, 0] = np.abs(v[hit, 0]) * (1 if lo < 0 else -1)
            rad = np.hypot(p[:, 1], p[:, 2])
            hit = inside & (rad > R - 0.08)
            normal = p[hit, 1:] / rad[hit, None]
            speed = (v[hit, 1:] * normal).sum(1)
            v[hit, 1:] -= 2 * np.maximum(speed, 0)[:, None] * normal

        def step(m, dt):
            s = split.get_value()
            pos[:] += vel * dt * (0.7 + 0.8 * s)
            epos[:] += evel * dt * s
            bounce(pos, vel, ~out)
            bounce(epos, evel, ~eout)
            if s < 1:
                epos[:] = pos + (0.09 + 0.2 * s) * side
            if state["open"]:
                # The same voltage pulls out electrons, which a magnet sweeps up into the dump
                for p, v, gone, rate in ((pos, vel, out, 7), (epos, evel, eout, 2)):
                    near = ~gone & (p[:, 0] > x1 - 1.3) & (rng.uniform(size=n) < rate * dt)
                    p[near] = np.stack([np.full(near.sum(), x1), *rng.normal(0, 0.07, (2, near.sum()))], 1)
                    v[near] = [1.6, 0, 0]
                    gone[near] = True
                    v[gone, 0] += 4.5 * dt
                bent = eout & (epos[:, 0] > 2.6)
                evel[bent] = [1.2, 0, 4.5]
                caught = eout & (epos[:, 2] > 1.75)
                epos[caught], evel[caught] = [x0 + 0.5, 0, 0], rng.normal(0, 1.9, (caught.sum(), 3))
                eout[caught] = False
                gone = out & (pos[:, 0] > 9)
                pos[gone] = np.stack([rng.uniform(x0 + 0.2, x0 + 0.9, gone.sum()), *rng.uniform(-0.6, 0.6, (2, gone.sum()))], 1)
                vel[gone] = rng.normal(0, 0.75, (gone.sum(), 3))
                out[gone] = False
            m[0].put(pos)
            m[1].put(epos)
            m[0].tint(np.tile(interpolate(np.ones(3), color_to_rgb(RED), s), (n, 1)))
            m[1].tint(np.tile(interpolate(np.ones(3), color_to_rgb(BLUE), s), (n, 1)))

        gas = Group(protons, electrons)
        gas.add_updater(step)

        self.say("a1")
        self.play(FadeIn(bottle), run_time=0.8)
        self.play(
            self.frame.animate.reorient(-26, 70, 0, [-1.7, 0, -0.35], 9.2),
            ShowCreation(hose, time_span=(0.6, 1.8)),
            FadeIn(Group(housing, coil, electrodes, dump), time_span=(0.5, 1.5)),
            FadeIn(chamber, time_span=(0.5, 1.5)),
            run_time=2.1,
        )
        self.frame.add_ambient_rotation(1.6 * DEG)
        self.add(gas, chamber)
        self.play(appear(gas), run_time=0.8)
        self.upto(1)
        name = caption("plasma", 54, YELLOW).move_to([-0.3, 3.2, 0])
        waves = caption("radio waves", 42, ORANGE).move_to([-0.3, -2.5, 0])
        self.play(split.animate.set_value(1), coil.animate.set_color(ORANGE), Write(name), Write(waves), run_time=1.8)
        self.upto(2)
        volts = caption("high voltage", 42, E_COLOR).move_to([4.0, -1.9, 0])
        trap = caption("electron dump", 34, GREY_A).move_to([5.0, 2.9, 0])
        self.play(*(m.animate.set_color("#c9b23a") for m in electrodes[1:]), Write(volts), FadeIn(trap), run_time=0.9)
        state["open"] = True
        self.done(1.8)
        self.fade_flat()

    def source_parts(self, x0, x1, R):
        """Linac4's source, cut open: a ceramic chamber inside a coil, then the electrodes and a dump for electrons."""
        housing = cutaway(
            [(-4.3, 2.9), (-4.05, 2.9), (-4.05, 2.55), (x1 + 0.45, 1.95), (x1 + 0.45, 1.75), (-4.05, 2.35), (-4.3, 2.35)], GREY_C
        )
        chamber = Group(
            Glass(sweep(np.linspace(x0, x1, 5), R), GREY_A, 0.12),
            *(Circle(radius=R).rotate(PI / 2, UP).move_to(x * RIGHT).set_stroke(GREY_A, 2, 0.6) for x in (x0, x1)),
        )
        # Five turns, as tubes around a helix
        u, v = np.linspace(0, 5 * TAU, 241), np.linspace(0, TAU, 9)
        r = R + 0.2 + 0.075 * np.cos(v)[:, None]
        grid = np.stack([-1.4 + 1.6 * u / u[-1] + 0.075 * np.sin(v)[:, None], r * np.cos(u), r * np.sin(u)], -1)
        coil = Surface(color="#c7733a", resolution=grid.shape[:2], shading=SOFT).set_points(grid.reshape(-1, 3))
        electrodes = Group(
            cutaway([(x1, R), (x1 + 0.45, 0.25), (x1 + 0.55, 0.25), (x1 + 0.3, R), (x1 + 0.3, 1.7), (x1, 1.7)], "#5f7fa8"),
            cutaway([(1.85, 0.32), (2.15, 0.8), (2.15, 1.6), (2.27, 1.6), (2.27, 0.75), (1.95, 0.32)], GREY_B),
            cutaway([(2.6, 0.4), (2.95, 0.9), (2.95, 1.6), (3.07, 1.6), (3.07, 0.85), (2.7, 0.4)], GREY_B),
        )
        dump = Group(
            *(
                block(s, GREY_D, c)
                for s, c in (
                    ((0.12, 0.9, 1.0), (3.35, 0.45, 1.5)),
                    ((0.12, 0.9, 1.0), (4.35, 0.45, 1.5)),
                    ((1.12, 0.9, 0.12), (3.85, 0.45, 2.06)),
                )
            )
        )
        return housing, chamber, coil, electrodes, dump

    def h_minus(self):
        """A proton with two electrons around it, in the round."""
        self.look(0, 72, 7)
        self.glide(14, turn=50, far=1.4)
        x = ValueTracker(0)
        t = self.clock()
        core = Sphere(radius=0.42, color=RED, shading=(0.4, 0.3, 0.4))
        core_glow = Halo(np.zeros((1, 3)), color=RED, radius=1.3, opacity=0.35)
        tilts = (rotation_matrix(35 * DEG, RIGHT), rotation_matrix(-50 * DEG, RIGHT) @ rotation_matrix(30 * DEG, UP))
        orbits, electrons = VGroup(), Group()
        for m, w in zip(tilts, (2.6, -2.1)):
            orbits.add(Circle(radius=1.95).apply_matrix(m).set_stroke(BLUE, 2, 0.45).apply_depth_test())
            electrons.add(
                Group(
                    Sphere(radius=0.13, color=BLUE, shading=(0.4, 0.3, 0.4)),
                    Halo(np.zeros((1, 3)), color=BLUE, radius=0.5, opacity=0.4),
                )
            )

        def move(m):
            for e, tilt, w, k in zip(m, tilts, (2.6, -2.1), (0, 1.3)):
                p = x.get_value() * RIGHT + tilt @ (1.95 * rotate_vector(RIGHT, w * t.get_value() + k))
                for part in e:
                    part.move_to(p)

        electrons.add_updater(move)
        nucleus = Group(core, core_glow).add_updater(lambda m: [part.move_to(x.get_value() * RIGHT) for part in m])
        orbits.add_updater(lambda m: m.move_to(x.get_value() * RIGHT))

        self.say("a2")
        self.play(FadeIn(nucleus), run_time=0.8)
        self.upto(0, 3.6)
        self.play(FadeIn(electrons), FadeIn(orbits), run_time=0.9)
        name = formula(R"\text{H}^{-}", 120).move_to(3.2 * RIGHT + 1.0 * UP)
        tally = formula("+1 - 2 = -1", 64, **{"+1": RED, "2": BLUE}).next_to(name, DOWN, buff=0.5).fix_in_frame()
        self.play(x.animate.set_value(-2.6), Write(name), run_time=1.3)
        self.play(FadeIn(tally, 0.2 * UP), run_time=0.8)
        self.upto(1, 0.3)
        later = caption("useful later", 50, YELLOW).next_to(tally, DOWN, buff=0.6).fix_in_frame()
        self.play(Write(later), run_time=1)
        self.upto(None, -1.7)
        self.play(FadeOut(electrons), FadeOut(orbits), FadeOut(VGroup(name, tally, later)), x.animate.set_value(0), run_time=1.0)
        self.done(0.8)
        self.fade_flat()


class E03_Push(ExtScene, S02_Push):
    def gap_scene(self):
        left, right = plate(1, -2), plate(-1, 2)
        signs = VGroup(Tex("+", font_size=72).set_color(RED), Tex("-", font_size=72).set_color(BLUE))
        signs[0].next_to(left, UP)
        signs[1].next_to(right, UP).match_y(signs[0])
        arrows = VGroup(*(Arrow(1.8 * LEFT, 1.8 * RIGHT, buff=0, thickness=3).shift(y * UP) for y in (-1.3, -0.8, 0.8, 1.3)))
        arrows.set_color(E_COLOR).set_opacity(0.7)
        e_lab = Tex(R"\vec{E}", font_size=54).set_color(E_COLOR).next_to(arrows[3], UP, buff=0.12)
        proton = get_proton().move_to(1.75 * LEFT)
        path = Line(6.6 * LEFT, 6.6 * RIGHT).set_stroke(GREY_D, 1)

        self.say("p1")
        self.play(FadeIn(left, RIGHT), FadeIn(right, LEFT), ShowCreation(path), run_time=1.3)
        self.play(Write(signs), LaggedStartMap(GrowArrow, arrows, lag_ratio=0.15), Write(e_lab))
        self.play(FadeIn(proton, scale=0.5))
        self.upto(1, 0.3)
        tail = TracingTail(proton, time_traced=0.5, stroke_color=RED, stroke_width=(0, 8))
        self.add(tail)
        self.play(proton.animate.move_to(2 * RIGHT), rate_func=lambda t: t**2, run_time=2.4)
        self.play(proton.animate.move_to(8 * RIGHT), rate_func=linear, run_time=1.8)
        self.done()
        self.remove(tail)

        eq = Tex(R"\Delta \text{Energy} = q V", font_size=66, t2c={"V": E_COLOR, "q": RED}).to_edge(DOWN, buff=0.8)
        brace = Brace(Line(2 * LEFT, 2 * RIGHT), UP).shift(2.2 * UP)
        volt = Tex(R"1 \text{ volt}", font_size=48).set_color(E_COLOR).next_to(brace, UP, buff=0.15)
        ev = Tex(R"+1 \text{ eV}", font_size=60).set_color(P_COLOR)
        self.say("p2")
        proton.move_to(1.75 * LEFT)
        self.play(Write(eq), FadeIn(proton))
        self.upto(1)
        self.play(
            FadeOut(signs), GrowFromCenter(brace), Write(volt), e_lab.animate.shift(0.25 * DOWN).set_opacity(0), run_time=0.8
        )
        self.play(proton.animate.move_to(2 * RIGHT), rate_func=lambda t: t**2, run_time=1.0)
        ev.next_to(proton, RIGHT, buff=0.4).shift(0.7 * UP)
        self.play(proton.animate.move_to(4.4 * RIGHT), FadeIn(ev, 0.4 * UP), rate_func=linear, run_time=0.7)
        self.done()

        # The naive battery
        self.say("p3")
        target = VGroup(label("LHC proton:", 48), Tex(R"6{,}800{,}000{,}000{,}000 \text{ eV}", font_size=48).set_color(P_COLOR))
        target.arrange(RIGHT, buff=0.3).to_edge(UP, buff=0.35)
        self.play(
            FadeOut(Group(eq, ev, proton)), Group(left, right, arrows, path, brace, volt).animate.shift(0.5 * DOWN), run_time=0.6
        )
        self.play(Write(target), run_time=1.5)
        exp = ValueTracker(0)
        volts, unit = Integer(1, font_size=66).set_color(E_COLOR), label("volts", 54, E_COLOR)
        volts.add_updater(lambda m: m.set_value(int(6.8 * 10 ** exp.get_value())))
        group = VGroup(volts, unit)

        def place(m):
            m.arrange(RIGHT, buff=0.25)
            on_baseline((volts, 0), (unit, 1))
            m.next_to(brace, UP, buff=0.2)

        group.add_updater(place)
        self.upto(1)
        self.play(FadeOut(volt, time_span=(0, 0.3)), FadeIn(group, time_span=(0.3, 0.6)), run_time=0.6)
        self.play(exp.animate.set_value(6), run_time=max(self.left(), 1), rate_func=linear)
        self.wait(1.1)  # let the question hang

        # It breaks down at about 30 million volts, close to the highest static voltages ever reached
        self.say("p4")
        self.play(
            exp.animate.set_value(6.65),
            arrows.animate.set_stroke(width=6).set_opacity(1),
            run_time=self.left(1) - 0.1,
            rate_func=linear,
        )
        volts.clear_updaters()
        group.clear_updaters()
        flash = FullScreenRectangle().set_fill(WHITE, 0.25).set_stroke(width=0)
        for i in range(5):
            bolt = lightning(
                left.get_right() * RIGHT + (0.9 - 0.45 * i) * UP, right.get_left() * RIGHT + (0.6 - 0.4 * i) * UP, seed=i
            )
            self.add(bolt)
            if i % 3 == 0:
                self.add(flash)
            self.wait(0.07)
            self.remove(flash)
            self.wait(0.1)
            self.remove(bolt)
        self.play(
            group.animate.set_color(GREY_C),
            arrows.animate.set_opacity(0.1),
            Group(left, right).animate.set_color(GREY_D),
            run_time=0.4,
        )
        self.done()
        self.clear_all()

    def loop_scene(self):
        """As in the first video, except that nothing jumps when the field becomes constant, and the staircase is solid."""
        R, center = 2.3, 2.6 * LEFT + 0.2 * DOWN
        top = center + R * UP
        ring = Circle(radius=R).move_to(center).set_stroke(GREY_B, 2)
        plates = VGroup(*(plate(sign, 0, 0.4, 1.3).move_to(top + 0.32 * sign * RIGHT) for sign in (1, -1)))
        phase, swap = ValueTracker(-0.35), ValueTracker(0)  # laps completed, measured from the gap

        def pos(laps):
            return center + R * rotate_vector(UP, TAU * laps)

        def climbing(laps):
            return 0.5 + 0.8 * sum(smooth(clip((laps - n) / 0.05 + 0.5, 0, 1)) for n in range(6))

        def given_back(laps):
            """The gap gives a push once per lap, and the field everywhere else takes it back."""
            a = (laps + 0.5) % 1
            return 1.0 + 1.6 * (clip((a - 0.5) / 0.05 + 0.5, 0, 1) - a)

        proton = get_proton(0.14).add_updater(lambda m: m.move_to(pos(phase.get_value())))
        floor = Line(1.1 * LEFT, 1.1 * RIGHT).set_stroke(WHITE, 2).move_to([3.2, -2.7, 0])
        word = label("energy", 42, P_COLOR).next_to(floor, DOWN, buff=0.2)

        def fill(m):
            level = interpolate(climbing(phase.get_value()), given_back(phase.get_value()), swap.get_value())
            m.set_height(0.75 * level, stretch=True).move_to(floor, DOWN)

        bar = Rectangle(1.0, 1).set_fill(P_COLOR, 0.8).set_stroke(WHITE, 1).add_updater(fill)
        self.say("p5")
        self.play(ShowCreation(ring), FadeIn(plates), run_time=1.5)
        self.play(FadeIn(proton), FadeIn(bar), ShowCreation(floor), Write(word))
        self.play(phase.animate.set_value(4.4), run_time=max(self.left() + 0.2, 2), rate_func=lambda a: a**1.3)
        self.done(0.3)

        self.say("p6")
        back = VGroup()
        for a in np.linspace(0.12, 0.88, 12):
            along = 0.28 * rotate_vector(LEFT, TAU * a)
            back.add(Arrow(pos(a) + along, pos(a) - along, buff=0, thickness=2.5))
        ahead = Arrow(top + 0.25 * RIGHT, top + 0.25 * LEFT, buff=0, thickness=4)
        VGroup(back, ahead).set_color(E_COLOR)
        self.play(
            LaggedStartMap(GrowArrow, back, lag_ratio=0.08),
            GrowArrow(ahead),
            phase.animate.set_value(4.5),
            swap.animate.set_value(1),
            run_time=1.5,
        )
        integral = Tex(R"\oint \vec{E} \cdot d\vec{\ell} = 0", font_size=60, t2c={R"\vec{E}": E_COLOR}).move_to(center)
        T = self.left(1)
        self.play(phase.animate.set_value(6.5), Write(integral, time_span=(T - 4.4, T - 3.0)), run_time=T, rate_func=linear)
        self.upto(1)

        # Potential as a height
        self.play(FadeOut(Group(ring, plates, proton, bar, floor, word, back, ahead, integral)), run_time=0.4)
        n, H = 18, 1.6
        steps = Group(
            *(
                sector_block(2, 3, TAU * i / n, TAU * (i + 1) / n, 0, H * (1 - i / n), interpolate_color(YELLOW_D, BLUE_E, i / n))
                for i in range(n)
            )
        )
        cliff = Polygon(*(np.array([r, -0.02, z]) for r, z in ((2, 0), (3, 0), (3, H), (2, H))))
        cliff.set_fill(RED, 0.9).set_stroke(RED, 2).apply_depth_test()
        s = ValueTracker(0.01)

        def descend(m):
            a = s.get_value()
            m.put([2.5 * math.cos(TAU * a), 2.5 * math.sin(TAU * a), H * (1 - math.floor(a * n) / n) + 0.16])

        ball = Ball(0.16).add_updater(descend)
        self.look(-20, 55, 7.5, 0.5 * OUT)
        self.play(FadeIn(steps), appear(ball), run_time=0.6)
        self.play(
            s.animate.set_value(0.985),
            self.frame.animate.increment_theta(25 * DEG),
            run_time=max(self.left() - 0.6, 1.5),
            rate_func=linear,
        )
        self.play(FadeIn(cliff), run_time=0.4)
        self.done(0.4)
        self.fade_flat(0.4)

        # Flip the plates while the proton is away
        self.say("p7")
        phase.set_value(-0.45)
        swap.set_value(0)
        push = lambda: math.cos(TAU * phase.get_value())

        def charge(m):
            for part, sign in zip(m, (1, -1)):
                part.set_fill(interpolate_color(BLUE, RED, (1 + sign * push()) / 2))

        def aim(m):
            half = 0.25 * (abs(push()) + 0.05) * np.sign(push()) * RIGHT
            m.become(Arrow(top + half, top - half, buff=0, thickness=4).set_color(E_COLOR))

        charge(plates)
        aim(arrow := Arrow(ORIGIN, LEFT))
        self.play(*(FadeIn(m) for m in (ring, plates, arrow, proton, bar, floor, word)), run_time=0.7)
        plates.add_updater(charge)
        arrow.add_updater(aim)
        self.play(phase.animate.set_value(4.4), run_time=self.left() + 2.2, rate_func=linear)
        self.wait(0.2)
        self.clear_all()


class E04_Linac(ExtScene):
    """Linac4's cavities, cut open. Time runs in periods of the radio waves: a bunch meets gap n at time n."""

    def construct(self):
        self.tau = ValueTracker(0)
        self.drift_tubes()
        self.family()

    def beat(self, change, run_time, *others):
        """Let the radio waves go on for some periods, at an even pace, while other things happen."""
        self.play(self.tau.animate(rate_func=linear).increment_value(change), *others, run_time=run_time)

    def bunches(self, where, first, last, head=99, n=160):
        """One bunch per period. where(u) is the place of a bunch, u periods after it met the first gap.

        head is how far the first one has come.
        """
        blob = np.random.default_rng(1).normal(0, 1, (n, 3)) * [0.1, 0.055, 0.055]
        start = self.tau.get_value()

        def run(m):
            now = self.tau.get_value()
            u = np.arange(first, last) + now % 1
            x = np.where(u < now - start + head, where(u), 1e3)
            m.put((blob[None] + x[:, None, None] * RIGHT).reshape(-1, 3))

        return Swarm(np.zeros((n * (last - first), 3)), RED, 0.03, 0.09).add_updater(run)

    def drift_tubes(self):
        n, w, r, bore, R = 9, 0.3, 0.46, 0.17, 1.75
        tau = self.tau
        lengths = 0.74 * np.sqrt(np.arange(1, n + 1))  # equal steps of energy, so the speed grows as a square root
        gaps = np.concatenate([[0], np.cumsum(lengths)])
        gaps = gaps - gaps[-1] / 2
        a, b = gaps[0] - 0.45, gaps[-1] + 0.75

        def where(u):
            k = np.clip(np.floor(u).astype(int), 0, n - 1)
            return gaps[k] + (u - k) * lengths[k]

        def wall(x, s, nose):
            return cutaway(
                [(x - s * 0.15, bore), (nose, bore), (nose, r), (x, r), (x, R + 0.15), (x - s * 0.15, R + 0.15)], COPPER_D
            )

        shell = Group(
            cutaway([(a, R), (b, R), (b, R + 0.15), (a, R + 0.15)], COPPER_D),
            wall(a, 1, gaps[0] - w / 2),
            wall(b, -1, gaps[-1] + w / 2),
        )
        tubes = Group()
        for k in range(n):
            x0, x1, e = gaps[k] + w / 2, gaps[k + 1] - w / 2, 0.06
            body = cutaway([(x0, bore), (x1, bore), (x1, r - e), (x1 - e, r), (x0 + e, r), (x0, r - e)], COPPER)
            stem = Cylinder(radius=0.07, height=R - r + 0.04, axis=OUT, color=COPPER, shading=SOFT)
            tubes.add(Group(stem.move_to([(x0 + x1) / 2, 0.08, (R + r) / 2]), body))

        # The field of the empty tank is strongest on its axis. Once the tubes are in, it is only left in the gaps
        cols, rows = np.linspace(a + 0.9, b - 0.9, 7), np.array([-1.4, -0.95, -0.5, 0, 0.5, 0.95, 1.4])
        spots = np.array([[x, -0.1, z] for x in cols for z in rows])
        reach = np.tile(1.5 * np.cos(rows / R * PI / 2), len(cols))
        shown, in_gaps = ValueTracker(0), ValueTracker(0)

        def swing(m, middles, sizes, strength):
            e = math.cos(TAU * tau.get_value())
            half = 0.5 * e * sizes[:, None] * RIGHT
            m.put(middles - half, middles + half)
            m.set_color(E_COLOR if e > 0 else GREY_B).set_opacity(strength.get_value() * min(1, 2 * abs(e)))

        waves = Arrows(len(spots), E_COLOR, 4, 0.2, self.frame).add_updater(lambda m: swing(m, spots, reach, shown))
        beside = np.array([[x, -0.1, z] for x in gaps for z in (0.33, -0.33)])
        pushes = Arrows(len(beside), E_COLOR, 5, 0.2, self.frame)
        pushes.add_updater(lambda m: swing(m, beside, np.full(len(beside), 0.52), in_gaps))

        self.look(8, 70, 10.2, 0.75 * RIGHT + 0.1 * IN)
        self.say("l1")
        self.play(FadeIn(shell), run_time=1.6)
        self.upto(0, 5.2)
        self.add(waves)
        self.beat(0.7, 1.4, shown.animate.set_value(1))
        wait = max(self.left(1) - 0.1, 1)
        self.beat(0.5 * wait, wait)
        self.beat(
            1.1,
            2.2,
            LaggedStart(*(FadeIn(t, shift=1.2 * IN) for t in tubes), lag_ratio=0.15),
            shown.animate.set_value(0),
        )
        self.remove(waves)
        self.add(pushes)
        wait = max(self.left(2) - 0.1, 0.8)
        self.beat(0.5 * wait, wait, in_gaps.animate.set_value(1))
        beam = self.bunches(where, -4, n + 4, head=-1)
        self.add(beam)
        coast = caption("no field inside: coast", 42).to_corner(UL, buff=0.5)
        push = caption("gaps: push", 42, E_COLOR).next_to(coast, DOWN, buff=0.2, aligned_edge=LEFT).fix_in_frame()
        self.beat(4.2, 4.6, appear(beam, time_span=(0, 0.4)), FadeIn(coast, time_span=(0.4, 1.2)))
        wait = max(self.left() + 1.0, 2)
        self.beat(0.7 * wait, wait, FadeIn(push, time_span=(0.3, 1.0)))
        self.done(0.9)

        # Slow motion around one tube
        self.say("l2")
        k = 4
        to_phase = lambda phase: (phase - tau.get_value()) % 1
        self.beat(
            to_phase(0.6),
            1.4,
            self.frame.animate.reorient(4, 76, 0, (gaps[k] + gaps[k + 1]) / 2 * RIGHT + 0.1 * OUT, 4.0),
            FadeOut(VGroup(coast, push)),
        )
        words = [
            caption(t, 46, c).to_edge(UP, buff=0.75)
            for t, c in (("field forward: push", E_COLOR), ("hidden, while it flips", GREY_A), ("forward again", E_COLOR))
        ]
        self.beat(0.54, max(self.left(1) - 0.1, 1.5), FadeIn(words[0], time_span=(0, 0.6)))
        self.upto(1)
        for i, change in ((1, 0.7), (2, 0.4)):
            self.beat(
                change,
                self.left(2) - 0.1 if i == 1 else max(self.left() + 1.0, 1.5),
                FadeOut(words[i - 1], time_span=(0, 0.4)),
                FadeIn(words[i], time_span=(0.4, 0.9)),
            )
            if i == 1:
                self.upto(2)
        self.done(1.0)

        self.say("l3")
        self.beat(0.8, 1.4, FadeOut(words[2]), self.frame.animate.reorient(8, 68, 0, 0.75 * RIGHT + 0.25 * IN, 10.2))
        spans = VGroup(*(Line([gaps[i] + w / 2, -0.1, -0.75], [gaps[i + 1] - w / 2, -0.1, -0.75]) for i in range(n)))
        spans.set_stroke(TEAL_B, 8)
        rows = caption("same beat, more ground", 46, TEAL_B).to_edge(DOWN, buff=0.45)
        self.beat(2.6, 3.8, LaggedStartMap(ShowCreation, spans, lag_ratio=0.35), Write(rows, time_span=(2.2, 3.6)))
        wait = max(self.left() + 1.0, 2)
        self.beat(0.7 * wait, wait)
        self.done(0.9)
        self.tank = Group(shell, tubes)
        self.play(FadeOut(VGroup(spans, rows)), FadeOut(self.tank), in_gaps.animate.set_value(0), vanish(beam), run_time=0.7)
        self.remove(pushes)
        self.where = where

    def rfq(self):
        """Three of its four blades. The ripples of neighbours are half a step apart, and get longer with the speed."""
        x = np.linspace(-6.4, 6.4, 400)
        step = 0.75 + 0.75 * (x - x[0]) / (x[-1] - x[0])
        turns = np.concatenate([[0], np.cumsum(np.diff(x) / step[1:])])
        parts = Group(cutaway([(-6.5, 1.75), (6.5, 1.75), (6.5, 1.9), (-6.5, 1.9)], COPPER_D))
        for angle, sign in ((0, 1), (-PI / 2, -1), (PI, 1)):
            tip = 0.3 + sign * 0.13 * np.cos(TAU * turns) * np.clip((x + 6.4) / 3, 0, 1)
            half = np.array([0.4, 0.4, 0.13, 0.07, 0, -0.07, -0.13, -0.4, -0.4])
            high = np.stack(
                [
                    0 * tip + 1.75,
                    0 * tip + 1.1,
                    tip + 0.12,
                    tip + 0.03,
                    tip,
                    tip + 0.03,
                    tip + 0.12,
                    0 * tip + 1.1,
                    0 * tip + 1.75,
                ],
                1,
            )
            grid = np.stack([np.repeat(x[:, None], 9, 1), np.tile(half, (len(x), 1)), high], -1)
            grid = grid @ rotation_matrix(angle, RIGHT).T
            blade = Surface(color=COPPER, resolution=grid.shape[:2], shading=(0.25, 0.3, 0.5)).set_points(grid.reshape(-1, 3))
            end = VMobject().set_points_as_corners([*grid[0], grid[0][0]]).set_fill(COPPER, 1).set_stroke(width=0)
            parts.add(blade, end.apply_depth_test())
        rng = np.random.default_rng(3)
        n = 2400
        phase, off = rng.uniform(0, turns[-1] + 1, n), rng.normal(0, 0.06, (2, n))
        beam = Swarm(np.zeros((n, 3)), RED, 0.026, 0.08)

        def run(m):
            p = (phase + self.tau.get_value()) % (turns[-1] + 1)
            grip = np.clip(p / (0.7 * turns[-1]), 0, 0.95)
            s = p - grip * np.sin(TAU * phase) / TAU
            place = np.stack([np.interp(s, turns, x, 1e3, 1e3), *(off * (1.5 - 0.5 * grip))], 1)
            m.put(place)

        return parts, beam.add_updater(run)

    def ccdtl(self):
        """One module: three short tanks with two drift tubes each, and the cells that couple them."""
        cell, r, bore, R, w = 1.12, 0.46, 0.17, 1.6, 0.3
        parts = Group()
        for t in (-1, 0, 1):
            a = t * 3.5 * cell - 1.5 * cell
            b = a + 3 * cell
            ends = lambda x, s: [(x, bore), (x + s * (cell - w) / 2, bore), (x + s * (cell - w) / 2, r), (x + s * 0.12, r)]
            parts.add(
                cutaway([*ends(a, 1), (a + 0.12, R), (b - 0.12, R), *ends(b, -1)[::-1], (b, R + 0.12), (a, R + 0.12)], COPPER_L)
            )
            for x in (a + cell, a + 2 * cell):
                h = (cell - w) / 2
                parts.add(cutaway([(x - h, bore), (x + h, bore), (x + h, r), (x - h, r)], COPPER))
                stem = Cylinder(radius=0.07, height=R - r + 0.04, axis=OUT, color=COPPER, shading=SOFT)
                parts.add(stem.move_to([x, 0.08, (R + r) / 2]))
            if t < 1:
                parts.add(cutaway([(b + 0.08, bore), (b + 0.48, bore), (b + 0.48, 0.42), (b + 0.08, 0.42)], GREY_C))
                link = cutaway([(-0.62, 0), (0.62, 0), (0.62, 0.5), (-0.62, 0.5)], COPPER_L)
                parts.add(link.shift([b + 0.25 * cell, 0, -R - 0.62]))
        return parts, self.bunches(lambda u: (u - 7) * cell, -1, 16)

    def pims(self):
        """One cavity of seven cells. A bunch takes half a period from one to the next, so neighbours take turns."""
        cell, bore, R = 1.6, 0.2, 1.75
        ends = cell * (np.arange(8) - 3.5)
        parts = Group(cutaway([(ends[0], R), (ends[-1], R), (ends[-1], R + 0.15), (ends[0], R + 0.15)], COPPER_L))
        for x in ends:
            parts.add(cutaway([(x - 0.24, bore), (x + 0.24, bore), (x + 0.24, 0.34), (x + 0.07, 0.6), (x + 0.07, R), (x - 0.07, R), (x - 0.07, 0.6), (x - 0.24, 0.34)], COPPER))  # fmt: skip
        spots = np.array([[x, -0.1, z] for x in ends[:-1] + cell / 2 for z in (0.45, -0.45, 0.95, -0.95)])
        sign, size = np.repeat((-1.0) ** np.arange(7), 4), np.tile([1.0, 1.0, 0.7, 0.7], 7)
        arrows = Arrows(len(spots), E_COLOR, 5, 0.22, self.frame)
        level = ValueTracker(0)

        def swing(m):
            e = sign * math.cos(TAU * self.tau.get_value())
            half = (0.5 * e * size)[:, None] * RIGHT
            m.put(spots - half, spots + half)
            for arrow, v in zip(m, e):
                arrow.set_color(E_COLOR if v > 0 else GREY_B).set_opacity(level.get_value() * min(1, 2 * abs(v)))

        return parts, self.bunches(lambda u: 2 * cell * (u - 2) + cell, -2, 6), arrows.add_updater(swing), level

    def family(self):
        """The four kinds of cavity, first on the map and then one by one."""
        cx = CernComplex()
        path = units(SITE["linac_beam"])
        u = normalize(path[1] - path[0])
        self.look(math.degrees(math.atan2(u[1], u[0])), 58, 0.66, path[0] + 0.43 * u + 0.06 * OUT)
        self.say("l4")
        machine = cx.linac4(interpolate_color(GREY_C, YELLOW, 0.2))
        self.play(FadeIn(machine), run_time=0.9)
        kinds = (("RFQ", "3 MeV"), ("DTL", "50 MeV"), ("CCDTL", "100 MeV"), ("PIMS", "160 MeV"))
        tags = VGroup()
        for (name, energy), (a, b, _, tint) in zip(kinds, LINAC4[1:]):
            tag = VGroup(label(name, 44, interpolate_color(tint, WHITE, 0.25)), label(energy, 34, GREY_A)).arrange(
                DOWN, buff=0.12
            )
            tags.add(tag.set_backstroke(BLACK, 8).fix_in_frame().move_to([((a + b) / 200 - 0.43) / 0.66 * 8, 1.9, 0]))
        self.play(LaggedStartMap(FadeIn, tags, lag_ratio=0.3), run_time=1.8)
        self.upto(1, -0.7)
        self.play(FadeOut(machine), FadeOut(tags), run_time=0.7)

        def show(i, title, facts, move, parts, beam, extra=(), before=(), height=10.2):
            """Swap one cavity for the next, and keep its beam running until the narration moves on."""
            text = VGroup(caption(title, 50, YELLOW), caption(facts, 38, GREY_A)).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
            text.to_corner(UL, buff=0.45).fix_in_frame()
            self.look(8, 68, height, 0.5 * RIGHT + 0.045 * height * OUT)
            self.glide(*move)
            self.add(parts, *before, beam)
            self.beat(0.5, 0.7, FadeIn(parts), appear(beam), FadeIn(text), *extra)
            wait = max(self.left(i + 1) - 0.8 if i < 4 else self.left() + 1.2, 1.2)
            self.beat(0.7 * wait, wait)
            if i < 4:
                self.beat(0.5, 0.7, FadeOut(parts), vanish(beam), FadeOut(text))

        show(1, "RFQ", "four rippled blades, 3 m long", (4.5, 24, -6, 1.25), *self.rfq(), height=8.6)
        show(2, "DTL", "3 tanks, 108 drift tubes", (2.4, 0, -14, 1.12), self.tank, self.bunches(self.where, -4, 13))
        show(3, "CCDTL", "7 modules of 3 tanks", (2.6, 16, 0, 1.12), *self.ccdtl())
        cells, beam, arrows, level = self.pims()
        show(4, "PIMS", R"12 cavities of 7 cells", (10, -30, 0, 1.3), cells, beam, (level.animate.set_value(1),), (arrows,))
        self.done(1.0)
        self.fade_flat()


class E05_Stability(ExtScene, L05_Stability):
    def ragged(self):
        """Without anything to hold it, a bunch drifts apart along the pipe."""
        rng = np.random.default_rng(6)
        n = 1500
        pts = rng.normal(0, 1, (n, 3)) * [0.55, 0.3, 0.3]
        early = pts[:, 0] + rng.normal(0, 0.25, n)
        spread, shade = ValueTracker(0), ValueTracker(0)
        self.look(-28, 70, 7.4)
        pipe = tube(0.95, 15)
        cloud = Swarm(pts, RED, 0.045, 0.1)

        def drift(m):
            m.put(np.stack([pts[:, 0] + early * spread.get_value(), pts[:, 1], pts[:, 2]], 1))

        cloud.add_updater(drift)
        self.say("k1")
        self.frame.add_ambient_rotation(1.5 * DEG)
        self.add(cloud, pipe)
        self.play(FadeIn(pipe), appear(cloud), run_time=1)
        count = formula(R"\sim 10^{11} \text{ protons}", 56).to_edge(DOWN, buff=0.8)
        self.upto(0, 2.8)
        self.play(Write(count), run_time=1)
        self.upto(1)
        late, lead = caption("late", 48, BLUE).move_to([-3.4, 2.2, 0]), caption("early", 48, YELLOW).move_to([3.4, 2.2, 0])

        def paint(m):
            s = shade.get_value()
            red = np.tile(color_to_rgb(RED), (n, 1))
            m.tint(red + s * (blend(BLUE, YELLOW, 0.5 + 0.6 * early) - red))

        cloud.add_updater(paint)
        self.play(FadeOut(count), FadeIn(lead), FadeIn(late), shade.animate.set_value(1), run_time=1.2)
        self.play(spread.animate.set_value(6.5), run_time=max(self.left() - 0.2, 1), rate_func=rush_into)
        self.done(1.0)
        self.fade_flat()
