"""Part 4: the LHC. Filling, bending, ramping, protecting and colliding the beams."""
from kit import *
from scenes_c import S08_Machine


class L23_LHC(JourneyScene):
    def construct(self):
        self.say("z0")
        _, ang = self.map_stop(3, "Large Hadron Collider", ("26.7 km around", "100 m underground", R"450 GeV $\to$ 6800 GeV"))
        self.done(0.5)
        self.remove(ang)
        self.leave_map()
        self.pilot()
        self.twin()
        self.cold()
        self.empty()

    def pilot(self):
        self.say("z1")
        y = -1.9
        pipe = VGroup(*(Line([-7.2, y + s * 0.55, 0], [7.2, y + s * 0.55, 0]) for s in (1, -1))).set_stroke(GREY_A, 4)
        xs = 1.5
        plate = Polygon([xs - 0.2, y - 0.5, 0], [xs + 0.2, y - 0.38, 0], [xs + 0.2, y + 0.5, 0], [xs - 0.2, y + 0.38, 0])
        plate.set_fill(GREEN_E, 0.6).set_stroke(GREEN, 2)
        screen = Square(3.0).move_to([xs, 1.6, 0]).set_fill(GREY_E, 0.6).set_stroke(GREEN, 3)
        cross = VGroup(Line(1.5 * LEFT, 1.5 * RIGHT), Line(1.5 * DOWN, 1.5 * UP)).set_stroke(GREY_C, 1.5).move_to(screen)
        s_lab = label("screen", 40, GREEN).next_to(screen, RIGHT, buff=0.3)
        rng = np.random.default_rng(3)
        blob = np.stack([rng.normal(0, 0.25, 120), rng.normal(0, 0.1, 120)], 1)
        bunch = GlowDots(on_plane(blob, np.array([-8, y, 0])), color=RED, radius=0.07).set_opacity(0.6)
        name = label("pilot", 48, RED).move_to([-5.2, y + 1.1, 0])
        self.play(ShowCreation(pipe, lag_ratio=0), FadeIn(plate), run_time=0.9)
        self.play(FadeIn(screen), FadeIn(cross), Write(s_lab), run_time=0.9)
        self.play(Write(name), run_time=0.7)
        self.wait(max(self.left(1) - 5.6, 0.1))
        spot = GlowDots(on_plane(rng.normal(0, 0.16, (250, 2)), screen.get_center() + 0.35 * UR), color=GREEN, radius=0.1)
        self.play(bunch.animate.shift((xs + 8) * RIGHT), run_time=1.6, rate_func=linear)
        self.add(spot)
        self.play(bunch.animate.shift(7 * RIGHT), Flash([xs, y, 0], color=GREEN), run_time=1.1, rate_func=linear)
        # Correct, and send another
        bunch.shift(15 * LEFT)
        self.play(FadeOut(spot), run_time=0.3)
        spot.shift(0.35 * DL)
        self.play(bunch.animate.shift(8 * RIGHT), run_time=1.0, rate_func=linear)
        self.add(spot)
        self.play(bunch.animate.shift(7 * RIGHT), Flash([xs, y, 0], color=GREEN), run_time=0.8, rate_func=linear)
        self.upto(1, -0.4)
        self.clear_all(0.4)

        rings = VGroup(Circle(radius=3.05), Circle(radius=2.65)).shift(2 * LEFT)
        rings.set_stroke(GREY_D, 2)
        n_trains = 12
        fill = ValueTracker(0)
        spin = ValueTracker(0)
        spin.add_updater(lambda m, dt: m.increment_value(0.25 * dt))

        def trains(radius, color, sign):
            out = VGroup(*(Arc(0, 0.78 * TAU / n_trains, radius=radius).set_stroke(color, 9) for _ in range(n_trains)))

            def update(m):
                for i, arc in enumerate(m):
                    on = clip(fill.get_value() * n_trains - i, 0, 1)
                    a = sign * (spin.get_value() + i * TAU / n_trains)
                    arc.set_points(Arc(a, sign * 0.78 * TAU / n_trains, radius=radius).shift(2 * LEFT).get_points())
                    arc.set_stroke(opacity=on)
            out.add_updater(update)
            return out
        red, blue = trains(3.05, RED, 1), trains(2.65, BLUE, -1)
        words = VGroup(label("bunches", 48), label("each way", 48)).arrange(DOWN, buff=0.2).move_to([4.6, -0.5, 0])
        count = Integer(1, font_size=84).set_color(YELLOW)
        count.add_updater(lambda m: m.set_value(1 + int(2399 * fill.get_value())).next_to(words, UP, buff=0.35))
        self.play(ShowCreation(rings, lag_ratio=0), FadeIn(words), FadeIn(count), run_time=0.8)
        self.add(spin, red, blue)
        self.play(fill.animate.set_value(1), run_time=max(self.left() - 0.6, 3), rate_func=linear)
        self.done(0.6)
        self.remove(spin)
        self.clear_all()

    def twin(self):
        self.say("z2")
        c, R = 1.6 * LEFT + 0.1 * DOWN, 2.6
        ring = Circle(radius=R).move_to(c).set_stroke(GREY_C, 2)
        t = ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(1.3 * dt))

        def runner(sign, color, radius):
            dot = GlowDot(color=color, radius=0.5)
            dot.add_updater(lambda m: m.move_to(c + radius * rotate_vector(RIGHT, PI / 2 + sign * t.get_value())))
            inward = Arrow(LEFT, RIGHT)

            def pull(m):
                a = c + radius * rotate_vector(RIGHT, PI / 2 + sign * t.get_value())
                m.become(Arrow(a, a + 1.0 * normalize(c - a), buff=0.12, thickness=4).set_color(color))
            inward.add_updater(pull)
            return Group(dot, inward)
        two = Group(runner(1, RED, R + 0.12), runner(-1, BLUE, R - 0.12))
        self.play(ShowCreation(ring), run_time=0.8)
        self.add(t)
        self.play(FadeIn(two), run_time=0.6)
        need = VGroup(label("same charge,", 44), label("opposite directions,", 44), label("both pulled inward", 44, YELLOW))
        need.arrange(DOWN, buff=0.22, aligned_edge=LEFT).move_to([4.2, 0.2, 0])
        self.upto(1, -4.6)
        self.play(FadeIn(need, lag_ratio=0.3), run_time=1.4)
        self.upto(1, -0.4)
        self.remove(t)
        self.clear_all(0.4)

        yoke = Circle(radius=3.1).set_fill(GREY_E, 1).set_stroke(GREY_B, 3)
        pipes, fields, coils, signs = VGroup(), VGroup(), VGroup(), VGroup()
        for x, d, col in ((-1.25, 1, RED), (1.25, -1, BLUE)):
            hole = Circle(radius=0.95).move_to([x, 0, 0]).set_fill(BLACK, 1).set_stroke(GREY_A, 2)
            pipes.add(hole)
            for s in (1, -1):
                coils.add(AnnularSector(inner_radius=0.68, outer_radius=0.95, start_angle=(0 if s > 0 else PI) - 0.95, angle=1.9)
                          .shift(x * RIGHT).set_fill(ORANGE, 0.8).set_stroke(ORANGE, 1))
            for dx in (-0.32, 0, 0.32):
                fields.add(Arrow([x + dx, -d * 0.55, 0], [x + dx, d * 0.55, 0], buff=0, thickness=3.5).set_color(B_COLOR))
            mark = Dot([x, 0, 0], radius=0.17).set_fill(col, 1).set_stroke(WHITE, 1.5)
            inner = Dot([x, 0, 0], radius=0.05).set_fill(WHITE, 1) if d > 0 else VGroup(
                Line(0.09 * DL, 0.09 * UR), Line(0.09 * UL, 0.09 * DR)).set_stroke(WHITE, 2.5).move_to([x, 0, 0])
            signs.add(VGroup(mark, inner))
        self.play(FadeIn(yoke), FadeIn(pipes), FadeIn(coils), run_time=0.9)
        iron = label("iron", 40, GREY_A).move_to([0, 2.2, 0])
        coil_lab = label("coils", 40, ORANGE).move_to([-4.6, 1.3, 0])
        coil_line = Line(coil_lab.get_corner(DR), [-2.05, 0.3, 0], buff=0.1).set_stroke(ORANGE, 2)
        self.play(Write(iron), Write(coil_lab), ShowCreation(coil_line), run_time=0.9)
        self.play(FadeIn(signs), LaggedStartMap(GrowArrow, fields, lag_ratio=0.15), run_time=1.8)
        up, down = Tex(R"\vec{B}", font_size=60).set_color(B_COLOR), Tex(R"-\vec{B}", font_size=60).set_color(B_COLOR)
        up.move_to([-1.25, -1.45, 0])
        down.move_to([1.25, -1.45, 0])
        self.play(Write(up), Write(down), run_time=0.8)
        self.upto(2, -0.4)
        self.clear_all(0.4)

        facts = VGroup(
            VGroup(label("1232", 80, YELLOW), label("dipoles", 46)),
            VGroup(label("15 m", 80, YELLOW), label("each", 46)),
            VGroup(Tex(R"0.29^\circ", font_size=80).set_color(YELLOW), label("of bending", 46)),
        )
        for f, x in zip(facts, (-4.4, 0, 4.4)):
            f.arrange(DOWN, buff=0.25).move_to([x, 2.2, 0])
        # A cell of the ring, with the bend exaggerated so that it can be seen
        n, turn = 7, 7 * DEG
        arc = Arc(PI / 2 + n * turn / 2 + 0.02, -n * turn - 0.04, radius=16).move_to(1.4 * DOWN)
        blocks = VGroup()
        for i in range(n):
            a = (i + 0.5) / n
            p, q = arc.pfp(a - 0.001), arc.pfp(a + 0.001)
            blocks.add(RoundedRectangle(1.55, 0.6, corner_radius=0.12).set_fill(BLUE_E, 0.9).set_stroke(BLUE, 2)
                       .rotate(angle_of_vector(q - p)).move_to(arc.pfp(a)))
        beam = GlowDot(arc.pfp(0), color=WHITE, radius=0.4)
        self.play(LaggedStartMap(FadeIn, blocks, lag_ratio=0.1), FadeIn(facts[0]), run_time=1.2)
        self.play(ShowCreation(arc.set_stroke(RED, 3)), FadeIn(facts[1]), run_time=1.2)
        self.play(MoveAlongPath(beam, arc), FadeIn(facts[2]), run_time=max(self.left(), 1.5), rate_func=linear)
        self.done(0.7)
        self.clear_all()

    def cold(self):
        self.say("z3")
        amps = Integer(0, font_size=110).set_color(YELLOW)
        unit = label("amps", 60)
        a = ValueTracker(0)
        amps.add_updater(lambda m: m.set_value(int(a.get_value())).move_to([-0.4, 2.0, 0]))
        unit.move_to([2.6, 1.9, 0])
        cable = Rectangle(9, 0.55).move_to(0.6 * DOWN).set_stroke(ORANGE, 2).set_fill(ORANGE, 0.35)
        flow = GlowDots(np.zeros((60, 3)), color=YELLOW, radius=0.14)
        u = np.linspace(0, 1, 60, endpoint=False)
        rng = np.random.default_rng(1)
        ys = rng.uniform(-0.2, 0.2, 60)
        t = ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(dt * (0.02 + a.get_value() / 36000)))
        flow.add_updater(lambda m: m.set_points(np.stack([-4.5 + 9 * ((u + t.get_value()) % 1), -0.6 + ys, 0 * u], 1)))
        self.play(FadeIn(cable), FadeIn(amps), FadeIn(unit), run_time=0.8)
        self.add(t)
        self.play(FadeIn(flow), run_time=0.3)
        self.play(a.animate.set_value(11850), run_time=max(self.left(1) - 3.6, 1.5))
        copper = label("copper", 48, ORANGE).next_to(cable, DOWN, buff=0.35)
        self.play(Write(copper), run_time=0.6)
        self.play(cable.animate.set_fill(RED, 0.95).set_stroke(YELLOW, 5), run_time=1.6)
        self.upto(1)
        sc = label("superconductor", 48, BLUE).move_to(copper)
        self.play(FadeTransform(copper, sc), cable.animate.set_fill(BLUE_E, 0.7).set_stroke(BLUE, 2), run_time=1)
        self.wait(1.0)
        self.play(FadeOut(Group(amps, unit)), Group(cable, flow).animate.set_opacity(0.0), FadeOut(sc), run_time=0.5)
        self.remove(t)
        axis = NumberLine((0, 4, 1), width=10, include_numbers=True, stroke_color=GREY_A).move_to(0.6 * DOWN)
        k_lab = label("kelvin", 40, GREY_A).next_to(axis, DOWN, buff=0.35).align_to(axis, RIGHT)
        self.play(ShowCreation(axis), FadeIn(k_lab), run_time=0.8)
        marks = []
        for v, text, col in ((1.9, "LHC magnets: 1.9", BLUE), (2.7, "outer space: 2.7", PURPLE_B)):
            p = axis.n2p(v)
            up = 1.1 if v < 2 else 2.1
            lab = label(text, 48, col).move_to(p + up * UP + (1.6 * LEFT if v < 2 else 1.0 * RIGHT))
            marks.append(VGroup(Dot(p, radius=0.12).set_fill(col, 1), Line(p, p + (up - 0.35) * UP).set_stroke(col, 3), lab))
        self.play(FadeIn(marks[0]), run_time=0.8)
        self.upto(None, -1.6)
        self.play(FadeIn(marks[1]), run_time=0.8)
        self.done(0.8)
        self.clear_all()


    def empty(self):
        self.say("z3b")
        # Distances from the Sun to scale; the inner planets sit almost on top of it
        y, x0, xn = 0.2, -5.8, 5.4
        line = Line([x0, y, 0], [xn, y, 0]).set_stroke(GREY_D, 2)
        planets = Group(GlowDot([x0, y, 0], color=YELLOW, radius=0.8))
        for au, size, col in ((1.0, 0.06, BLUE), (5.2, 0.15, ORANGE), (9.5, 0.13, YELLOW_E), (19.2, 0.1, TEAL), (30.1, 0.1, BLUE_D)):
            planets.add(Dot([x0 + (xn - x0) * au / 30.1, y, 0], radius=size).set_fill(col, 1))
        names = VGroup(label("Earth", 34, BLUE).next_to(planets[1], DOWN, buff=0.35),
                       label("Neptune", 34, BLUE_D).next_to(planets[5], DOWN, buff=0.35))
        far = ValueTracker(0)
        start = planets[1].get_x()
        proton = GlowDot(color=RED, radius=0.45)
        # Out above the line and back below it
        proton.add_updater(lambda m: m.move_to([
            interpolate(start, xn, 1 - abs(1 - 2 * far.get_value())), y + 0.3 * math.sin(TAU * far.get_value()), 0]))
        trail = TracingTail(proton, time_traced=0.8, stroke_color=RED, stroke_width=(0, 6))
        unit = label("billion km", 54).move_to([1.6, 2.5, 0])
        count = DecimalNumber(0, num_decimal_places=1, font_size=80).set_color(YELLOW)
        count.add_updater(lambda m: m.set_value(10 * far.get_value()).next_to(unit, LEFT, buff=0.3))
        self.play(ShowCreation(line), FadeIn(planets), FadeIn(names), run_time=1.2)
        self.play(FadeIn(proton), FadeIn(unit), FadeIn(count), run_time=0.6)
        self.add(trail)
        self.play(far.animate.set_value(1), run_time=max(self.left(1) - 0.7, 2), rate_func=linear)
        self.upto(1, -0.4)
        self.clear_all(0.4)

        rng = np.random.default_rng(12)
        n = 700
        pos = np.stack([rng.uniform(-7, 7, n), rng.uniform(-1.4, 1.4, n)], 1)
        vel = rng.normal(0, 0.9, (n, 2))
        keep = ValueTracker(n)
        freeze = ValueTracker(0)
        walls = VGroup(*(Line([-7.2, s * 1.55, 0], [7.2, s * 1.55, 0]) for s in (1, -1))).set_stroke(GREY_A, 6)
        gas = GlowDots(np.zeros((n, 3)), color=WHITE, radius=0.12)

        def drift(m, dt):
            pos[:] += vel * dt
            out = np.abs(pos[:, 0]) > 7
            vel[out, 0] = -np.sign(pos[out, 0]) * np.abs(vel[out, 0])
            hit = np.abs(pos[:, 1]) > 1.42
            pos[hit, 1] = np.sign(pos[hit, 1]) * 1.42
            vel[hit, 1] = -np.sign(pos[hit, 1]) * np.abs(vel[hit, 1])
            if freeze.get_value() > 0:
                vel[hit] = 0
            pts = on_plane(pos)
            pts[int(keep.get_value()):] = 50
            m.set_points(pts)
        gas.add_updater(drift)
        self.play(ShowCreation(walls, lag_ratio=0), FadeIn(gas), run_time=0.8)
        proton = get_proton(0.13).move_to([-7.6, 0, 0])
        self.play(proton.animate.move_to([-1.0, 0.0, 0]), run_time=1.3, rate_func=linear)
        self.play(Flash(proton.get_center(), color=ORANGE), proton.animate.move_to([1.2, 1.5, 0]), run_time=0.5, rate_func=linear)
        self.play(FadeOut(proton), run_time=0.3)
        level = Tex(R"10^{-13} \text{ atmospheres}", font_size=64).set_color(YELLOW).move_to(2.6 * UP)
        self.play(keep.animate.set_value(26), Write(level), run_time=2.4)
        self.upto(2)
        ice = label("frozen onto the walls", 48, BLUE).move_to(2.5 * DOWN)
        freeze.set_value(1)
        vel[:, 1] = np.where(np.abs(vel[:, 1]) < 0.7, 0.7 * np.where(vel[:, 1] < 0, -1, 1), vel[:, 1])
        self.play(walls.animate.set_stroke(BLUE), Write(ice), run_time=1.2)
        self.wait(max(self.left() - 1.6, 0.3))
        proton.move_to([-7.6, 0, 0])
        self.play(proton.animate.move_to([7.8, 0, 0]), run_time=1.8, rate_func=linear)
        self.done(0.6)
        self.clear_all()


