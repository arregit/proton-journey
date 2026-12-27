"""Part 2: bending, phase stability, focusing."""
from common import *


class S05_Bend(NarratedScene):
    def construct(self):
        self.perpendicular()
        self.cyclotron()
        self.synchrotron()
        self.numbers()

    def perpendicular(self):
        crosses = get_crosses(14, 8, 0.8, opacity=0.45)
        R, center = 2.1, 2.8 * LEFT + 0.3 * DOWN
        ang = ValueTracker(-PI / 2)
        rate = ValueTracker(1.2)
        ang.add_updater(lambda m, dt: m.increment_value(rate.get_value() * dt))

        def pos():
            return center + R * rotate_vector(RIGHT, ang.get_value())
        proton = get_proton()
        proton.add_updater(lambda m: m.move_to(pos()))

        def vec(direction, color):
            arrow = Arrow(ORIGIN, RIGHT, buff=0)

            def update(m):
                d = direction(ang.get_value())
                m.become(Arrow(pos() + 0.12 * d, pos() + 1.35 * d, buff=0, thickness=4).set_color(color))
            arrow.add_updater(update)
            return arrow
        v_arrow = vec(lambda a: rotate_vector(UP, a), V_COLOR)
        f_arrow = vec(lambda a: rotate_vector(LEFT, a), YELLOW)
        v_lab = Tex(R"\vec{v}", font_size=48).set_color(V_COLOR)
        v_lab.add_updater(lambda m: m.move_to(pos() + 1.65 * rotate_vector(UP, ang.get_value())))
        f_lab = Tex(R"\vec{F}", font_size=48).set_color(YELLOW)
        f_lab.add_updater(lambda m: m.move_to(pos() + 1.65 * rotate_vector(LEFT, ang.get_value())))
        b_lab = label(R"$\vec{B}$ into the screen", 36, B_COLOR).set_backstroke(BLACK, 10).to_corner(UL, buff=0.35)

        self.say("b1")
        self.play(FadeIn(crosses, lag_ratio=0.005), Write(b_lab), run_time=1.6)
        self.add(ang)
        self.play(FadeIn(proton), GrowArrow(v_arrow), FadeIn(v_lab), run_time=0.8)
        tail = TracingTail(proton, time_traced=5.4, stroke_color=RED, stroke_width=(1, 4))
        self.add(tail, proton, v_arrow)
        self.upto(1, -0.3)
        self.play(FadeIn(f_arrow), FadeIn(f_lab), run_time=0.7)
        work = Tex(R"\vec{F} \perp \vec{v}", font_size=66, t2c={R"\vec{F}": YELLOW, R"\vec{v}": V_COLOR})
        work.set_backstroke(BLACK, 12).move_to(3.6 * RIGHT + 1.8 * UP)
        same = label("speed never changes", 42).set_backstroke(BLACK, 12).next_to(work, DOWN, buff=0.4)
        self.play(Write(work), run_time=1)
        self.wait(1.2)
        self.play(Write(same), run_time=1.2)
        self.done()

        # qvB = pv/r
        self.say("b2")
        circ = Circle(radius=R).move_to(center).set_stroke(WHITE, 1.5, 0.6)
        r_line = always_redraw(lambda: Line(center, pos()).set_stroke(GREY_A, 2))
        r_lab = Tex("r", font_size=48).set_backstroke(BLACK, 8)
        r_lab.add_updater(lambda m: m.move_to(
            center + 0.5 * R * rotate_vector(RIGHT, ang.get_value())
            + 0.28 * rotate_vector(UP, ang.get_value())))
        self.play(FadeOut(VGroup(work, same)), ShowCreation(circ), run_time=1.2)
        self.play(FadeOut(f_arrow), FadeOut(f_lab), FadeIn(r_line), FadeIn(r_lab), run_time=0.8)
        self.upto(1)
        kw = {"font_size": 72, "t2c": {"v": V_COLOR, "B": B_COLOR, "p": P_COLOR, "q": RED}}
        eq1 = Tex(R"q v B = {p v \over r}", **kw).move_to(3.5 * RIGHT + 0.6 * UP).set_backstroke(BLACK, 12)
        eq2 = Tex(R"q B = {p \over r}", **kw).move_to(eq1).set_backstroke(BLACK, 12)
        eq3 = Tex(R"p = q B r", **{**kw, "font_size": 96}).move_to(eq1).set_backstroke(BLACK, 12)
        self.play(Write(eq1), run_time=1.6)
        self.upto(2)
        self.play(TransformMatchingTex(eq1, eq2), run_time=1)
        self.wait(1.2)
        self.play(TransformMatchingTex(eq2, eq3), run_time=1.2)
        box = SurroundingRectangle(eq3, buff=0.3).set_stroke(YELLOW, 3)
        self.play(ShowCreation(box), run_time=0.8)
        self.done()
        self.remove(ang)
        self.play(FadeOut(Group(crosses, b_lab, proton, tail, v_arrow, v_lab, circ, r_line, r_lab, box)),
                  eq3.animate.set_height(0.55).to_corner(UR, buff=0.5), run_time=0.8)
        self.eq = eq3

    def cyclotron(self):
        center = 0.4 * DOWN + 1.2 * LEFT
        dees = VGroup(*(
            Sector(radius=3.2, start_angle=s * PI / 2, angle=PI).shift(center + s * 0.12 * LEFT)
            for s in (1, -1)
        ))
        dees.set_fill(BLUE_E, 0.35).set_stroke(BLUE, 2)
        turns = 11
        # Momentum steps at each of the two gap crossings per turn, so r grows like sqrt(n)
        n_half = 2 * turns
        pos = center + 0.35 * DOWN
        spiral = VMobject()
        arcs = []
        for i in range(n_half):
            r = 3.0 * math.sqrt((i + 1) / n_half)
            sgn = 1 if i % 2 == 0 else -1
            start_a = -PI / 2 if i % 2 == 0 else PI / 2
            c = np.array([center[0], pos[1] + sgn * r, 0])
            arc = [c + r * np.array([math.cos(a), math.sin(a), 0]) for a in np.linspace(start_a, start_a + PI, 24)]
            arcs += arc if i == 0 else arc[1:]
            pos = arc[-1]
        spiral.set_points_smoothly(arcs)
        spiral.move_to(center).set_stroke(RED, 3)
        if spiral.get_height() > 6.1:
            spiral.set_height(6.1)
        path = spiral.copy()
        a = ValueTracker(0)
        spiral.add_updater(lambda m: m.pointwise_become_partial(path, 0, a.get_value()))
        proton = get_proton(0.13)
        proton.add_updater(lambda m: m.move_to(path.quick_point_from_proportion(a.get_value())))
        name = label("cyclotron", 60, YELLOW).move_to(4.8 * RIGHT + 0.3 * DOWN)
        trend = Tex(R"p \uparrow \quad \Rightarrow \quad r \uparrow", font_size=60)
        trend[0].set_color(P_COLOR)
        trend.next_to(name, UP, buff=0.7)

        self.say("b3")
        self.play(FadeIn(dees), run_time=1)
        self.add(spiral)
        self.play(FadeIn(proton), run_time=0.4)
        self.add(spiral, proton)
        self.play(a.animate.set_value(0.35), run_time=2.5, rate_func=linear)
        self.play(Write(trend), a.animate.set_value(0.5), run_time=1.2, rate_func=linear)
        self.play(a.animate.set_value(0.9), run_time=max(self.left(1), 1), rate_func=linear)
        self.play(Write(name), a.animate.set_value(1), run_time=1.2, rate_func=linear)
        self.done()
        self.dees, self.spiral, self.cyc_proton = dees, spiral, proton
        self.cyc_text = VGroup(name, trend)
        self.center = center

    def synchrotron(self):
        center = self.center
        width = VGroup(Line(3.2 * LEFT, 3.2 * RIGHT)).shift(center + 3.35 * DOWN)
        width[0].add_tip(width=0.2, length=0.2)
        width[0].add_tip(at_start=True, width=0.2, length=0.2)
        size = label("5.6 km", 48).set_backstroke(BLACK, 10).move_to(center)
        self.say("b4")
        self.play(FadeOut(Group(self.spiral, self.cyc_proton, self.cyc_text)),
                  ShowCreation(width), Write(size), run_time=1.5)
        self.upto(1, -0.1)

        # Ring of dipoles with fixed radius; B tracks p
        R = 2.6
        n = 16
        magnets = VGroup(*(
            AnnularSector(inner_radius=R - 0.32, outer_radius=R + 0.32,
                          start_angle=TAU * i / n + 0.05, angle=TAU / n - 0.1).shift(center)
            for i in range(n)
        )).set_stroke(BLUE, 2).set_fill(BLUE, 0.05)
        ring = Circle(radius=R).move_to(center).set_stroke(GREY_B, 1.5)
        self.play(FadeOut(self.dees), FadeOut(width), FadeOut(size),
                  LaggedStartMap(FadeIn, magnets, lag_ratio=0.05), ShowCreation(ring), run_time=1.2)
        level = ValueTracker(0.07)
        base = np.array([4.0, -2.3, 0])
        bars = VGroup()
        for i, (tex, col) in enumerate((("p", P_COLOR), ("B", B_COLOR))):
            b = Rectangle(0.7, 1).set_fill(col, 0.8).set_stroke(WHITE, 1)
            b.base = base + i * 1.4 * RIGHT
            b.add_updater(lambda m: m.set_height(3.2 * level.get_value(), stretch=True).move_to(m.base, DOWN))
            bars.add(b)
        labs = VGroup(*(Tex(t, font_size=60).set_color(c).next_to(b.base, DOWN)
                        for t, c, b in zip("pB", (P_COLOR, B_COLOR), bars)))
        magnets.add_updater(lambda m: m.set_fill(BLUE, 0.05 + 0.75 * level.get_value()))
        ang = ValueTracker(0)
        ang.add_updater(lambda m, dt: m.increment_value(3.6 * dt))
        proton = get_proton(0.13)
        proton.add_updater(lambda m: m.move_to(center + R * rotate_vector(RIGHT, ang.get_value())))
        tail = TracingTail(proton, time_traced=0.6, stroke_color=RED, stroke_width=(0, 6))
        self.add(ang, tail)
        self.play(FadeIn(proton), FadeIn(bars), Write(labs), run_time=0.8)
        self.play(level.animate.set_value(1), run_time=max(self.left(2), 1), rate_func=linear)
        name = label("synchrotron", 60, YELLOW).move_to(center)
        self.play(Write(name), run_time=1)
        self.done()
        self.ring_mobs = Group(magnets, ring, proton, tail, name)
        self.play(FadeOut(Group(bars, labs)), run_time=0.4)
        self.ang = ang
        magnets.clear_updaters()

    def numbers(self):
        self.say("b5")
        kw = {"font_size": 54, "t2c": {"B": B_COLOR, "p": P_COLOR, "q": RED}}
        b_val = Tex(R"B \approx 8.1 \text{ T}", font_size=54, t2c={"B": B_COLOR})
        solve = Tex(R"r = {p \over q B}", **kw)
        val = Tex(R"\approx 2.8 \text{ km}", font_size=60).set_color(YELLOW)
        VGroup(b_val, solve, val).arrange(DOWN, buff=0.45, aligned_edge=LEFT).move_to(4.5 * RIGHT + 0.3 * DOWN)
        self.play(Write(b_val))
        self.upto(1)
        self.play(TransformMatchingShapes(self.eq.copy(), solve), run_time=1.2)
        self.play(Write(val), run_time=1)
        c = self.center
        r_line = Line(c, c + 2.6 * rotate_vector(RIGHT, 35 * DEG)).set_stroke(YELLOW, 4)
        r_lab = label("2.8 km", 40, YELLOW).set_backstroke(BLACK, 10)
        r_lab.move_to(r_line.pfp(0.55) + 0.35 * UL)
        self.play(FadeOut(self.ring_mobs[4]), ShowCreation(r_line), Write(r_lab), run_time=1)
        self.done()
        self.remove(self.ang)
        self.clear_all()

        # Ramp
        axes = Axes((0, 24, 5), (0, 8, 2), width=9.5, height=4.6, axis_config={"stroke_color": GREY_A})
        axes.move_to(0.4 * DOWN + 0.3 * RIGHT)
        axes.x_axis.add_numbers((5, 10, 15, 20), font_size=30)
        axes.y_axis.add_numbers((2, 4, 6), font_size=30)
        x_lab = label("minutes", 36).next_to(axes.x_axis, DOWN, buff=0.45)
        y_lab = label("beam energy (TeV)", 36, P_COLOR).next_to(axes.y_axis, UP, buff=0.2).align_to(axes, LEFT)

        def ramp(t):  # smooth ends, linear middle
            s = clip((t - 1) / 19.4, 0, 1)
            return 0.45 + 6.35 * (0.8 * s + 0.2 * smooth(s))
        graph = axes.get_graph(ramp, x_range=(0, 24, 0.1)).set_stroke(P_COLOR, 5)
        laps = Integer(0, font_size=60).set_color(YELLOW)
        laps_lab = label("laps", 48).to_corner(UR, buff=0.8)
        a = ValueTracker(0)

        def count(m):
            m.set_value(int(a.get_value() * 24 * 60 * 11245))
            m.next_to(laps_lab, LEFT, buff=0.25)
            on_baseline((laps_lab, 0), (m, 0))
        laps.add_updater(count)
        full = graph.copy()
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


