"""Part 3: the PS and the SPS. Transfers, transition, bunch splitting and instabilities."""
from kit import *
from scenes_a import S04_Speed
from scenes_b import S06_Phase


class L13_Transfer(JourneyScene):
    def construct(self):
        self.say("v0")
        _, ang = self.map_stop(1, "Proton Synchrotron", ("628 m around", R"2 GeV $\to$ 26 GeV"), run_time=3.0)
        self.done(0.6)
        self.remove(ang)
        self.leave_map()
        self.kick()
        self.landing()

    def kick(self):
        y0 = -0.9
        orbit = Line([-8, y0, 0], [8, y0, 0]).set_stroke(GREY_B, 2)
        kicker = Rectangle(1.6, 1.3).move_to([-3.6, y0, 0]).set_fill(YELLOW_E, 0.15).set_stroke(YELLOW, 2)
        k_lab = label("kicker", 40, YELLOW).next_to(kicker, DOWN, buff=0.15)
        x_s0, x_s1 = 1.4, 4.2
        wall = Rectangle(x_s1 - x_s0, 0.07).move_to([(x_s0 + x_s1) / 2, y0 + 0.62, 0]).set_fill(GREY_A, 1).set_stroke(width=0)
        septum = Rectangle(x_s1 - x_s0, 1.5).move_to([(x_s0 + x_s1) / 2, y0 + 1.4, 0])
        septum.set_fill(BLUE_E, 0.45).set_stroke(BLUE, 2)
        s_lab = label("always on", 40, BLUE).next_to(septum, UP, buff=0.15)
        w_lab = label("thin wall", 34, GREY_A).next_to(wall, DOWN, buff=0.7)
        slope = 1.05 / (x_s0 - (-3.6))
        exit_path = VMobject().start_new_path([-8, y0, 0])
        exit_path.add_line_to([-3.6, y0, 0])
        exit_path.add_line_to([x_s0, y0 + 1.05, 0])
        exit_path.add_quadratic_bezier_curve_to([(x_s0 + x_s1) / 2, y0 + 1.05 + slope * 1.4, 0], [x_s1, y0 + 2.6, 0])
        end_dir = normalize(np.array([1.4, 2.6 - 1.05 - slope * 1.4, 0]))
        exit_path.add_line_to(np.array([x_s1, y0 + 2.6, 0]) + 4 * end_dir)
        out_line = exit_path.copy().set_stroke(RED, 1.5, 0.4)

        # Position of the train; bunches past the switching point follow the exit path once the kicker is on
        speed = 2.7
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        spacing, n, gap = 1.5, 6, 3.4
        length = n * spacing + gap
        rng = np.random.default_rng(1)
        blob = np.stack([rng.normal(0, 0.17, 90), rng.normal(0, 0.07, 90)], 1)
        table = np.array([exit_path.pfp(a) for a in np.linspace(0, 1, 500)])
        seg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(table, axis=0), axis=1))])
        fire_at = {"s": None}
        train = GlowDots(np.zeros((3 * n * 90, 3)), color=RED, radius=0.1)

        def update(m):
            s = clock.get_value() * speed
            pts = []
            for rep in range(3):
                for i in range(n):
                    # distance along the line from the left edge, wrapping every three trains
                    d = (s - i * spacing - rep * length) % (3 * length)
                    entered = s - d  # when this bunch passed the left edge
                    if fire_at["s"] is not None and entered + 4.4 > fire_at["s"]:
                        if d > seg[-1] - 0.1 or entered > fire_at["s"] + length - gap:
                            pts.append(np.full((90, 3), 50.0))
                            continue
                        c = np.array([np.interp(d, seg, table[:, j]) for j in range(3)])
                        c2 = np.array([np.interp(d + 0.05, seg, table[:, j]) for j in range(3)])
                        pts.append(on_plane(rot(blob, -angle_of_vector(c2 - c)), c))
                    else:
                        pts.append(on_plane(blob, np.array([-8 + d, y0, 0])))
            m.set_points(np.concatenate(pts))
        train.add_updater(update)

        self.say("v1")
        self.play(ShowCreation(orbit), run_time=0.7)
        # Start the train so that a gap reaches the kicker just before the third beat
        first_free = 4.4 - 0.5 * gap
        clock.set_value((first_free / speed - (self.left(2) - 1.6)) % (length / speed) + 3 * length / speed)
        self.add(clock, train)
        self.play(FadeIn(train), run_time=0.5)
        self.play(FadeIn(kicker), FadeIn(septum), FadeIn(wall), run_time=0.9)
        self.upto(1)
        self.play(Write(k_lab), run_time=0.7)
        axes = Axes((0, 1, 1), (0, 1.2, 1), width=5.4, height=1.0, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        axes.move_to([-3.6, 2.6, 0])
        ax_lab = label("kicker field", 34, YELLOW).next_to(axes, UP, buff=0.12).align_to(axes, LEFT)
        off = polyline([axes.c2p(0, 0), axes.c2p(0.5, 0)], YELLOW, 4)
        on = polyline([axes.c2p(0.5, 0), axes.c2p(0.515, 1), axes.c2p(1, 1)], YELLOW, 4)
        self.play(ShowCreation(axes), FadeIn(ax_lab), run_time=0.7)
        self.play(ShowCreation(off), run_time=self.left(2) - 1.6, rate_func=linear)
        fire_at["s"] = clock.get_value() * speed
        self.play(kicker.animate.set_fill(YELLOW, 0.6), ShowCreation(on), FadeIn(out_line), run_time=1.0)
        self.play(Write(s_lab), Write(w_lab), run_time=0.9)
        self.done(0.8)
        self.remove(clock)
        self.clear_all()

    def landing(self):
        self.say("v2")
        cl, cr = 3.6 * LEFT + 0.1 * DOWN, 3.6 * RIGHT + 0.1 * DOWN
        n = 2600
        base = disc(n, 1.0, 7)
        planes = VGroup(*(VGroup(Line(2.6 * LEFT, 2.6 * RIGHT), Line(2.6 * DOWN, 2.6 * UP)).set_stroke(DIM, 1.5).move_to(c)
                          for c in (cl, cr)))
        ghosts = VGroup(*(Circle(radius=1.02).move_to(c).set_stroke(YELLOW, 2, 0.7) for c in (cl, cr)))
        heads = VGroup(label("shape fits", 46, GREEN).move_to([-3.6, 3.2, 0]), label("shape doesn't", 46, RED).move_to([3.6, 3.2, 0]))
        on_baseline((heads[0], 2), (heads[1], 2))
        off = base * [1.9, 1 / 1.9]
        t = ValueTracker(0)
        rate = ValueTracker(1.6)
        t.add_updater(lambda m, dt: m.increment_value(rate.get_value() * dt))
        good, bad = (GlowDots(np.zeros((n, 3)), color=col, radius=0.065) for col in (RED, RED))

        def turned(p):
            # Outer protons turn slightly slower
            return rot(p, t.get_value() * (1 - 0.055 * (p**2).sum(1)))
        good.add_updater(lambda m: m.set_points(on_plane(turned(base), cl)))
        bad.add_updater(lambda m: m.set_points(on_plane(turned(off), cr)))
        self.play(ShowCreation(planes), FadeIn(ghosts[0]), run_time=1)
        self.wait(1.4)
        self.add(t)
        self.play(FadeIn(good), Write(heads[0]), run_time=1)
        self.upto(1)
        t.set_value(0)
        self.play(FadeIn(bad), FadeIn(ghosts[1]), Write(heads[1]), run_time=1)
        self.wait(1.6)
        self.play(rate.animate.set_value(6), run_time=1.5)
        self.upto(None, -2.6)
        final = Circle(radius=1.92).move_to(cr).set_stroke(RED, 4)
        self.play(ShowCreation(final), run_time=1.2)
        self.done(0.8)
        self.remove(t)
        self.clear_all()


class L14_Speed(S04_Speed):
    pass


class L15_Transition(NarratedScene):
    def construct(self):
        self.race()
        self.curve()

    def race(self):
        c, R, dR = 3.0 * LEFT + 0.2 * DOWN, 2.3, 0.5
        inner = Circle(radius=R).move_to(c).set_stroke(GREY_A, 2)
        outer = Circle(radius=R + dR).move_to(c + dR * DOWN).set_stroke(YELLOW, 2)
        lap = ValueTracker(0)
        ratio = ValueTracker(1.13)  # angular speed of the energetic proton relative to the other
        a = GlowDot(color=WHITE, radius=0.45)
        b = GlowDot(color=YELLOW, radius=0.45)
        a.add_updater(lambda m: m.move_to(c + R * rotate_vector(UP, -TAU * lap.get_value())))
        b.add_updater(lambda m: m.move_to(
            c + dR * DOWN + (R + dR) * rotate_vector(UP, -TAU * lap.get_value() * ratio.get_value())))
        line = Line(c + (R - 0.45) * UP, c + (R + 0.45) * UP).set_stroke(GREEN, 5)
        l_a, l_b = label("ideal energy", 42), label("extra energy", 42, YELLOW)
        VGroup(l_a, l_b).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([4.2, 2.5, 0])
        self.say("t1")
        self.play(ShowCreation(inner), ShowCreation(line), run_time=1)
        self.play(FadeIn(a), FadeIn(b), FadeIn(l_a), FadeIn(l_b), run_time=0.8)
        self.wait(max(self.left(1) - 6.2, 0.1))
        self.play(ShowCreation(outer), run_time=1.4)
        plus = label("faster", 44, GREEN)
        minus = label("longer path", 44, RED)
        VGroup(plus, minus).arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([4.0, 0.6, 0])
        self.play(Write(plus), run_time=0.8)
        self.play(Write(minus), run_time=0.8)
        self.upto(1)

        def run_race(text, color, k, size_plus, size_minus):
            ratio.set_value(k)
            lap.set_value(0)
            word = label(text, 54, color).move_to([4.0, -2.0, 0])
            stop = 1 / max(k, 1)
            T = max((self.left(2) if text.startswith("low") else self.left()) - 1.4, 2.4)
            self.play(FadeIn(word), plus.animate.set_height(size_plus), minus.animate.set_height(size_minus), run_time=0.5)
            self.play(lap.animate.set_value(stop), run_time=T, rate_func=linear)
            self.play(Flash(line.get_center(), color=YELLOW if k > 1 else WHITE), run_time=0.6)
            return word
        w1 = run_race("low energy: home early", YELLOW, 1.13, 0.55, 0.22)
        self.upto(2)
        self.play(FadeOut(w1), run_time=0.2)
        run_race("high energy: home late", ORANGE, 0.88, 0.16, 0.6)
        self.done(0.3)
        self.clear_all()

    def curve(self):
        m, gt = 0.938272, 6.1
        axes = Axes((2, 14, 2), (-1.1, 0.5, 0.5), width=10.5, height=5, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        axes.move_to(0.1 * UP)

        def change(p):  # lap time change for a small energy excess, scaled for display
            g2 = 1 + (p / m)**2
            return (1 / gt**2 - 1 / g2) * 11
        graph = axes.get_graph(change, x_range=(2.75, 14, 0.05)).set_stroke(YELLOW, 5)
        p_t = m * math.sqrt(gt**2 - 1)
        zero = axes.c2p(p_t, 0)
        early = label("extra energy: early", 42, BLUE).move_to(axes.c2p(6.6, -0.65))
        late = label("extra energy: late", 42, ORANGE).move_to(axes.c2p(10.8, 0.42))
        x_lab = label("momentum", 36, P_COLOR).next_to(axes.x_axis.get_right(), DOWN, buff=0.2).shift(0.7 * LEFT)
        y_lab = label("change in lap time", 36).next_to(axes.y_axis, UP, buff=0.12).align_to(axes, LEFT)
        self.say("t1b")
        self.play(ShowCreation(axes), FadeIn(x_lab), FadeIn(y_lab), run_time=0.9)
        dot = GlowDot(color=WHITE, radius=0.4).move_to(graph.get_start())
        a = ValueTracker(0)
        full = graph.copy()
        graph.add_updater(lambda mob: mob.pointwise_become_partial(full, 0, a.get_value()))
        dot.add_updater(lambda mob: mob.move_to(graph.get_end()))
        self.add(graph, dot)
        a_t = (p_t - 2.75) / (14 - 2.75)
        self.play(a.animate.set_value(a_t), FadeIn(early), run_time=2.0, rate_func=linear)
        name = label("transition", 60, GREEN).move_to(zero + 1.15 * UP + 1.2 * LEFT)
        arrow = Arrow(name.get_bottom(), zero, buff=0.15).set_color(GREEN)
        self.play(Write(name), GrowArrow(arrow), run_time=1.0)
        self.upto(1)
        val = Tex(R"\approx 6 \text{ GeV}", font_size=46).set_color(GREEN).next_to(zero, DR, buff=0.25)
        self.play(FadeIn(val), a.animate.set_value(1), FadeIn(late, time_span=(1, 2)), run_time=3, rate_func=linear)
        self.done(0.5)
        self.clear_all()


class L16_AboveTransition(S06_Phase):
    def construct(self):
        self.timing()


class L17_Jump(NarratedScene):
    """The bunch in its bucket on both sides of transition. x is lateness relative to the ideal proton."""
    LOW, HIGH = 30 * DEG, 150 * DEG

    def construct(self):
        W, x_rng = 12.0, (-3.2, 3.2)
        top = Axes((*x_rng, 1), (-1.2, 1.2, 1), width=W, height=1.7,
                   axis_config={"include_ticks": False, "stroke_color": GREY_C, "stroke_width": 2}).to_edge(UP, buff=0.2)
        bot = Axes((*x_rng, 1), (-2.1, 2.1, 1), width=W, height=4.7,
                   axis_config={"include_ticks": False, "stroke_color": GREY_B, "stroke_width": 2})
        bot.next_to(top, DOWN, buff=0.2)
        phi_s = ValueTracker(self.LOW)
        slip = ValueTracker(-1)  # -1 below transition, +1 above
        speed = ValueTracker(0)
        wave = VMobject()
        xs = np.linspace(*x_rng, 160)
        wave.add_updater(lambda m: m.set_points_as_corners(
            np.array([top.c2p(x, math.sin(x + phi_s.get_value())) for x in xs])).set_stroke(E_COLOR, 4))
        ride = GlowDot(color=WHITE, radius=0.35)
        ride.add_updater(lambda m: m.move_to(top.c2p(0, math.sin(phi_s.get_value()))))
        ideal = GlowDot(bot.c2p(0, 0), color=WHITE, radius=0.35)
        labs = VGroup(label("early", 34, GREY_A).move_to(bot.c2p(-2.85, -0.25)), label("late", 34, GREY_A).move_to(bot.c2p(2.9, -0.25)))
        y_lab = label("extra energy", 34, GREY_A).next_to(bot.c2p(0, 2.0), LEFT, buff=0.15)

        def bunch(seed, outsiders=0):
            pts = disc(2600, 0.62, seed) * [1.0, 0.93]
            if outsiders:
                rng = np.random.default_rng(seed)
                pts = np.concatenate([pts, np.stack([rng.uniform(-2.2, 1.9, outsiders), rng.uniform(-1.5, 1.5, outsiders)], 1)])
            return pts
        state = {"p": bunch(1)}
        dots = GlowDots(np.zeros((2600, 3)), radius=0.075)
        base = np.ones((2600, 4))
        lead = state["p"][:, 0] > 0
        base[:, :3] = np.where(lead[:, None], color_to_rgb(YELLOW), color_to_rgb(RED))
        paint = {"rgba": base}
        alpha = ValueTracker(0)

        def step(m, dt):
            h, s0, k = speed.get_value() * dt / 3, phi_s.get_value(), slip.get_value()
            x, d = state["p"].T.copy()
            for _ in range(3 if h > 0 else 0):
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
                x += h * k * d
                d += h / 2 * (np.sin(x + s0) - math.sin(s0))
            state["p"] = np.stack([x, d], 1)
            m.set_points(np.array([bot.c2p(0, 0)]) + np.stack(
                [x * W / (x_rng[1] - x_rng[0]), d * 4.7 / 4.2, 0 * x], 1))
            rgba = paint["rgba"].copy()
            rgba[:, 3] = alpha.get_value() * np.clip((2.1 - abs(d)) / 0.3, 0, 1) * (abs(x) < 3.4)
            m.set_rgba_array(rgba)
        dots.add_updater(step)
        self.top, self.bot = top, bot

        self.say("t5")
        self.play(ShowCreation(bot), FadeIn(labs), run_time=1.0)
        self.play(FadeIn(y_lab), run_time=0.7)
        self.add(dots)
        self.play(alpha.animate.set_value(1), FadeIn(ideal), run_time=0.8)
        self.wait(max(self.left(1) - 4.4, 0.1))
        self.play(ShowCreation(top), run_time=0.7)
        self.add(wave)
        where = label("below transition", 40, BLUE).set_backstroke(BLACK, 8).move_to([-4.9, -3.35, 0])
        self.play(FadeIn(ride), Write(where), run_time=1)
        self.upto(1)
        self.play(speed.animate.set_value(2.0), run_time=1)
        self.done(1.5)

        self.say("t6")
        above = label("above transition", 40, ORANGE).set_backstroke(BLACK, 8).move_to(where)
        self.play(FadeTransform(where, above), slip.animate.set_value(1), run_time=1.0)
        self.upto(1)
        self.done(1.4)

        # Start again, and jump this time
        self.say("t7")
        self.play(alpha.animate.set_value(0), run_time=0.4)
        speed.set_value(0)
        slip.set_value(-1)
        state["p"] = bunch(2)
        lead = state["p"][:, 0] > 0
        paint["rgba"][:, :3] = np.where(lead[:, None], color_to_rgb(YELLOW), color_to_rgb(RED))
        below = label("below transition", 40, BLUE).set_backstroke(BLACK, 8).move_to(where)
        self.play(alpha.animate.set_value(1), FadeTransform(above, below), speed.animate.set_value(2.0), run_time=0.7)
        self.wait(0.7)
        speed.set_value(0)
        above2 = above.copy().move_to(where)
        jump = label("jump!", 54, GREEN).set_backstroke(BLACK, 10).move_to(top.c2p(2.5, -0.1) + 1.5 * DOWN)
        self.play(phi_s.animate.set_value(self.HIGH), FadeTransform(below, above2), FadeIn(jump, scale=1.5), run_time=1.4)
        slip.set_value(1)
        self.play(speed.animate.set_value(2.0), run_time=0.6)
        self.upto(1)
        self.play(FadeOut(jump), run_time=0.5)
        self.done(1.6)

        # Show the bucket, and what happens outside it
        self.say("t8")
        phis, ds = separatrix(self.HIGH)
        edge = polyline(np.concatenate([
            [bot.c2p(a - self.HIGH, b) for a, b in zip(phis, ds)],
            [bot.c2p(a - self.HIGH, -b) for a, b in zip(phis[::-1], ds[::-1])]]), WHITE, 3)
        self.play(ShowCreation(edge), run_time=1.6)
        name = label("bucket", 50).set_backstroke(BLACK, 10).move_to(bot.c2p(1.75, 1.35))
        self.play(Write(name), run_time=0.7)
        rng = np.random.default_rng(3)
        x, d = rng.uniform(-2.6, 2.4, 6000), rng.uniform(-1.8, 1.8, 6000)
        s0 = self.HIGH

        def ham(x, d):
            return 0.5 * d * d + np.cos(x + s0) + x * math.sin(s0)
        edge_h = ham(PI - 2 * s0, 0)
        out = (ham(x, d) > 1.03 * edge_h) | (x < PI - 2 * s0)
        extra = np.stack([x[out], d[out]], 1)[:1100]
        state["p"] = np.concatenate([state["p"], extra])
        rgba = np.ones((len(extra), 4))
        rgba[:, :3] = color_to_rgb(BLUE_D)
        paint["rgba"] = np.concatenate([paint["rgba"], rgba])
        self.done(1.2)
        self.clear_all()


class L18_Split(NarratedScene):
    def construct(self):
        # Above transition: x'' = -(1-s) sin x + s sin 2x, with s raised slowly from 0 to 1
        n = 3000
        state = {"p": disc(n, 0.92, 5), "s": 0.0}
        total = ValueTracker(0)  # simulated time; 70 units take s from 0 to 1
        done_t = [0.0]
        c_top, c_bot, sx = 2.05 * UP, 1.55 * DOWN, 2.1

        def step_to(t):
            dt = 0.05
            x, v = state["p"].T.copy()
            while done_t[0] < t - 1e-9:
                s = clip(done_t[0] / 70, 0, 1)
                v += dt / 2 * (-(1 - s) * np.sin(x) + s * np.sin(2 * x))
                x += dt * v
                v += dt / 2 * (-(1 - s) * np.sin(x) + s * np.sin(2 * x))
                done_t[0] += dt
            state["p"], state["s"] = np.stack([x, v], 1), clip(done_t[0] / 70, 0, 1)

        def pot(x):
            s = state["s"]
            return -(1 - s) * np.cos(x) + 0.5 * s * np.cos(2 * x)
        dots = GlowDots(np.zeros((n, 3)), color=RED, radius=0.075)

        def update(m):
            step_to(total.get_value())
            m.set_points(on_plane(state["p"] * [sx, 1.35], c_bot))
        dots.add_updater(update)
        xs = np.linspace(-PI, PI, 200)
        valley = VMobject()
        valley.add_updater(lambda m: m.set_points_as_corners(
            np.stack([xs * sx, c_top[1] + 1.0 * pot(xs), 0 * xs], 1)).set_stroke(E_COLOR, 4))
        riders = GlowDots(np.zeros((400, 3)), color=RED, radius=0.09)

        def ride(m):
            x, v = state["p"][:400].T
            m.set_points(np.stack([x * sx, c_top[1] + pot(x) + 0.5 * v * v * 0.6 + 0.06, 0 * x], 1))
        riders.add_updater(ride)
        axis = Line(6.6 * LEFT, 6.6 * RIGHT).set_stroke(DIM, 1.5).move_to(c_bot)
        time_lab = label("arrival time", 34, GREY_A).next_to(axis.get_right(), DOWN, buff=0.15).shift(0.8 * LEFT)

        self.say("w1")
        self.play(ShowCreation(axis), FadeIn(time_lab), run_time=0.8)
        self.add(valley, riders, dots)
        self.play(FadeIn(dots), FadeIn(valley), FadeIn(riders), run_time=1)
        need = Tex(R"25 \text{ ns}", font_size=54).set_color(YELLOW).move_to([5.4, 3.3, 0])
        self.upto(0, 3.2)
        self.play(Write(need), run_time=0.8)
        self.upto(1)
        t = self.left(2)
        self.play(FadeOut(need), total.animate.set_value(76), run_time=t - 0.2, rate_func=linear)
        self.upto(2)
        dots.clear_updaters()
        valley.clear_updaters()
        riders.clear_updaters()
        self.play(FadeOut(Group(dots, valley, riders, axis, time_lab)), run_time=0.5)

        rows = VGroup()
        counts = (1, 3, 6, 12)
        W = 10.5
        for k, y in zip(counts, (2.4, 0.9, -0.6, -2.1)):
            row = VGroup()
            for i in range(k):
                x = (i + 0.5) / k * W - W / 2 - 0.8
                e = Ellipse(width=0.72 * W / k, height=0.75).move_to([x, y, 0])
                row.add(e.set_fill(RED, 0.75).set_stroke(WHITE, 1.5))
            rows.add(row)
        nums = VGroup(*(Integer(k, font_size=60).move_to([5.8, r.get_y(), 0]) for k, r in zip(counts, rows)))
        nums[-1].set_color(YELLOW)
        self.play(FadeIn(rows[0]), FadeIn(nums[0]), run_time=0.6)
        T = max(self.left() - 0.3, 3) / 3
        for a, b, na, nb in zip(rows[:-1], rows[1:], nums[:-1], nums[1:]):
            ratio = len(b) // len(a)
            self.play(*(TransformFromCopy(a[i // ratio], b[i]) for i in range(len(b))), TransformFromCopy(na, nb), run_time=0.8)
            self.wait(max(T - 0.8, 0.05))
        self.done(0.8)
        self.clear_all()


class L19_Wakes(JourneyScene):
    def construct(self):
        self.say("y0")
        _, ang = self.map_stop(2, "Super Proton Synchrotron", ("6.9 km around", R"26 GeV $\to$ 450 GeV"), run_time=3.0)
        self.upto(1, -0.8)
        self.remove(ang)
        self.leave_map()
        rng = np.random.default_rng(2)
        pts = np.stack([rng.normal(0, 1.5, 1500), rng.normal(0, 0.5, 1500)], 1)
        cloud = GlowDots(on_plane(pts), color=RED, radius=0.08)
        self.play(FadeIn(cloud), run_time=0.8)
        # Each arrow points from the crowd to one proton
        hub = VGroup(*(CurvedArrow(1.2 * rotate_vector(RIGHT, a) * [1.6, 0.6, 1], 1.2 * rotate_vector(RIGHT, a + 0.8) * [1.6, 0.6, 1],
                                   angle=0.9) for a in np.linspace(0, TAU, 6, endpoint=False))).set_color(YELLOW).scale(1.7)
        self.upto(None, -4.4)
        self.play(LaggedStartMap(ShowCreation, hub, lag_ratio=0.15), run_time=1.6)
        self.done(0.4)
        self.clear_all()
        self.pipe()

    def pipe(self):
        r, xc, w, depth = 1.0, -2.0, 1.7, 1.3
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        smooth_pipe = VGroup(*(Line([-8, s * r, 0], [8, s * r, 0]) for s in (1, -1))).set_stroke(GREY_A, 5)
        stepped = VGroup(*(polyline([[-8, s * r, 0], [xc - w / 2, s * r, 0], [xc - w / 2, s * (r + depth), 0],
                                     [xc + w / 2, s * (r + depth), 0], [xc + w / 2, s * r, 0], [8, s * r, 0]], GREY_A, 5)
                           for s in (1, -1)))
        rng = np.random.default_rng(1)
        blob = np.stack([rng.normal(0, 0.42, 500), rng.normal(0, 0.16, 500)], 1)
        v = 3.6
        state = {"t0": 0.0, "apart": 7.5}

        def head_x(k):
            return -9 + v * (clock.get_value() - state["t0"]) - state["apart"] * min(k, 1) - 5.5 * max(k - 1, 0)
        bunch = GlowDots(np.zeros((1500, 3)), color=RED, radius=0.08)
        wobble = ValueTracker(0)

        def move(m):
            pts = []
            for k in range(3):
                x = head_x(k)
                y = 0.0
                if k > 0 and x > xc:
                    y = wobble.get_value() * 0.3 * math.sin(2.4 * (x - xc)) * min(1, (x - xc) / 1.0)
                pts.append(on_plane(blob, np.array([x, y, 0])))
            m.set_points(np.concatenate(pts))
        bunch.add_updater(move)

        def mirror(side):
            g = GlowDots(np.zeros((750, 3)), color=BLUE, radius=0.09)
            g.add_updater(lambda m: m.set_points(np.concatenate([
                np.stack([blob[:250, 0] * 1.4 + head_x(k), np.full(250, side * (r + 0.09)), np.zeros(250)], 1) for k in range(3)])))
            return g
        images = Group()
        for s in (1, -1):
            images.add(mirror(s))
        self.say("y1")
        self.play(ShowCreation(smooth_pipe, lag_ratio=0), run_time=0.9)
        state["t0"] = clock.get_value()
        self.add(clock, images, bunch)
        lab = label("mirror charge", 40, BLUE).move_to([-3.6, 1.65, 0])
        self.play(FadeIn(lab), run_time=0.8)
        self.upto(1)
        self.play(FadeOut(lab), FadeOut(images), FadeOut(smooth_pipe), FadeIn(stepped), run_time=0.8)
        # The first bunch reaches the cavity soon, the second one on the next beat
        state["t0"] = clock.get_value() - 1.0
        state["apart"] = v * (self.left(2) + 1.2) - (xc + 9 - v)

        # Ringing field in the cavity, restarted by each bunch
        ring = VGroup()

        def field(m):
            f = 0.0
            for k in range(3):
                since = (head_x(k) - xc) / v
                if since > 0:
                    f += math.exp(-0.16 * since) * math.sin(5.2 * since)
            new = []
            for x in np.linspace(xc - 0.6, xc + 0.6, 4):
                L = 1.9 * f
                L = L if abs(L) > 0.05 else 0.05
                new.append(Arrow([x, -L / 2, 0], [x, L / 2, 0], buff=0, thickness=3.5).set_color(E_COLOR).set_opacity(
                    clip(3 * abs(f), 0.02, 0.9)))
            m.set_submobjects(new)
        ring.add_updater(field)
        self.add(ring)
        wake = label("wake", 54, YELLOW).move_to([xc, r + depth + 0.45, 0])
        self.wait(3.4)
        self.play(Write(wake), run_time=0.8)
        wobble.set_value(1)
        self.upto(2)
        self.done(1.4)
        self.remove(clock)
        self.clear_all()


def bunch_train(n, k, damping, total, seed=2, start=0.012, dt=0.01):
    """Bunches coupled through their wakes: each is driven by the one before, the first by the last."""
    rng = np.random.default_rng(seed)
    y, w = rng.normal(0, start, n), np.zeros(n)
    out = np.zeros((int(total / dt), n))
    for i in range(len(out)):
        w += dt * (-y + k * np.roll(y, 1) - damping * w)
        y = y + dt * w
        out[i] = y
    return out


class L20_Instability(NarratedScene):
    def construct(self):
        self.train()
        self.feedback()

    def train(self):
        n, total = 8, 46.0
        data = bunch_train(n, 0.25, 0.0, total)
        wall = 2.3
        scale = 2.25 / np.abs(data[-600:]).max()
        t = ValueTracker(0)
        xs = 5.6 - 1.6 * np.arange(n)
        walls = VGroup(*(Line([-7, s * wall, 0], [7, s * wall, 0]) for s in (1, -1))).set_stroke(GREY_A, 6)
        rng = np.random.default_rng(3)
        blob = np.stack([rng.normal(0, 0.24, 160), rng.normal(0, 0.11, 160)], 1)
        nudge = ValueTracker(0)

        def ys():
            i = min(int(t.get_value() / 0.01), len(data) - 1)
            return data[i] * scale
        dots = GlowDots(np.zeros((n * 160, 3)), color=RED, radius=0.085)
        dots.add_updater(lambda m: m.set_points(np.concatenate(
            [on_plane(blob, np.array([x, y, 0])) for x, y in zip(xs, ys())])))
        wakes = VGroup()

        def draw(m):
            new = []
            for x, y in zip(xs, ys()):
                u = np.linspace(0, 1.45, 40)
                a = (0.10 + 0.32 * min(abs(y), 1.2)) * nudge.get_value()
                new.append(polyline(np.stack([x - 0.25 - u, y * (1 - 0.3 * u) + a * np.sin(9 * u) * (1 - u / 1.8), 0 * u], 1), YELLOW, 2)
                           .set_stroke(opacity=0.6 * nudge.get_value()))
            m.set_submobjects(new)
        wakes.add_updater(draw)
        self.say("y2")
        self.play(ShowCreation(walls, lag_ratio=0), run_time=0.8)
        self.add(wakes, dots)
        self.play(FadeIn(dots), run_time=0.7)
        first = SurroundingRectangle(Dot([xs[0], 0, 0], radius=0.5), buff=0.1).set_stroke(WHITE, 2)
        self.play(ShowCreation(first), run_time=0.6)
        self.play(FadeOut(first), nudge.animate.set_value(1), run_time=0.8)
        self.play(t.animate.set_value(14), run_time=max(self.left(1) - 0.1, 2), rate_func=linear)
        loop = arc_arrow([xs[-1], -2.6, 0], [xs[0], -2.6, 0], 0.35).set_color(BLUE)
        self.play(ShowCreation(loop), t.animate.set_value(17), run_time=1.6, rate_func=linear)
        self.play(t.animate.set_value(total), run_time=max(self.left() - 0.7, 3), rate_func=linear)
        flash = [GlowDot([x, y, 0], color=ORANGE, radius=0.2) for x, y in zip(xs, ys())]
        self.play(*(f.animate.set_radius(1.5).set_opacity(0) for f in flash), FadeOut(dots), FadeOut(wakes), run_time=0.8)
        self.done(0.2)
        self.clear_all()

    def feedback(self):
        self.say("y3")
        name = label("instability", 66, RED).to_edge(UP, buff=0.5)
        self.play(Write(name), run_time=0.9)
        a, b = label("beam moves", 48, RED), label("wake grows", 48, YELLOW)
        a.move_to(3.2 * LEFT + 0.2 * UP)
        b.move_to(3.2 * RIGHT + 0.2 * UP)
        top = CurvedArrow(a.get_top() + 0.15 * UP, b.get_top() + 0.15 * UP, angle=-1.0)
        bot = CurvedArrow(b.get_bottom() + 0.15 * DOWN, a.get_bottom() + 0.15 * DOWN, angle=-1.0)
        self.play(FadeIn(a), FadeIn(b), run_time=0.8)
        self.wait(1.2)
        k = 0
        while self.left(1) > 2.2:
            width = 4 + 2 * k
            self.play(ShowCreation(top.copy().set_stroke(width=width)), run_time=0.8)
            self.play(ShowCreation(bot.copy().set_stroke(width=width)),
                      a.animate.scale(1.08), b.animate.scale(1.08), run_time=0.8)
            k += 1
        self.upto(1, -0.45)
        self.clear_all(0.45)

        axes = VGroup(*(Axes((0, 60, 10), (-1, 1, 1), width=5.8, height=3.8,
                             axis_config={"include_ticks": False, "stroke_color": GREY_B}).move_to(s * 3.4 * RIGHT + 0.3 * DOWN)
                        for s in (-1, 1)))
        heads = VGroup(label("fewer protons", 44, GREEN), label("more protons", 44, RED))
        curves = VGroup()
        for ax, h, k, col in zip(axes, heads, (0.05, 0.24), (GREEN, RED)):
            d = bunch_train(8, k, 0.09, 60, start=0.2, seed=6)[::20, 0]
            d = d / (np.abs(d).max() if k > 0.1 else 1.0) * (0.98 if k > 0.1 else 1.6)
            curves.add(polyline([ax.c2p(i * 0.2, v) for i, v in enumerate(d)], col, 2.5))
            h.next_to(ax, UP, buff=0.3)
        self.play(ShowCreation(axes[0]), ShowCreation(axes[1]), FadeIn(heads[0]), run_time=0.8)
        self.play(ShowCreation(curves[0]), run_time=1.8, rate_func=linear)
        self.play(FadeIn(heads[1]), run_time=0.4)
        self.play(ShowCreation(curves[1]), run_time=max(self.left(), 1.8), rate_func=linear)
        self.done(0.6)
        self.clear_all()


class L21_HeadTail(NarratedScene):
    def construct(self):
        self.head_tail()
        self.chromaticity()

    def head_tail(self):
        rng = np.random.default_rng(4)
        n = 1500
        z, y = rng.normal(0, 1.35, n), rng.normal(0, 0.3, n)
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        amp = ValueTracker(0)
        flip = ValueTracker(0)  # rotation of the bunch in its bucket

        def points():
            a = flip.get_value()
            zz = z * math.cos(a) + rng_v * math.sin(a)
            lag = np.clip((1.2 - zz) / 2.4, 0, 1.6)
            yy = y + amp.get_value() * lag * math.sin(4.2 * clock.get_value()) * 1.1
            return np.stack([zz * 1.5, yy + 0.8, 0 * zz], 1)
        rng_v = rng.normal(0, 1.35, n)
        dots = GlowDots(np.zeros((n, 3)), radius=0.085)
        rgba = np.ones((n, 4))
        rgba[:, :3] = np.where((z > 0)[:, None], color_to_rgb(YELLOW), color_to_rgb(RED))
        dots.set_points(points()).set_rgba_array(rgba)
        dots.add_updater(lambda m: m.set_points(points()))
        head = label("head", 44, YELLOW).move_to([3.4, 2.7, 0])
        tail = label("tail", 44, RED).move_to([-3.4, 2.7, 0])
        go = Arrow(0.8 * LEFT, 0.8 * RIGHT).set_color(GREY_A).move_to([0, 2.7, 0])
        self.say("y4")
        self.add(clock)
        self.play(FadeIn(dots), run_time=0.8)
        self.play(FadeIn(head), FadeIn(tail), FadeIn(go), run_time=0.8)
        self.play(amp.animate.set_value(1), run_time=max(self.left(1) - 0.2, 1.5))
        self.upto(1)
        self.play(amp.animate.set_value(0.35), run_time=0.8)
        arcs = VGroup(arc_arrow([2.6, -1.0, 0], [-2.6, -1.0, 0], -0.6), arc_arrow([-2.6, -1.4, 0], [2.6, -1.4, 0], 0.6))
        arcs.set_color(GREY_A)
        self.play(flip.animate.set_value(PI), ShowCreation(arcs, lag_ratio=0), run_time=2.6)
        self.play(amp.animate.set_value(1.0), run_time=max(self.left(2) - 0.4, 0.8))
        self.upto(2, -0.4)
        self.play(FadeOut(Group(dots, head, tail, go, arcs)), run_time=0.4)

        # Two driven swings: force a quarter period ahead, and a quarter period behind
        T = max(self.left() + 0.3, 6)
        t = ValueTracker(0)
        group = Group()
        for x, sign, text, col in ((-3.5, 1, "push ahead: grows", RED), (3.5, -1, "push behind: dies", GREEN)):
            group.add(self.pushed_swing(np.array([x, 2.4, 0]), sign, col, t), label(text, 44, col).move_to([x, -2.9, 0]))
        self.play(FadeIn(group), run_time=0.6)
        self.play(t.animate.set_value(1), run_time=T - 0.8, rate_func=linear)
        self.done(0.2)
        self.remove(clock)
        self.clear_all()

    def pushed_swing(self, pivot, sign, color, t):
        """A swing pushed along its velocity (sign 1, it grows) or against it (sign -1, it dies)."""
        def seat_at():
            u = t.get_value()
            angle = (0.12 + 0.85 * u if sign > 0 else 0.9 * (1 - u) + 0.05) * math.sin(TAU * 4 * u)
            return pivot + 3.3 * rotate_vector(DOWN, angle)

        def force(m):
            f = sign * math.cos(TAU * 4 * t.get_value()) * 0.9
            f = f if abs(f) > 0.05 else 0.05
            q = seat_at() + 0.55 * DOWN
            m.become(Arrow(q, q + f * RIGHT, buff=0, thickness=5).set_color(YELLOW))
        rope = VMobject()
        rope.add_updater(lambda m: m.set_points_as_corners(np.array([pivot, seat_at()])).set_stroke(GREY_A, 3))
        seat = GlowDot(color=color, radius=0.6)
        seat.add_updater(lambda m: m.move_to(seat_at()))
        push = Arrow(LEFT, RIGHT)
        push.add_updater(force)
        return Group(Line(pivot + LEFT, pivot + RIGHT).set_stroke(GREY_A, 5), rope, seat, push)

    def chromaticity(self):
        x_l = -3.4
        axis = Line(6.8 * LEFT, 6.8 * RIGHT).set_stroke(GREY_C, 1.5)
        lens = get_lens(4.6, True, 0.6).move_to([x_l, 0, 0])
        heights = (1.7, -1.7)

        def rays(focus, color, end=6.6):
            out = VGroup()
            for h in heights:
                slope = -h / (focus - x_l)
                out.add(polyline([[-6.8, h, 0], [x_l, h, 0], [end, h + slope * (end - x_l), 0]], color, 4))
            return out
        blue, red = rays(0.6, BLUE), rays(3.4, RED)
        self.say("y5")
        name = label("chromaticity", 60, YELLOW).to_edge(UP, buff=0.4)
        self.play(ShowCreation(axis), FadeIn(lens), Write(name), run_time=1)
        glass = label("glass: colors", 40).to_corner(DR, buff=0.6)
        self.play(ShowCreation(blue), ShowCreation(red), FadeIn(glass), run_time=1.8, rate_func=linear)
        self.wait(1.4)
        lo = label("low energy", 38, BLUE).move_to([0.6, -2.35, 0])
        hi = label("high energy", 38, RED).move_to([3.4, -2.35, 0])
        drops = VGroup(*(DashedLine([x, 0, 0], [x, -2.1, 0]).set_stroke(GREY_B, 2) for x in (0.6, 3.4)))
        magnet = label("magnet: energies", 40).move_to(glass, RIGHT)
        self.play(FadeTransform(glass, magnet), FadeIn(lo), FadeIn(hi), FadeIn(drops), run_time=1)
        self.play(FlashAround(VGroup(Dot([0.6, 0, 0]), Dot([3.4, 0, 0])), color=WHITE), run_time=1.2)
        self.upto(1)
        want = label("extra focusing for high energy", 42, YELLOW).move_to(name)
        self.play(FadeTransform(name, want), run_time=0.8)
        red2 = rays(0.6, RED)
        self.play(Transform(red, red2), hi.animate.move_to([0.6, -2.9, 0]), FadeOut(drops[1]), run_time=1.6)
        six = pole_magnet(6, 0.75).move_to([-5.6, -2.9, 0])
        self.play(FadeIn(six, scale=0.7), run_time=0.8)
        self.upto(2, -0.4)
        self.play(FadeOut(Group(axis, lens, blue, red, lo, hi, magnet, want, drops[0])), six.animate.move_to([-4.6, 0.2, 0]).scale(2.1), run_time=0.8)

        # Beam sorted by energy, and the local focusing strength that each part sees
        ax = Axes((-1.3, 1.3, 1), (-1.2, 1.2, 1), width=6.6, height=4.4,
                  axis_config={"include_ticks": False, "stroke_color": GREY_A}).move_to(2.6 * RIGHT + 0.3 * UP)
        rng = np.random.default_rng(3)
        u, v = np.clip(rng.normal(0, 0.45, 1500), -1.2, 1.2), rng.normal(0, 0.05, 1500)
        beam = GlowDots(np.array([ax.c2p(a, b) for a, b in zip(u, v)]), radius=0.09)
        rgba = np.ones((1500, 4))
        rgba[:, :3] = color_to_rgb(BLUE) + ((u + 1.2) / 2.4)[:, None] * (color_to_rgb(RED) - color_to_rgb(BLUE))
        beam.set_rgba_array(rgba)
        line = ax.get_graph(lambda x: 0.95 * x, x_range=(-1.2, 1.2)).set_stroke(YELLOW, 5)
        l1 = label("low energy: weaker lens", 34, BLUE).move_to(ax.c2p(-0.95, 0.5))
        l2 = label("high energy: stronger lens", 34, RED).move_to(ax.c2p(0.92, -0.5))
        self.play(FadeIn(beam), ShowCreation(ax), run_time=0.9)
        self.play(ShowCreation(line), FadeIn(l1), FadeIn(l2), run_time=1.2)
        self.upto(None, -5.6)
        two = VGroup(label("feeds a resonance", 42, RED), label("cures an instability", 42, GREEN)).arrange(RIGHT, buff=1.2)
        two.to_edge(DOWN, buff=0.45)
        self.play(Write(two[0]), run_time=1)
        self.wait(0.6)
        self.play(Write(two[1]), run_time=1)
        self.done(0.6)
        self.clear_all()


class L22_Cures(NarratedScene):
    def construct(self):
        self.disagree()
        self.electrons()

    def disagree(self):
        self.say("y6")
        n = 26
        rng = np.random.default_rng(2)
        freq = 5.0 + rng.normal(0, 0.55, n)
        t = ValueTracker(0)
        ax = Axes((0, 10, 1), (-1.2, 1.2, 1), width=12, height=2.4,
                  axis_config={"include_ticks": False, "stroke_color": GREY_B}).move_to(2.1 * DOWN)
        xs = np.linspace(-5.8, 5.8, n)
        dots = GlowDots(np.zeros((n, 3)), color=RED, radius=0.3)
        dots.add_updater(lambda m: m.set_points(np.stack([xs, 1.7 + 1.1 * np.cos(freq * t.get_value()), 0 * xs], 1)))
        ts = np.linspace(0, 10, 500)
        mean = np.cos(np.outer(ts, freq)).mean(1)
        # A finite handful of dots would rephase at random, so average many for the curve
        many = 5.0 + rng.normal(0, 0.55, 4000)
        mean = np.cos(np.outer(ts, many)).mean(1)
        full = polyline([ax.c2p(a, b) for a, b in zip(ts, mean)], YELLOW, 4)
        curve = VMobject()
        curve.add_updater(lambda m: m.set_points_as_corners(
            full.get_anchors()[:max(2, int(len(ts) * min(t.get_value(), 10) / 10))]).set_stroke(YELLOW, 4))
        lab = label("average", 38, YELLOW).next_to(ax, UP, buff=0.05).align_to(ax, LEFT).shift(0.2 * RIGHT)
        self.wait(0.8)
        self.play(FadeIn(dots), ShowCreation(ax), FadeIn(lab), run_time=1)
        self.add(curve)
        self.play(t.animate.set_value(9.9), run_time=max(self.left(1) - 0.5, 3), rate_func=linear)
        self.upto(1, -0.45)
        self.clear_all(0.45)

        c, R = 0.1 * DOWN, 2.6
        ring = Circle(radius=R).move_to(c).set_stroke(GREY_B, 2)
        a_pick, a_kick = PI * 0.8, PI * 0.2
        p_pick, p_kick = c + R * rotate_vector(RIGHT, a_pick), c + R * rotate_vector(RIGHT, a_kick)
        pick = Square(0.55).move_to(p_pick).set_fill(BLUE_E, 0.8).set_stroke(BLUE, 2)
        kick = Square(0.55).move_to(p_kick).set_fill(YELLOW_E, 0.8).set_stroke(YELLOW, 2)
        l_p = label("measure", 42, BLUE).next_to(pick, LEFT, buff=0.3)
        l_k = label("kick", 42, YELLOW).next_to(kick, RIGHT, buff=0.3)
        wire = Arrow(p_pick, p_kick, buff=0.35).set_color(GREEN)
        lap = ValueTracker(0)

        def pos(u):
            amp = 0.5 * 0.62**math.floor(u + 1e-6)
            th = a_pick + 0.25 - TAU * u
            return c + (R + amp * math.cos(TAU * 7.23 * u)) * rotate_vector(RIGHT, th)
        proton = get_proton(0.12)
        proton.add_updater(lambda m: m.move_to(pos(lap.get_value())))
        tail = VMobject()
        tail.add_updater(lambda m: m.set_points_as_corners(np.array(
            [pos(v) for v in np.linspace(max(0, lap.get_value() - 0.8), max(lap.get_value(), 1e-3), 160)])).set_stroke(RED, 3))
        self.play(ShowCreation(ring), FadeIn(proton), run_time=0.8)
        self.add(tail)
        self.play(FadeIn(pick), Write(l_p), run_time=0.7)
        self.play(GrowArrow(wire), FadeIn(kick), Write(l_k), run_time=0.9)
        self.play(lap.animate.set_value(6), run_time=max(self.left() + 0.6, 4), rate_func=linear)
        self.done(0.7)
        self.clear_all()

    def electrons(self):
        self.say("y7")
        R = 2.7
        c = 2.4 * LEFT
        pipe = Circle(radius=R).move_to(c).set_stroke(GREY_A, 8)
        rng = np.random.default_rng(11)
        cap = 1500
        pos, vel, alive = np.zeros((cap, 2)), np.zeros((cap, 2)), np.zeros(cap, bool)
        pos[0], alive[0] = [-1.9, -1.2], True
        state = {"yield": 2, "next": 1e9, "gap": 1.05, "clean": 0.0}
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        flash = GlowDot(c, color=RED, radius=0.01)
        cloud = GlowDots(np.zeros((cap, 3)), color=BLUE, radius=0.1)
        since = {"t": 9.0}
        counter = Integer(1, font_size=66).set_color(BLUE)
        word = label("electrons", 44).move_to([4.7, 0.2, 0])

        def step(m, dt):
            t = clock.get_value()
            if t >= state["next"]:
                state["next"] = t + state["gap"]
                since["t"] = 0.0
                # The positive bunch yanks every electron through the centre
                d = np.linalg.norm(pos[alive], axis=1, keepdims=True)
                vel[alive] = -pos[alive] / np.maximum(d, 0.3) * rng.uniform(7, 10, (alive.sum(), 1)) + rng.normal(0, 1.0, (alive.sum(), 2))
            since["t"] += dt
            pos[alive] += vel[alive] * dt
            hit = alive & (np.linalg.norm(pos, axis=1) > R - 0.1)
            for i in np.flatnonzero(hit):
                n_hat = pos[i] / np.linalg.norm(pos[i])
                fast = np.linalg.norm(vel[i]) > 3
                pos[i] = n_hat * (R - 0.14)
                if fast and state["yield"] == 0:
                    alive[i] = False
                    continue
                vel[i] = -n_hat * rng.uniform(0.2, 0.9) + rng.normal(0, 0.35, 2)
                if fast:
                    free = np.flatnonzero(~alive)[:state["yield"] - 1]
                    for j in free:
                        alive[j] = True
                        pos[j] = pos[i]
                        vel[j] = -n_hat * rng.uniform(0.2, 0.9) + rng.normal(0, 0.45, 2)
            pts = on_plane(pos, c)
            pts[~alive] = 50
            m.set_points(pts)
        cloud.add_updater(step)
        flash.add_updater(lambda m: m.set_radius(max(0.01, 1.3 * math.exp(-7 * since["t"]))))

        def tally(m):
            m.set_value(int(alive.sum())).next_to(word, UP, buff=0.25)
        counter.add_updater(tally)
        self.play(ShowCreation(pipe), run_time=0.8)
        self.add(clock, cloud, flash)
        self.play(FadeIn(word), FadeIn(counter), run_time=0.5)
        self.wait(0.4)
        state["next"] = clock.get_value()
        self.upto(1)
        state["gap"] = 0.85
        self.play(pipe.animate.set_stroke(RED, 10), run_time=max(self.left(2) - 0.2, 1))
        self.upto(2)
        state["yield"] = 1
        scrub = label("scrubbing", 54, GREEN).move_to([4.7, -1.4, 0])
        self.play(Write(scrub), pipe.animate.set_stroke(YELLOW, 10), run_time=1.2)
        self.wait(max(self.left() - 3.4, 0.5))
        state["yield"] = 0
        self.play(pipe.animate.set_stroke(WHITE, 8), run_time=2.2)
        self.done(1.0)
        self.remove(clock)
        self.clear_all()