class L24_Ramp(NarratedScene):
    def construct(self):
        self.radius()
        self.ramp()
        self.light()

    def radius(self):
        self.say("b5")
        c = 3.2 * LEFT
        ring = Circle(radius=2.7).move_to(c).set_stroke(GREY_C, 2)
        magnets = VGroup(*(Arc(i * TAU / 16 + 0.06, TAU / 16 - 0.12, radius=2.7).shift(c) for i in range(16))).set_stroke(BLUE, 12)
        kw = {"font_size": 64, "t2c": {"B": B_COLOR, "p": P_COLOR, "q": RED}}
        rule = Tex(R"p = q B r", **kw)
        b_val = Tex(R"B \approx 8 \text{ T}", font_size=64, t2c={"B": B_COLOR})
        solve = Tex(R"r = {p \over q B}", **kw)
        val = Tex(R"\approx 2.8 \text{ km}", font_size=68).set_color(YELLOW)
        VGroup(rule, b_val, solve, val).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(3.6 * RIGHT)
        self.play(ShowCreation(ring), Write(rule), run_time=1.0)
        self.play(ShowCreation(magnets), Write(b_val), run_time=1.6)
        self.upto(1)
        self.play(TransformMatchingShapes(rule.copy(), solve), run_time=1.2)
        line = Line(c, c + 2.6 * rotate_vector(RIGHT, 35 * DEG)).set_stroke(YELLOW, 4)
        r_lab = label("2.8 km", 44, YELLOW).move_to(line.pfp(0.5) + 0.4 * UL)
        self.play(Write(val), ShowCreation(line), Write(r_lab), run_time=1.2)
        self.done(0.5)
        self.clear_all()

    def ramp(self):
        axes = Axes((0, 24, 5), (0, 8, 2), width=9.5, height=4.6, axis_config={"stroke_color": GREY_A})
        axes.move_to(0.4 * DOWN + 0.3 * RIGHT)
        axes.x_axis.add_numbers((5, 10, 15, 20), font_size=30)
        axes.y_axis.add_numbers((2, 4, 6), font_size=30)
        x_lab = label("minutes", 36).next_to(axes.x_axis, DOWN, buff=0.45)
        y_lab = label("beam energy (TeV)", 36, P_COLOR).next_to(axes.y_axis, UP, buff=0.2).align_to(axes, LEFT)

        def energy(t):  # smooth ends, linear middle
            s = clip((t - 1) / 19.4, 0, 1)
            return 0.45 + 6.35 * (0.8 * s + 0.2 * smooth(s))
        graph = axes.get_graph(energy, x_range=(0, 24, 0.1)).set_stroke(P_COLOR, 5)
        full = graph.copy()
        a = ValueTracker(0)
        laps_lab = label("laps", 48).to_corner(UR, buff=0.8)
        laps = Integer(0, font_size=60).set_color(YELLOW)

        def count(m):
            m.set_value(int(a.get_value() * 24 * 60 * 11245)).next_to(laps_lab, LEFT, buff=0.25)
            on_baseline((laps_lab, 0), (m, 0))
        laps.add_updater(count)
        graph.add_updater(lambda m: m.pointwise_become_partial(full, 0, a.get_value()))
        dot = GlowDot(color=WHITE, radius=0.35)
        dot.add_updater(lambda m: m.move_to(graph.get_end()))
        self.say("b6")
        self.play(ShowCreation(axes), FadeIn(x_lab), FadeIn(y_lab), run_time=1.0)
        self.add(graph)
        self.play(FadeIn(VGroup(laps, laps_lab)), FadeIn(dot), run_time=0.4)
        self.play(a.animate.set_value(1), run_time=max(self.left(), 2), rate_func=linear)
        self.done()
        self.clear_all()

    def light(self):
        self.say("z4")
        t = ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(dt))
        groups = []
        for y, col, text, rays in ((1.6, RED, "proton", 1), (-1.9, BLUE, "electron", 16)):
            path = ArcBetweenPoints(np.array([-6.2, y - 0.5, 0]), np.array([3.2, y - 0.5, 0]), angle=-0.55)
            groups.append(self.emitter(path, col, text, rays, y, t))
        self.play(ShowCreation(groups[0][0]), ShowCreation(groups[1][0]), run_time=1.0)
        self.add(t)
        self.play(*(FadeIn(g[1]) for g in groups), run_time=0.8)
        self.upto(1, -3.6)
        times = Tex(R"\times 10^{13}", font_size=84).set_color(YELLOW).move_to([5.2, -1.6, 0])
        whisper = label("a whisper", 48, GREY_A).move_to([5.2, 1.7, 0])
        self.play(Write(whisper), run_time=0.7)
        self.play(Write(times), run_time=0.9)
        self.upto(1, -0.45)
        self.remove(t)
        self.clear_all(0.45)

        name = label("electrons in the same tunnel", 48, BLUE).to_edge(UP, buff=0.6)
        energy = ValueTracker(1.0)
        bar = Rectangle(9, 0.9).set_stroke(GREY_A, 3).move_to(0.3 * UP)
        left = bar.get_left()
        inner = Rectangle(9, 0.9).set_fill(P_COLOR, 0.8).set_stroke(width=0)
        inner.add_updater(lambda m: m.set_width(9 * energy.get_value(), stretch=True).move_to(left, LEFT))
        e_lab = label("beam energy", 40, P_COLOR).next_to(bar, DOWN, buff=0.3).align_to(bar, LEFT)
        loss = Tex(R"-3\% \text{ every lap}", font_size=66).set_color(RED).move_to(2.2 * DOWN)
        self.play(Write(name), ShowCreation(bar), FadeIn(inner), FadeIn(e_lab), run_time=1.1)
        shown = False
        while self.left() > 1.7:
            anims = [] if shown else [FadeIn(loss)]
            shown = True
            self.play(energy.animate.set_value(0.967), *anims, run_time=0.9, rate_func=linear)
            self.play(energy.animate.set_value(1.0), Flash(bar.get_right(), color=YELLOW), run_time=0.5)
        self.done(0.7)
        self.clear_all()

    def emitter(self, path, color, text, n_rays, y, t):
        """A charge following a bend, shedding light along the tangent."""
        period = 3.0

        def where(u):
            return path.pfp(clip(u, 0, 1))
        dot = GlowDot(color=color, radius=0.6)
        dot.add_updater(lambda m: m.move_to(where((t.get_value() / period) % 1)))
        rays = VGroup()

        def shine(m):
            u = (t.get_value() / period) % 1
            new = []
            for i in range(n_rays):
                born = (i + 0.5) / n_rays
                age = (u - born) * period
                if age > 0:
                    p = where(born)
                    d = normalize(where(min(born + 0.01, 1)) - where(born - 0.01))
                    fade = math.exp(-1.3 * age) * (1.0 if n_rays > 1 else 0.35)
                    new.append(Line(p + 3.4 * age * d, p + (3.4 * age + 0.8) * d).set_stroke(YELLOW, 4 if n_rays > 1 else 2, fade))
            m.set_submobjects(new)
        rays.add_updater(shine)
        lab = label(text, 44, color).move_to([-5.4, y + 0.75, 0])
        return path.set_stroke(GREY_C, 2), Group(rays, dot, lab)