PHI_S = 150 * DEG
PHI_U = PI - PHI_S


class S06_Phase(NarratedScene):
    def construct(self):
        self.imperfect()
        self.timing()
        self.cloud()

    def imperfect(self):
        self.say("t1")
        words = VGroup(label("push", 66, E_COLOR), label("bend", 66, B_COLOR), label("repeat", 66))
        words.arrange(RIGHT, buff=1.2)
        on_baseline((words[1], 0), (words[0], 1), (words[2], 0))
        self.play(LaggedStartMap(FadeIn, words, shift=0.3 * UP, lag_ratio=0.6), run_time=2.2)
        self.upto(1, -0.2)
        proton = get_proton(0.2)
        self.play(FadeOut(words), FadeIn(proton), run_time=0.8)
        self.wait(1.4)
        rng = np.random.default_rng(3)
        pts = np.zeros((2500, 3))
        pts[:, 0] = rng.normal(0, 1.7, len(pts))
        pts[:, 1] = rng.normal(0, 0.45, len(pts))
        cloud = GlowDots(pts, color=RED, radius=0.07)
        count = Tex(R"\sim 10^{11} \text{ protons}", font_size=54).to_edge(DOWN, buff=1.2)
        start = cloud.copy().set_points(pts * 0.001)
        self.add(start)
        self.play(start.animate.set_points(pts), FadeOut(proton), run_time=1.5)
        self.play(Write(count), run_time=1)
        self.upto(2)
        drift = np.zeros_like(pts)
        drift[:, 0] = rng.normal(0, 4, len(pts))
        drift[:, 1] = rng.normal(0, 2.2, len(pts))
        self.play(start.animate.set_points(pts + drift), FadeOut(count), rate_func=rush_into,
                  run_time=self.left() + 0.3)
        self.play(FadeOut(start), run_time=0.6)

    def timing(self):
        # Left: the ring, top view. Right: the cavity voltage.
        c = 4.0 * LEFT + 0.4 * DOWN
        R = 1.9
        ring = Circle(radius=R).move_to(c).set_stroke(GREY_B, 2)
        cav = Rectangle(0.5, 0.7).set_fill(YELLOW, 0.4).set_stroke(YELLOW, 2).move_to(c + R * UP)
        cav_lab = label("cavity", 34, YELLOW).next_to(cav, UP, buff=0.12)

        axes = Axes((0, TAU, PI), (-1.3, 1.3, 1), width=7, height=4,
                    axis_config={"include_ticks": False, "stroke_color": GREY_A})
        axes.move_to(3.0 * RIGHT + 0.4 * DOWN)
        wave = axes.get_graph(np.sin).set_stroke(E_COLOR, 4)
        x_lab = label("arrival time", 34).next_to(axes.x_axis.get_right(), UP, buff=0.2).shift(0.7 * LEFT)
        y_lab = label("voltage", 34, E_COLOR).next_to(axes.y_axis, UP, buff=0.15)

        self.say("t2")
        self.play(ShowCreation(axes), FadeIn(x_lab), FadeIn(y_lab), ShowCreation(ring), run_time=1.4)
        self.play(ShowCreation(wave), FadeIn(cav), Write(cav_lab), run_time=1.6)
        self.upto(1)

        def kick(phi, color, tex_dir):
            p = axes.c2p(phi, math.sin(phi))
            line = Line(axes.c2p(phi, 0), p).set_stroke(color, 4)
            return Group(line, GlowDot(p, color=color, radius=0.35), Dot(p, radius=0.07).set_fill(color, 1).set_stroke(width=0))
        ideal = kick(PHI_S, WHITE, UP)
        ideal_lab = label("ideal", 34).next_to(ideal[1].get_center(), UR, buff=0.12)

        # Ideal particle's laps
        lap = ValueTracker(-0.5)
        p0 = GlowDot(color=WHITE, radius=0.4)
        p0.add_updater(lambda m: m.move_to(c + R * rotate_vector(UP, -TAU * lap.get_value())))
        self.play(FadeIn(p0), run_time=0.3)
        self.play(lap.animate.set_value(0), rate_func=linear, run_time=0.8)
        self.play(FadeIn(ideal), Write(ideal_lab), Flash(cav, color=YELLOW, flash_radius=0.6),
                  lap.animate.set_value(0.5), rate_func=linear, run_time=0.8)
        self.play(lap.animate.set_value(1), rate_func=linear, run_time=0.8)
        self.play(lap.animate.set_value(1.5), Flash(cav, color=YELLOW, flash_radius=0.6), rate_func=linear, run_time=0.8)
        self.done(0.2)

        def laggard(color, dr, dphi):
            """Orbit displaced by dr that arrives shifted by dphi (exaggerated)."""
            mid = c + dr * DOWN
            path = Circle(radius=R + dr).move_to(mid).set_stroke(color, 2, 0.8)
            dot = GlowDot(color=color, radius=0.4)
            frac = dphi / TAU / 1.6

            def update(m):
                t = lap.get_value()
                a = t * (1 - frac) if t < 1 else t - frac
                m.move_to(mid + (R + dr) * rotate_vector(UP, -TAU * a))
            dot.add_updater(update)
            return path, dot

        # High energy: wide, late, smaller push
        self.say("t3")
        hi_path, hi = laggard(RED, 0.33, 0.45)
        hi_lab = label("extra energy", 34, RED).next_to(ring, DOWN, buff=0.85)
        # First, side by side on the same circle: more energy, but no more speed
        lap.set_value(-0.5)
        twin = GlowDot(color=RED, radius=0.4)
        twin.add_updater(lambda m: m.move_to(c + R * rotate_vector(UP, -TAU * (lap.get_value() - 0.045))))
        self.play(FadeIn(twin), Write(hi_lab), run_time=1)
        self.play(lap.animate.set_value(2), rate_func=linear, run_time=max(self.left(1) - 0.3, 1))
        self.upto(1)
        lap.set_value(0)
        self.remove(twin)
        self.add(hi)
        self.play(ShowCreation(hi_path), run_time=0.8)
        self.play(lap.animate.set_value(1), rate_func=linear, run_time=max(self.left(2) - 0.7, 1.5))
        late = kick(PHI_S + 0.38, RED, UP)
        late_lab = label("late", 34, RED).next_to(late[1].get_center(), RIGHT, buff=0.18)
        self.play(FadeIn(late), Write(late_lab), run_time=0.7)
        small = label("smaller push", 38, RED).next_to(axes, DOWN, buff=0.05).shift(0.6 * RIGHT)
        self.upto(2, 0.4)
        self.play(Write(small), FocusOn(late[1], opacity=0.15), run_time=1)
        self.done()

        # Low energy: tight, early, bigger push
        self.say("t4")
        lo_path, lo = laggard(BLUE, -0.33, -0.45)
        lo_lab = label("too little energy", 34, BLUE).move_to(hi_lab)
        self.play(FadeOut(Group(hi, hi_path, hi_lab, small)), run_time=0.4)
        lap.set_value(0)
        self.play(FadeIn(lo), FadeIn(lo_path), Write(lo_lab), run_time=0.8)
        self.play(lap.animate.set_value(1), rate_func=linear, run_time=2.2)
        early = kick(PHI_S - 0.55, BLUE, UP)
        early_lab = label("early", 34, BLUE).next_to(early[1].get_center(), UR, buff=0.12)
        big = label("bigger push", 38, BLUE).move_to(small)
        self.play(FadeIn(early), Write(early_lab), Write(big), run_time=0.9)
        self.upto(1)
        arrows = VGroup(
            CurvedArrow(late[1].get_center() + 0.3 * RIGHT + 0.15 * UP, ideal[1].get_center() + 0.12 * UP + 0.12 * RIGHT, angle=1.2),
            CurvedArrow(early[1].get_center() + 0.12 * UP, ideal[1].get_center() + 0.2 * UP, angle=-1.2),
        ).set_color(GREEN)
        self.play(FadeOut(VGroup(ideal_lab, late_lab, early_lab)), ShowCreation(arrows[0]), ShowCreation(arrows[1]), run_time=1)
        self.done(0.6)
        self.clear_all()

    def cloud(self):
        # Voltage on top and the longitudinal phase plane below, sharing one horizontal axis
        x_rng = (-3.0, 3.6)
        W = 12.0
        top = Axes((*x_rng, 1), (-1.2, 1.2, 1), width=W, height=1.5,
                   axis_config={"include_ticks": False, "stroke_color": GREY_C, "stroke_width": 2})
        bot = Axes((*x_rng, 1), (-2.1, 2.1, 1), width=W, height=5,
                   axis_config={"include_ticks": False, "stroke_color": GREY_B, "stroke_width": 2})
        top.to_edge(UP, buff=0.2)
        bot.next_to(top, DOWN, buff=0.15)
        bot.shift((top.c2p(0, 0) - bot.c2p(0, 0))[0] * RIGHT)
        wave = top.get_graph(lambda x: math.sin(x + PHI_S)).set_stroke(E_COLOR, 3)
        link = DashedLine(top.c2p(0, math.sin(PHI_S)), bot.c2p(0, 2.0)).set_stroke(GREY_B, 1.5)
        top_dot = GlowDot(top.c2p(0, math.sin(PHI_S)), color=WHITE, radius=0.3)
        x_lab = VGroup(label("early", 34, GREY_A).move_to(bot.c2p(-2.6, -0.2)), label("late", 34, GREY_A).move_to(bot.c2p(3.2, -0.2)))
        y_lab = label("extra energy", 34, GREY_A).next_to(bot.c2p(0, 2.0), LEFT, buff=0.15)

        rng = np.random.default_rng(1)
        n = 3500
        phi = rng.uniform(-2.0, 2.3, n)
        delta = rng.uniform(-1.6, 1.6, n)
        # Colour by the invariant: warm near the ideal particle, blue near the edge
        ham = 0.5 * delta**2 + np.cos(phi + PHI_S) + (phi + PHI_S) * math.sin(PHI_S)
        h0 = math.cos(PHI_S) + PHI_S * math.sin(PHI_S)
        h1 = math.cos(PHI_U) + PHI_U * math.sin(PHI_S)
        depth = (ham - h0) / (h1 - h0)
        trapped = (depth < 1) & (phi + PHI_S > PHI_U)
        colors = color_to_rgb(YELLOW) + np.clip(depth, 0, 1)[:, None] * (color_to_rgb(RED) - color_to_rgb(YELLOW))
        colors[~trapped] = color_to_rgb(BLUE_D)
        self.state = [phi + PHI_S, delta]
        dots = GlowDots(np.zeros((n, 3)), radius=0.07)

        def to_points(state):
            x, d = state
            return bot.c2p(np.array(x) - PHI_S, np.array(d))
        dots.set_points(to_points(self.state))
        rgba = np.ones((n, 4))
        rgba[:, :3] = colors

        def paint(m):
            pts = to_points(self.state)
            m.set_points(pts)
            y = pts[:, 1]
            low, high = bot.c2p(0, -2.1)[1], bot.c2p(0, 2.05)[1]
            vis = np.clip((y - low) / 0.4, 0, 1) * np.clip((high - y) / 0.3, 0, 1)
            vis *= (np.abs(pts[:, 0]) < 7.3)
            rgba[:, 3] = vis * alpha.get_value()
            m.set_rgba_array(rgba)
        alpha = ValueTracker(0)
        speed = ValueTracker(0)

        def step(m, dt):
            h = speed.get_value() * dt
            if h > 0:
                for _ in range(2):
                    self.state = list(synchrotron_step(*self.state, h / 2, PHI_S))
            paint(m)
        dots.add_updater(step)
        ideal = GlowDot(bot.c2p(0, 0), color=WHITE, radius=0.35)

        self.say("t5")
        self.play(ShowCreation(top), ShowCreation(wave), FadeIn(top_dot), run_time=1.2)
        self.play(ShowCreation(bot), ShowCreation(link), run_time=0.8)
        self.play(Write(x_lab), run_time=0.9)
        self.add(dots)
        self.play(alpha.animate.set_value(1), FadeIn(ideal), run_time=1.0)
        self.wait(max(self.left(1) - 1.6, 0.1))
        self.play(Write(y_lab), run_time=1)
        self.upto(1, -0.3)
        self.play(speed.animate.set_value(2.6), run_time=1.5)
        self.done(1.6)

        self.say("t6")
        self.wait(0.6)
        phis, ds = separatrix(PHI_S)
        edge = VMobject().set_points_as_corners(np.concatenate([
            bot.c2p(phis - PHI_S, ds), bot.c2p(phis[::-1] - PHI_S, -ds[::-1])]))
        edge.set_stroke(WHITE, 3)
        self.play(ShowCreation(edge), run_time=2)
        self.upto(1, 0.2)
        bunch = label("a bunch", 44).set_backstroke(BLACK, 10).next_to(edge, RIGHT, buff=0.35).shift(0.9 * UP)
        self.play(Write(bunch), run_time=0.8)
        self.done(1.4)
        self.clear_all()