class L25_Protect(NarratedScene):
    def construct(self):
        self.stray()
        self.dump()

    def stray(self):
        self.say("z5")
        cars = VGroup()
        for i in range(6):
            body = RoundedRectangle(1.75, 0.95, corner_radius=0.14).set_fill(BLUE_E if i < 5 else RED_E, 1).set_stroke(WHITE, 2)
            windows = VGroup(*(Square(0.26).set_fill(YELLOW, 0.8).set_stroke(width=0) for _ in range(4))).arrange(RIGHT, buff=0.13)
            windows.move_to(body.get_center() + 0.12 * UP)
            wheels = VGroup(*(Circle(radius=0.14).set_fill(GREY_D, 1).set_stroke(WHITE, 1.5).move_to(
                body.get_bottom() + dx * RIGHT) for dx in (-0.5, 0.5)))
            cars.add(VGroup(body, windows, wheels).shift(1.9 * i * RIGHT))
        cars.move_to(16 * LEFT + 0.2 * UP)
        rail = Line(8 * LEFT, 8 * RIGHT).set_stroke(GREY_B, 4).next_to(cars, DOWN, buff=0.02).set_x(0)
        facts = label("400 tons at 160 km/h", 60, YELLOW).move_to(2.4 * UP)
        equal = label("one beam", 60, RED).move_to(2.2 * DOWN)
        self.play(ShowCreation(rail), run_time=0.5)
        T = self.left(1) - 1.0
        self.play(cars.animate.shift(18.5 * RIGHT), FadeIn(equal, time_span=(0.4, 1.2)),
                  FadeIn(facts, time_span=(T - 3.4, T - 2.4)), run_time=T, rate_func=rush_from)
        self.upto(1, -0.4)
        self.clear_all(0.4)

        # Turns of the coil around the pipe. One gets warm, and the warmth spreads
        coil = VGroup()
        for layer in range(3):
            for i in range(26 + 6 * layer):
                a = i * TAU / (26 + 6 * layer)
                coil.add(Square(0.3).rotate(a).move_to((1.55 + 0.38 * layer) * rotate_vector(RIGHT, a)))
        coil.shift(2.4 * LEFT)
        coil.set_fill(BLUE_E, 0.9).set_stroke(BLUE, 1.5)
        pipe = Circle(radius=1.15).move_to(2.4 * LEFT).set_stroke(GREY_A, 3)
        beam = GlowDot(2.4 * LEFT, color=RED, radius=0.6)
        cold = label("superconducting", 46, BLUE).move_to([3.9, 1.3, 0])
        self.play(FadeIn(coil), FadeIn(pipe), FadeIn(beam), Write(cold), run_time=1)
        hit = coil[2].get_center()
        joule = label("a few millijoules", 46, YELLOW).move_to([3.9, 0.3, 0])
        stray = GlowDot(2.4 * LEFT, color=RED, radius=0.35)
        self.play(stray.animate.move_to(hit), Write(joule), run_time=0.9, rate_func=linear)
        self.remove(stray)
        order = sorted(coil, key=lambda m: get_norm(m.get_center() - hit))
        warm = label("no longer", 46, RED).move_to([3.9, -0.7, 0])
        self.play(Flash(hit, color=YELLOW), LaggedStart(*(m.animate.set_fill(RED, 0.95).set_stroke(ORANGE) for m in order),
                                                       lag_ratio=0.03), FadeIn(warm, time_span=(1, 1.8)), run_time=2.4)
        self.upto(2, -0.4)
        self.clear_all(0.4)

        rng = np.random.default_rng(4)
        n = 1800
        core = rng.normal(0, 0.24, n)
        halo = rng.random(n) < 0.12
        core[halo] = rng.normal(0, 0.62, halo.sum())
        x0 = rng.uniform(-7.6, 7.6, n)
        gap = ValueTracker(2.6)
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        dead = np.zeros(n, bool)
        dots = GlowDots(np.zeros((n, 3)), color=RED, radius=0.08)

        def fly(m, dt):
            x = (x0 + 5 * clock.get_value() + 7.6) % 15.2 - 7.6
            dead[:] |= (np.abs(core) > gap.get_value()) & (np.abs(x) < 1.2)
            m.set_points(np.stack([np.where(dead, 50, x), core, 0 * x], 1))
        dots.add_updater(fly)
        jaws = VGroup(*(Rectangle(2.4, 2.6).set_fill(GREY_D, 1).set_stroke(GREY_A, 2) for _ in range(2)))
        jaws[0].add_updater(lambda m: m.move_to([0, gap.get_value() + 1.3, 0]))
        jaws[1].add_updater(lambda m: m.move_to([0, -gap.get_value() - 1.3, 0]))
        self.add(clock)
        self.play(FadeIn(dots), FadeIn(jaws), run_time=0.7)
        carbon = label("carbon", 46).move_to([2.4, 2.3, 0])
        self.play(gap.animate.set_value(0.52), Write(carbon), run_time=2.2)
        few = label("a few mm", 46, YELLOW).move_to([-3.0, 2.3, 0])
        self.play(Write(few), run_time=0.8)
        self.done(0.8)
        self.remove(clock)
        self.clear_all()

    def dump(self):
        self.say("z6")
        c, R = np.array([-2.6, 0.0, 0]), 2.6
        ring = Circle(radius=R).move_to(c).set_stroke(GREY_B, 3)
        top = c + R * UP
        kick = Square(0.6).move_to(top).set_fill(YELLOW_E, 0.9).set_stroke(YELLOW, 2)
        end = np.array([5.4, 3.3, 0])
        out = Line(top, end).set_stroke(GREY_D, 2)
        block = Rectangle(1.3, 0.8).rotate(angle_of_vector(end - top)).move_to(end).set_fill(GREY_D, 1).set_stroke(WHITE, 2)
        k_lab = label("kickers", 44, YELLOW).next_to(kick, DOWN, buff=0.25)
        d_lab = label("beam dump", 44).next_to(block, DOWN, buff=0.35)
        # The beam as a chain of bunches, leaving through the kicker once it fires
        n = 90
        s = ValueTracker(0)
        fired = ValueTracker(-1)
        lap = TAU * R

        def update(m):
            pts = []
            for i in range(n):
                d = s.get_value() - i / n * 0.94 * lap  # distance travelled since passing the kicker
                f = fired.get_value()
                if f >= 0:
                    passed = math.floor(d / lap) * lap  # last passage of the kicker
                    since = d - passed
                    if s.get_value() - since >= f - 1e-6:
                        q = top + min(since * 1.4, get_norm(end - top)) * normalize(end - top)
                        pts.append(q)
                        continue
                    if s.get_value() - f > since + lap:
                        pts.append(end)
                        continue
                a = PI / 2 - d / R
                pts.append(c + R * rotate_vector(RIGHT, a))
            m.set_points(np.array(pts))
        beam = GlowDots(np.zeros((n, 3)), color=RED, radius=0.16)
        beam.add_updater(update)
        self.play(ShowCreation(ring), ShowCreation(out), FadeIn(kick), FadeIn(block), run_time=0.8)
        T = max(self.left(1) - 0.8 - 2.6, 1.0)
        k = math.ceil(T * 9 / lap)
        self.play(FadeIn(beam, time_span=(0, 0.4)), Write(k_lab, time_span=(0, 0.8)), Write(d_lab, time_span=(0, 0.8)),
                  s.animate.set_value(k * lap - 0.02), run_time=T, rate_func=linear)
        fired.set_value(k * lap - 0.02)
        self.play(s.animate.set_value((k + 1.6) * lap), kick.animate.set_fill(YELLOW, 1), Flash(top, color=YELLOW),
                  run_time=2.8, rate_func=linear)
        self.upto(1, -0.1)
        self.clear_all(0.4)

        face = Circle(radius=3.0).set_fill(GREY_E, 1).set_stroke(GREY_B, 3).move_to(1.6 * LEFT)
        words = label("graphite", 48, GREY_A).move_to([4.0, 1.2, 0])
        u = np.linspace(0, 1, 300)
        ang = 0.6 * PI - 1.55 * TAU * u
        rad = 2.3 - 1.35 * u
        curl = polyline(np.stack([-1.6 + rad * np.cos(ang), rad * np.sin(ang), 0 * u], 1), ORANGE, 14)
        hot = curl.copy().set_stroke(YELLOW, 5)
        spot = GlowDot(color=WHITE, radius=0.7)
        self.play(FadeIn(face), Write(words), run_time=0.7)
        spot.add_updater(lambda m: m.move_to(curl.get_end()))
        self.add(curl, hot, spot)
        self.play(ShowCreation(curl), ShowCreation(hot), run_time=max(self.left() - 0.6, 2), rate_func=linear)
        lap_lab = label("under 0.1 ms", 44, YELLOW).next_to(words, DOWN, buff=0.3)
        self.play(FadeOut(spot), FadeIn(lap_lab), run_time=0.6)
        self.done(0.8)
        self.clear_all()


class L26_Target(S08_Machine):
    def construct(self):
        self.targets()
        self.done(0.7)
        self.clear_all()


class L27_Luminosity(NarratedScene):
    def construct(self):
        self.squeeze()
        self.formula()
        self.crossing()

    def squeeze(self):
        self.say("x1")
        rng = np.random.default_rng(2)
        n = 900
        shape = np.stack([rng.normal(0, 0.9, n), rng.normal(0, 0.55, n)], 1)
        other = np.stack([rng.normal(0, 0.9, n), rng.normal(0, 0.55, n)], 1)
        x = ValueTracker(6.0)
        a, b = GlowDots(np.zeros((n, 3)), color=RED, radius=0.07), GlowDots(np.zeros((n, 3)), color=BLUE, radius=0.07)
        a.add_updater(lambda m: m.set_points(on_plane(shape, x.get_value() * LEFT)))
        b.add_updater(lambda m: m.set_points(on_plane(other, x.get_value() * RIGHT)))
        labs = VGroup(Tex("10^{11}", font_size=64).set_color(RED).move_to([-4, 2, 0]),
                      Tex("10^{11}", font_size=64).set_color(BLUE).move_to([4, 2, 0]))
        self.play(FadeIn(a), FadeIn(b), FadeIn(labs), run_time=0.9)
        self.play(x.animate.set_value(-9), run_time=self.left(1) - 0.9, rate_func=lambda t: 0.5 * (t + smooth(t)))
        self.play(FadeOut(labs), run_time=0.3)
        self.remove(a, b)

        # Envelope of the beam through the final lenses: it widens there and shrinks to a waist at the centre
        def env(s, tight):
            s = abs(s)
            lens = 4.4
            waist = interpolate(0.8, 0.05, tight)
            peak = interpolate(0.8, 1.7, tight)
            if s < lens:
                return math.sqrt(waist**2 + (peak**2 - waist**2) * (s / lens)**2)
            return interpolate(peak, 0.8, smooth(clip((s - lens) / 2.4, 0, 1)))
        tight = ValueTracker(0)
        ss = np.linspace(-7.2, 7.2, 200)
        body = VMobject()

        def draw(m):
            e = np.array([env(s, tight.get_value()) for s in ss])
            m.set_points_as_corners(np.concatenate([
                np.stack([ss, e, 0 * e], 1), np.stack([ss[::-1], -e[::-1], 0 * e], 1), [[ss[0], e[0], 0]]]))
            m.set_fill(RED, 0.35).set_stroke(RED, 3)
        body.add_updater(draw)
        lenses = VGroup(*(get_lens(4.6, True, 0.6).move_to([s * 4.4, 0, 0]) for s in (-1, 1)))
        self.play(FadeIn(body), FadeIn(lenses), run_time=0.7)
        self.play(tight.animate.set_value(1), run_time=2.0)
        size = Tex(R"\approx 10 \; \mu\text{m}", font_size=60).set_color(YELLOW).move_to([0, 1.5, 0])
        point = Arrow(size.get_bottom(), 0.12 * UP, buff=0.12).set_color(YELLOW)
        self.play(Write(size), GrowArrow(point), run_time=0.8)
        self.upto(2, -3.0)
        hair = Circle(radius=1.05).set_fill(GREY_BROWN, 0.5).set_stroke(GREY_A, 2).move_to([-1.0, -2.6, 0])
        tiny = Dot(radius=0.15).set_fill(YELLOW, 1).move_to([1.4, -2.6, 0])
        h_lab = label("hair", 40).next_to(hair, LEFT, buff=0.25)
        t_lab = label("beam", 40, YELLOW).next_to(tiny, RIGHT, buff=0.25)
        self.play(FadeIn(VGroup(hair, tiny, h_lab, t_lab)), run_time=0.8)
        self.upto(2, -0.4)
        self.clear_all(0.4)

        x.set_value(5.0)
        a.add_updater(lambda m: m.set_points(on_plane(shape * [1, 0.45], x.get_value() * LEFT)))
        b.add_updater(lambda m: m.set_points(on_plane(other * [1, 0.45], x.get_value() * RIGHT)))
        pairs = label("about 50 collisions", 60, YELLOW).move_to(2.5 * UP)
        self.play(FadeIn(a), FadeIn(b), run_time=0.4)
        self.play(x.animate.set_value(0.6), run_time=1.0, rate_func=linear)
        sparks = [Flash([rng.normal(0, 0.8), rng.normal(0, 0.25), 0], color=YELLOW, flash_radius=0.35, line_length=0.15)
                  for _ in range(14)]
        self.play(x.animate.set_value(-0.6), LaggedStart(*sparks, lag_ratio=0.05), Write(pairs), run_time=1.3, rate_func=linear)
        self.play(x.animate.set_value(-9), run_time=max(self.left(), 1.2), rate_func=rush_into)
        self.done(0.4)
        self.clear_all()

    def formula(self):
        self.say("x2")
        f = Tex(R"L = {N_1 N_2 \, n_b \, f \over 4 \pi \, \sigma_x \sigma_y}", font_size=110,
                t2c={"N_1": RED, "N_2": BLUE, "n_b": GREEN, R"\sigma_x": YELLOW, R"\sigma_y": YELLOW})
        f.move_to(0.9 * UP)
        name = label("luminosity", 60).to_edge(UP, buff=0.35)
        self.play(Write(name), run_time=0.9)
        self.play(Write(f), run_time=2.0)
        first = self.left(1)
        notes = VGroup(label("protons per bunch", 44, RED), label("number of bunches", 44, GREEN), label("size of the spot", 44, YELLOW))
        for m in notes:
            m.move_to(1.6 * DOWN)
        parts = (VGroup(f["N_1"], f["N_2"]), VGroup(f["n_b"]), VGroup(f[R"\sigma_x"], f[R"\sigma_y"]))
        gap = (first - 0.3) / 3
        last = None
        for part, note in zip(parts, notes):
            out = [FadeOut(last)] if last else []
            self.play(FadeIn(note), *out, *(FlashAround(p, color=note.get_color()) for p in part), run_time=1.1)
            self.wait(max(gap - 1.1, 0.05))
            last = note
        self.upto(1)
        more = VGroup(*(Arrow(DOWN, UP).set_height(0.65).set_color(GREEN).next_to(p, UP, buff=0.12) for p in (*parts[0], *parts[1])))
        less = VGroup(*(Arrow(UP, DOWN).set_height(0.65).set_color(GREEN).next_to(p, DOWN, buff=0.12) for p in parts[2]))
        self.play(FadeOut(last), name.animate.to_corner(UL, buff=0.6), run_time=0.6)
        self.wait(1.4)
        self.play(LaggedStartMap(GrowArrow, VGroup(*more, *less), lag_ratio=0.3), run_time=1.8)
        price = VGroup(label("space charge", 50, RED), label("wakes", 50, YELLOW), label("electron clouds", 50, BLUE))
        price.arrange(RIGHT, buff=1.0).move_to(2.6 * DOWN)
        self.upto(None, -5.2)
        self.play(LaggedStartMap(FadeIn, price, shift=0.3 * UP, lag_ratio=0.7), run_time=2.4)
        self.done(0.7)
        self.clear_all()

    def crossing(self):
        self.say("x3")
        tilt = ValueTracker(0)
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        gap, v = 2.2, 1.6
        rng = np.random.default_rng(5)
        blob = np.stack([rng.normal(0, 0.2, 70), rng.normal(0, 0.09, 70)], 1)

        def line(sign, color):
            dots = GlowDots(np.zeros((9 * 70, 3)), color=color, radius=0.09)

            def update(m):
                s = (np.arange(9) - 4) * gap + (clock.get_value() * v) % gap
                a = tilt.get_value()
                pts = [on_plane(rot(blob, sign * a), np.array([sign * q * math.cos(a), -q * math.sin(a), 0])) for q in s]
                m.set_points(np.concatenate(pts))
            dots.add_updater(update)
            return dots
        red, blue = line(1, RED), line(-1, BLUE)
        spots = VGroup(*(Circle(radius=0.34).move_to([k * gap / 2, 0, 0]) for k in range(-5, 6))).set_stroke(YELLOW, 3)
        self.add(clock)
        self.play(FadeIn(red), FadeIn(blue), run_time=0.9)
        dist = label("7.5 m", 44).move_to([0, 1.5, 0])
        brace = Line([-gap / 2, 1.0, 0], [gap / 2, 1.0, 0]).set_stroke(WHITE, 3)
        self.wait(1.2)
        self.play(FadeIn(dist), ShowCreation(brace), run_time=0.7)
        self.play(ShowCreation(spots, lag_ratio=0.1), run_time=1.2)
        self.wait(max(self.left(1) - 9.2, 0.1))
        self.play(FadeOut(dist), FadeOut(brace), tilt.animate.set_value(13 * DEG),
                  *(FadeOut(c) for i, c in enumerate(spots) if i != 5), run_time=1.8)
        self.upto(1, -0.4)
        self.remove(clock)
        self.clear_all(0.4)

        chart = TuneMap(2.6 * LEFT, 6.4)
        qx, qy = chart.quiet_spot()
        spot = chart.to_point(qx, qy)
        self.play(FadeIn(chart), run_time=1.0)
        # The other beam's lens is strongest for small swings, which spreads the tunes into a wedge
        jx, jy = rng.exponential(1.0, 1500), rng.exponential(1.0, 1500)
        reach = 0.6
        spread = np.stack([-reach / (1 + 0.7 * jx + 0.35 * jy), -reach / (1 + 0.35 * jx + 0.7 * jy)], 1)
        spread -= spread.mean(0)
        push = ValueTracker(0)
        cloud = GlowDots(np.zeros((1500, 3)), color=TEAL, radius=0.06)
        cloud.add_updater(lambda m: m.set_points(on_plane(spread * (0.15 + push.get_value()), spot)))
        lens = get_lens(3.2, True, 0.7).move_to([4.6, 0.3, 0]).set_stroke(BLUE, 3)
        l_lab = label("the other beam", 44, BLUE).move_to([4.6, 2.4, 0])
        q_lab = Tex("Q", font_size=72).set_color(YELLOW).next_to(chart, LEFT, buff=0.2)
        self.play(FadeIn(cloud), FadeIn(lens), Write(l_lab), run_time=1.0)
        self.play(push.animate.set_value(1.0), run_time=2.2)
        self.play(push.animate.set_value(0.6), Write(q_lab), run_time=1.6)
        self.upto(None, -3.4)
        self.play(self.frame.animate.set_height(3.2).move_to(spot), FadeOut(VGroup(lens, l_lab, q_lab)), run_time=2.4)
        self.done(0.8)
        self.clear_all()
        self.frame.to_default_state()