class S07_Focus(NarratedScene):
    def construct(self):
        self.drift()
        self.quadrupole()
        self.lens_pair()
        self.fodo()

    def drift(self):
        pipe = VGroup(Line(8 * LEFT, 8 * RIGHT).shift(1.2 * UP), Line(8 * LEFT, 8 * RIGHT).shift(1.2 * DOWN))
        pipe.set_stroke(GREY_B, 6)
        axis = DashedLine(7 * LEFT, 7 * RIGHT).set_stroke(GREY_C, 1.5)
        bad = get_proton(0.13)
        a, b = 6.5 * LEFT, 3.0 * RIGHT + 1.15 * UP
        path = Line(a, b)
        self.say("f1")
        bad.move_to(a)
        self.play(ShowCreation(pipe, lag_ratio=0), ShowCreation(axis), run_time=1.4)
        self.wait(1.6)
        ang = Arc(0, path.get_angle(), radius=3.0, arc_center=a).set_stroke(YELLOW, 3)
        self.play(FadeIn(bad), run_time=0.4)
        tail = TracingTail(bad, time_traced=4, stroke_color=RED, stroke_width=(2, 4))
        self.add(tail)
        self.play(ShowCreation(ang), run_time=0.7)
        self.play(bad.animate.move_to(b), rate_func=linear, run_time=2.6)
        burst = GlowDot(b, color=ORANGE, radius=0.2)
        self.play(burst.animate.set_radius(1.4).set_opacity(0), Flash(b, color=ORANGE), FadeOut(bad), run_time=0.7)
        self.upto(1)
        lens = get_lens(2.0, True, 0.6).move_to(1.0 * LEFT)
        y_l = path.pfp((-1 - a[0]) / (b[0] - a[0]))[1]
        good = VMobject().set_points_as_corners([a, [-1, y_l, 0], [6.8, 0, 0]]).set_stroke(GREEN, 4)
        self.play(FadeIn(lens, scale=0.7), ShowCreation(good), run_time=1.1)
        self.done(1.0)
        self.remove(tail)
        self.clear_all(0.5)

    def quadrupole(self):
        # Four hyperbolic pole tips
        poles = VGroup()
        s = 1.15
        for k in range(4):
            u = np.linspace(-1.05, 1.05, 30)
            # hyperbola 2xy = s^2, in the first quadrant
            pts = np.array([[s / math.sqrt(2) * math.exp(t), s / math.sqrt(2) * math.exp(-t), 0] for t in u])
            outer = [[2.9, pts[-1][1], 0], [2.9, 2.9, 0], [pts[0][0], 2.9, 0]]
            pole = VMobject().set_points_as_corners([*pts, *outer, pts[0]])
            pole.rotate(k * PI / 2, about_point=ORIGIN)
            # A field of (y, x) points outward along the first diagonal, so that pole is a south
            col = BLUE_E if k % 2 == 0 else RED_E
            pole.set_fill(col, 0.8).set_stroke(WHITE, 1.5)
            letter = label("S" if k % 2 == 0 else "N", 54).move_to(2.2 * rotate_vector(normalize(UR), k * PI / 2) * 1.12)
            poles.add(VGroup(pole, letter))
        poles.shift(3.1 * LEFT)
        c = 3.1 * LEFT

        lines = VGroup()
        # B = (y, x) up to a constant: lines satisfy x^2 - y^2 = const
        for h in (0.45, 0.9, 1.3):
            for k in range(4):
                t = np.linspace(-1, 1, 30) * math.acosh(max(1.62 / h, 1.01))
                pts = np.array([[h * math.cosh(q), h * math.sinh(q), 0] for q in t])
                pts = pts[np.abs(2 * pts[:, 0] * pts[:, 1]) < s**2 * 0.97]
                ln = VMobject().set_points_smoothly(pts).rotate(k * PI / 2, about_point=ORIGIN)
                lines.add(ln)
        lines.set_stroke(B_COLOR, 2, 0.7).shift(c)

        self.say("f2")
        self.play(LaggedStartMap(FadeIn, poles, lag_ratio=0.2), run_time=1.8)
        self.play(ShowCreation(lines, lag_ratio=0.05), run_time=1.6)

        # Forces on a proton heading out of the page: F = q v z x B = k(-x, +y)
        g = Axes((-1.2, 1.2, 1), (-1.2, 1.2, 1), width=4.4, height=4.4,
                 axis_config={"include_ticks": False, "stroke_color": GREY_A}).move_to(3.6 * RIGHT)
        g_line = g.get_graph(lambda x: -x, x_range=(-1.1, 1.1)).set_stroke(YELLOW, 5)
        g_x = label("horizontal offset", 32).next_to(g.x_axis.get_right(), UP, buff=0.15).shift(0.8 * LEFT)
        g_y = label("force", 36, YELLOW).next_to(g.y_axis, UP, buff=0.1)
        self.play(ShowCreation(g), FadeIn(g_x), FadeIn(g_y), run_time=1)

        x = ValueTracker(0.0)
        proton = get_proton(0.12)
        proton.add_updater(lambda m: m.move_to(c + x.get_value() * RIGHT))
        force = Arrow(ORIGIN, RIGHT)

        def upd(m):
            f = -0.95 * x.get_value()
            if abs(f) < 0.04:
                f = 0.04 * (np.sign(f) or 1)
            p = c + x.get_value() * RIGHT + 0.2 * UP
            m.become(Arrow(p, p + f * RIGHT, buff=0, thickness=4).set_color(YELLOW))
        force.add_updater(upd)
        gdot = GlowDot(color=RED, radius=0.4)
        gdot.add_updater(lambda m: m.move_to(g.c2p(x.get_value() / 1.1, -x.get_value() / 1.1)))
        self.play(FadeIn(proton), FadeIn(force), FadeIn(gdot), ShowCreation(g_line), run_time=0.9)
        t = max(self.left(), 3)
        self.play(x.animate.set_value(1.1), run_time=0.45 * t)
        self.play(x.animate.set_value(-1.1), run_time=0.55 * t)
        self.done()
        self.play(FadeOut(Group(g, g_line, g_x, g_y, gdot, proton, force)), run_time=0.5)

        # Squeeze and stretch
        self.say("f3")
        rng = np.random.default_rng(5)
        r = 0.72 * np.sqrt(rng.uniform(0, 1, 900))
        th = rng.uniform(0, TAU, 900)
        pts = np.stack([r * np.cos(th), r * np.sin(th), 0 * r], axis=1)
        beam = GlowDots(pts + c, color=RED, radius=0.08)
        big_c = 3.6 * RIGHT
        beam2 = GlowDots(2.2 * pts + big_c, color=RED, radius=0.1)
        circle = Circle(radius=0.72 * 2.2).move_to(big_c).set_stroke(WHITE, 1.5, 0.6)
        self.play(FadeIn(beam), FadeIn(beam2), ShowCreation(circle), run_time=1.2)
        self.wait(1.3)
        sq = np.array([0.45, 1.0, 1])
        st = np.array([0.45, 1.65, 1])
        h_arr = VGroup(Arrow(2.4 * RIGHT, 1.2 * RIGHT, buff=0), Arrow(2.4 * LEFT, 1.2 * LEFT, buff=0)).shift(big_c).set_color(YELLOW)
        v_arr = VGroup(Arrow(1.0 * UP, 2.0 * UP, buff=0), Arrow(1.0 * DOWN, 2.0 * DOWN, buff=0)).shift(big_c).set_color(ORANGE)
        v_arr[0].shift(1.0 * UP)
        v_arr[1].shift(1.0 * DOWN)
        self.play(FadeIn(h_arr), run_time=0.5)
        self.play(beam.animate.set_points(pts * sq + c), beam2.animate.set_points(2.2 * pts * sq + big_c), run_time=1.5)
        self.upto(1)
        self.play(FadeIn(v_arr),
                  beam.animate.set_points(pts * st + c), beam2.animate.set_points(2.2 * pts * st + big_c), run_time=1.5)
        self.done()
        self.clear_all()

    def lens_pair(self):
        f, d = 4.0, 2.8
        x1, x2 = -2.4, -2.4 + d
        axis = Line(6.8 * LEFT, 6.8 * RIGHT).set_stroke(GREY_B, 1.5)
        shift = 0.75 * UP

        def ray(y0, first):
            """Thin lenses: slope changes by -y/f (focusing) or +y/f."""
            s1 = -y0 / f if first else y0 / f
            y2 = y0 + s1 * d
            s2 = s1 + (y2 / f if first else -y2 / f)
            x3 = 6.6
            return VMobject().set_points_as_corners(
                [[-6.6, y0, 0], [x1, y0, 0], [x2, y2, 0], [x3, y2 + s2 * (x3 - x2), 0]]
            ).set_stroke(RED, 3)

        def setup(first):
            l1 = get_lens(5.1, first, 0.6).move_to([x1, 0, 0])
            l2 = get_lens(5.1, not first, 0.6).move_to([x2, 0, 0])
            rays = VGroup(*(ray(y, first) for y in (1.5, 1.0, 0.5, -0.5, -1.0, -1.5)))
            return VGroup(l1, l2).shift(shift), rays.shift(shift)
        lenses, rays = setup(True)
        names = VGroup(label("focus", 40, BLUE).next_to(lenses[0], DOWN, buff=0.12),
                       label("defocus", 40, RED).next_to(lenses[1], DOWN, buff=0.12))

        def force_arrows(first):
            out = VGroup()
            y0 = 1.5
            y2 = y0 + (-1 if first else 1) * y0 / f * d
            for x, y, sgn in ((x1, y0, -1 if first else 1), (x2, y2, 1 if first else -1)):
                out.add(Arrow([x + 0.42, y, 0], [x + 0.42, y + sgn * 0.62 * y, 0], buff=0, thickness=4).set_color(YELLOW))
            return out.shift(shift)

        self.say("f4")
        self.play(ShowCreation(axis.shift(shift)), run_time=0.6)
        self.play(FadeIn(lenses[0], RIGHT), Write(names[0]), run_time=1)
        self.wait(0.8)
        self.play(FadeIn(lenses[1], LEFT), Write(names[1]), run_time=1)
        self.wait(0.8)
        q = label("cancel?", 54).to_edge(DOWN, buff=0.4)
        self.play(Write(q), run_time=0.8)
        self.upto(1)
        self.play(FadeOut(q), run_time=0.4)
        hero = rays[0].copy().set_stroke(YELLOW_B, 4)
        proton = get_proton(0.13)
        a = ValueTracker(0)
        full = hero.copy()

        def at_x(x):
            pts = full.get_anchors()
            return np.array([x, np.interp(x, pts[:, 0], pts[:, 1]), 0])

        def upd(m):
            m.move_to(at_x(interpolate(-6.6, 6.6, a.get_value())))
        proton.add_updater(upd)
        trace = VMobject()

        def upd_trace(m):
            x = interpolate(-6.6, 6.6, a.get_value())
            pts = [p for p in full.get_anchors() if p[0] < x] + [at_x(x)]
            m.set_points_as_corners(pts if len(pts) > 1 else [pts[0], pts[0] + 1e-3 * RIGHT]).set_stroke(YELLOW_B, 4)
        trace.add_updater(upd_trace)
        fa = force_arrows(True)
        to1, to2 = (x1 + 6.6) / 13.2, (x2 + 6.6) / 13.2
        self.add(trace, proton)
        self.play(a.animate.set_value(to1), run_time=1.2, rate_func=linear)
        self.play(GrowArrow(fa[0]), run_time=0.5)
        self.play(a.animate.set_value(to2), run_time=2.0, rate_func=linear)
        self.play(GrowArrow(fa[1]), run_time=0.5)
        self.wait(max(self.left() - 3.0, 0.1))
        self.play(a.animate.set_value(1), LaggedStartMap(ShowCreation, rays, lag_ratio=0.05), run_time=2.0, rate_func=linear)
        formula = Tex(R"{1 \over F} = {1 \over f} - {1 \over f} + {d \over f^2} > 0", font_size=44,
                      t2c={R"{d \over f^2}": YELLOW, "F": GREEN})
        formula.to_edge(DOWN, buff=0.25)
        self.play(FadeIn(formula, 0.2 * UP), run_time=0.7)
        self.done(0.5)

        # Swap
        self.say("f5")
        trace.clear_updaters()
        proton.clear_updaters()
        lenses2, rays2 = setup(False)
        names2 = VGroup(label("defocus", 40, RED).next_to(lenses2[0], DOWN, buff=0.12),
                        label("focus", 40, BLUE).next_to(lenses2[1], DOWN, buff=0.12))
        self.play(
            FadeOut(Group(rays, trace, proton, fa)),
            lenses[0].animate(path_arc=0.8).move_to(lenses2[1]),
            lenses[1].animate(path_arc=0.8).move_to(lenses2[0]),
            FadeTransform(names[0], names2[1]), FadeTransform(names[1], names2[0]),
            run_time=1.3,
        )
        full = rays2[0].copy()
        a.set_value(0)
        proton.add_updater(upd)
        trace.add_updater(upd_trace)
        fa = force_arrows(False)
        proton.update()
        trace.update()
        self.add(trace, proton)
        self.play(a.animate.set_value(to1), run_time=0.7, rate_func=linear)
        self.play(GrowArrow(fa[0]), run_time=0.3)
        self.play(a.animate.set_value(to2), run_time=max(self.left(1) + 0.6, 1), rate_func=linear)
        self.play(GrowArrow(fa[1]), run_time=0.4)
        self.play(a.animate.set_value(1), LaggedStartMap(ShowCreation, rays2, lag_ratio=0.05), run_time=2.0, rate_func=linear)
        self.done(0.6)
        self.clear_all()

    def fodo(self):
        # Alternating thin lenses, 60 degrees of phase advance per cell
        l, f = 1.0, 1.0
        n = 13
        x0 = -6.4
        rng = np.random.default_rng(11)
        rows = Group()
        curves_all = []
        for sign, y_c, name in ((1, 1.75, "horizontal"), (-1, -1.85, "vertical")):
            # Matched beam: start mid-lens, where the ellipse is upright
            def matrix(s):
                half = np.array([[1, 0], [-s / (2 * f), 1]])
                dr = np.array([[1, l], [0, 1]])
                return half @ dr @ np.array([[1, 0], [s / f, 1]]) @ dr @ half
            M = matrix(sign)
            mu = math.acos(np.trace(M) / 2)
            beta = M[0, 1] / math.sin(mu)
            lenses = VGroup(*(
                get_lens(2.5, (sign * (-1)**k) > 0, 0.26).move_to([x0 + k * l, y_c, 0]) for k in range(n)
            ))
            axis = Line([x0 - 0.3, y_c, 0], [x0 + (n - 1) * l + 0.6, y_c, 0]).set_stroke(GREY_C, 1)
            curves = VGroup()
            eps = 0.26
            for i in range(26):
                amp = math.sqrt(rng.uniform(0.03, 1)) * eps
                ph = rng.uniform(0, TAU)
                y = math.sqrt(beta * amp) * math.cos(ph)
                yp = -math.sqrt(amp / beta) * math.sin(ph)
                pts = [[x0, y, 0]]
                yp -= sign * y / (2 * f)
                for k in range(1, n):
                    y = y + yp * l
                    pts.append([x0 + k * l, y, 0])
                    yp -= sign * (-1)**k * y / f
                c = VMobject().set_points_as_corners(np.array(pts) + y_c * UP)
                curves.add(c.set_stroke(interpolate_color(RED, YELLOW, i / 25), 1.8, 0.75))
            lab = label(name, 38).move_to([0, y_c + 1.5, 0])
            rows.add(Group(axis, lenses, lab))
            curves_all.append(curves)
        self.say("f6")
        self.play(LaggedStart(*(LaggedStartMap(FadeIn, r[1], lag_ratio=0.1) for r in rows), lag_ratio=0.1),
                  *(ShowCreation(r[0]) for r in rows), *(Write(r[2]) for r in rows), run_time=2.0)
        self.upto(1, -0.5)
        self.play(*(ShowCreation(c, lag_ratio=0.0) for cs in curves_all for c in cs),
                  run_time=self.left() - 0.2, rate_func=linear)
        self.done(1.0)
        self.clear_all()