class L28_Collision(S08_Machine):
    def construct(self):
        self.collision()


class L29_Outro(JourneyScene):
    def construct(self):
        self.recap()
        self.bucket()
        self.credits()

    def recap(self):
        cx = Complex()
        frame = self.frame
        start, end = cx.view(-1), cx.view(3, 1.25)
        frame.set_height(start[1]).move_to(start[0])
        self.say("o0")
        self.add(cx.linac, cx.rings)
        self.zoom(start, end, self.left(1) - 0.1)
        words = VGroup(label("push", 60, E_COLOR), label("bend", 60, B_COLOR), label("focus", 60, GREEN)).arrange(RIGHT, buff=0.55)
        words.move_to(1.1 * UP)
        on_baseline((words[1], 0), (words[0], 1), (words[2], 0))
        words.set_backstroke(BLACK, 8).fix_in_frame()
        self.play(LaggedStartMap(FadeIn, words, lag_ratio=0.9), run_time=max(self.left() - 0.2, 2))
        self.done(0.5)
        self.leave_map()

    def bucket(self):
        # A cloud held together by its own errors
        phi_s = 150 * DEG
        phi_u = PI - phi_s
        rng = np.random.default_rng(4)
        phi, delta = rng.uniform(-2.0, 2.4, 4200) + phi_s, rng.uniform(-1.6, 1.6, 4200)

        def ham(p, d):
            return 0.5 * d**2 + np.cos(p) + p * math.sin(phi_s)
        depth = (ham(phi, delta) - ham(phi_s, 0)) / (ham(phi_u, 0) - ham(phi_s, 0))
        keep = (depth < 0.97) & (phi > phi_u)
        state = {"now": (phi[keep], delta[keep])}
        depth = depth[keep]
        dots = GlowDots(np.zeros((len(depth), 3)), radius=0.085)
        rgba = np.ones((len(depth), 4))
        rgba[:, :3] = color_to_rgb(YELLOW) + depth[:, None] * (color_to_rgb(BLUE) - color_to_rgb(YELLOW))
        dots.set_rgba_array(rgba)
        up = ValueTracker(0)

        def step(m, dt):
            for _ in range(2):
                state["now"] = synchrotron_step(*state["now"], 1.1 * dt, phi_s)
            p, d = state["now"]
            m.set_points(np.stack([(p - phi_s) * 2.3 + 0.8, d * 1.9 + up.get_value(), 0 * p], 1))
        dots.add_updater(step)
        self.say("o1")
        self.play(FadeIn(dots), run_time=2)
        self.upto(1, -0.3)
        quote = VGroup(
            label("Don't demand perfection.", 54),
            label("Arrange the forces so the mistakes fix themselves.", 54, YELLOW),
        ).arrange(DOWN, buff=0.3).to_edge(DOWN, buff=0.45)
        self.play(up.animate.set_value(0.9), Write(quote[0]), run_time=2)
        self.upto(None, -3.6)
        self.play(Write(quote[1]), run_time=2.4)
        self.done(2.0)
        self.play(FadeOut(quote), dots.animate.set_opacity(0.0), run_time=1.0)
        self.clear()

    def credits(self):
        lines = VGroup(
            label("Animated with ManimGL", 44),
            label("Journey inspired by CERN's film ``From Linac to the LHC'' (2014)", 36, GREY_A),
            label("Physics and numbers: CERN AXEL lectures, R. Steerenberg (2023)", 36, GREY_A),
            label("Original score synthesised in Python, narration by Kokoro TTS", 36, GREY_A),
            label("In the style of 3Blue1Brown, not affiliated with it or with CERN", 36, GREY_A),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(lines, lag_ratio=0.1), run_time=1)
        self.wait(5)
        self.play(FadeOut(lines), run_time=1)
        self.wait(0.3)
