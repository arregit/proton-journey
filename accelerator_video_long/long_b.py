"""Part 2: the Booster. Bending, filling, focusing, tune, emittance and resonances."""
from kit import *
from scenes_b import S05_Bend, S07_Focus


class L06_Bend(S05_Bend, JourneyScene):
    def construct(self):
        self.say("b0")
        self.wait(0.3)
        long_line = Line(5.5 * LEFT, 6.5 * RIGHT).set_stroke(YELLOW, 5)
        dot = GlowDot(long_line.get_start(), color=WHITE, radius=0.4)
        half = Tex(R"v \approx 0.52\,c", font_size=60, t2c={"v": V_COLOR}).shift(1.2 * UP)
        self.play(ShowCreation(long_line), FadeIn(dot), Write(half), run_time=1.2)
        self.play(dot.animate.move_to(8 * RIGHT), run_time=max(self.left(1) - 0.8, 1), rate_func=linear)
        self.play(FadeOut(Group(long_line, half, dot)), run_time=0.5)
        self.map_stop(0, "Booster", ("157 m around", R"160 MeV $\to$ 2 GeV"), run_time=1.6)
        self.done(1.2)
        self.leave_map()
        self.perpendicular()
        self.cyclotron()
        self.synchrotron()
        self.remove(self.ang)
        self.clear_all()
        self.ranges()

    def ranges(self):
        """Momentum range of every machine on a log scale."""
        x0, x1 = -5.4, 6.0

        def x_of(p):
            return interpolate(x0, x1, (math.log10(p) + 0.6) / 4.6)
        axis = Line([x0 - 0.3, -2.4, 0], [x1 + 0.3, -2.4, 0]).set_stroke(GREY_A, 2)
        ticks = VGroup()
        for e in range(5):
            x = x_of(10**e)
            t = Line([x, -2.5, 0], [x, -2.3, 0]).set_stroke(GREY_A, 2)
            ticks.add(VGroup(t, Tex(f"10^{{{e}}}", font_size=34).next_to(t, DOWN, buff=0.15)))
        ax_lab = label("momentum (GeV/c)", 34, GREY_A).next_to(axis, DOWN, buff=0.65)
        rows = (("Booster", 0.57, 2.8), ("PS", 2.8, 26), ("SPS", 26, 450), ("LHC", 450, 6800))
        bars, names = VGroup(), VGroup()
        for (name, a, b), col, y in zip(rows, RING_COLORS, (-1.5, -0.4, 0.7, 1.8)):
            bar = Rectangle(x_of(b) - x_of(a), 0.55).move_to([(x_of(a) + x_of(b)) / 2, y, 0])
            bars.add(bar.set_fill(col, 0.75).set_stroke(WHITE, 1))
            names.add(label(name, 40, col).next_to(bar, UP, buff=0.12))
        self.say("g1")
        self.play(ShowCreation(axis), FadeIn(ticks), FadeIn(ax_lab), run_time=1)
        self.play(FadeIn(bars[3]), FadeIn(names[3]), run_time=0.8)
        entry = DashedLine([x_of(0.57), -2.4, 0], [x_of(0.57), 1.8, 0]).set_stroke(YELLOW, 2)
        lin = label("from the linac", 34, YELLOW).next_to(entry, UP, buff=0.12).shift(0.5 * RIGHT)
        self.play(ShowCreation(entry), Write(lin), run_time=1)
        gap = Line([x_of(0.57), 1.8, 0], [x_of(450), 1.8, 0]).set_stroke(RED, 4)
        less = Tex(R"< \tfrac{1}{10{,}000} \text{ of full field}", font_size=44).set_color(RED)
        less.next_to(gap, DOWN, buff=0.2)
        self.play(ShowCreation(gap), Write(less), run_time=1.4)
        self.upto(1)
        self.play(FadeOut(VGroup(gap, less)), run_time=0.5)
        t = max(self.left() - 1.2, 2)
        self.play(LaggedStart(*(AnimationGroup(GrowFromEdge(bars[k], LEFT), FadeIn(names[k])) for k in range(3)),
                              lag_ratio=0.7), run_time=t)
        self.done(0.5)
        self.clear_all()


def bent_path(angle_in, angle_out, length_in=6.0, length_out=7.0, half=0.9):
    """Straight, then curved inside the magnet at the origin, then straight."""
    d_in, d_out = rotate_vector(RIGHT, angle_in), rotate_vector(RIGHT, angle_out)
    path = VMobject().start_new_path(-length_in * d_in)
    path.add_line_to(-half * d_in)
    path.add_quadratic_bezier_curve_to(ORIGIN, half * d_out)
    path.add_line_to(length_out * d_out)
    return path


class L07_Foil(NarratedScene):
    def construct(self):
        shift = 1.6 * LEFT
        a = 22 * DEG
        box = Rectangle(1.8, 3.0).set_fill(BLUE_E, 0.35).set_stroke(BLUE, 2).move_to(shift)
        b_lab = Tex(R"\vec{B}", font_size=48).set_color(B_COLOR).next_to(box, UP, buff=0.15)
        old = bent_path(a, 0).shift(shift).set_stroke(RED, 2, 0.5)
        new_bad = bent_path(-a, -2 * a).shift(shift).set_stroke(ORANGE, 2, 0.5)
        new_good = bent_path(-a, 0).shift(shift).set_stroke(BLUE, 2, 0.5)
        clock = ValueTracker(0)
        clock.add_updater(lambda m, dt: m.increment_value(dt))

        def stream(path, color, n=9, speed=0.22, start=0.0, end=1.0):
            """Dots running along a path, visible only between two proportions of it."""
            glow, core = GlowDots(np.zeros((n, 3)), color=color, radius=0.3), GlowDots(np.zeros((n, 3)), color=WHITE, radius=0.1)

            def update(m):
                u = (clock.get_value() * speed + np.arange(n) / n) % 1
                m.set_points(np.array([path.quick_point_from_proportion(v) if start <= v <= end else 50 * UP for v in u]))
            for m in (glow, core):
                m.add_updater(update)
            return Group(glow, core)
        self.say("j1")
        self.add(clock)
        self.play(FadeIn(box), Write(b_lab), ShowCreation(old), run_time=1)
        s_old = stream(old, RED)
        self.play(FadeIn(s_old), run_time=0.6)
        l_old = label("already there", 36, RED).move_to(5.0 * LEFT + 2.2 * DOWN)
        l_new = label("new", 36, ORANGE).move_to(5.4 * LEFT + 2.25 * UP)
        self.play(Write(l_old), run_time=0.7)
        self.upto(1)
        self.play(ShowCreation(new_bad), Write(l_new), run_time=1)
        s_new = stream(new_bad, ORANGE)
        self.play(FadeIn(s_new), run_time=0.5)
        miss = label("same charge, same turn", 40).move_to(3.6 * RIGHT + 1.4 * UP)
        self.play(Write(miss), run_time=1)
        self.upto(2)
        blobs = VGroup(Circle(radius=0.62).set_fill(RED, 0.7).set_stroke(WHITE, 1),
                       Circle(radius=0.62).set_fill(ORANGE, 0.7).set_stroke(WHITE, 1)).arrange(RIGHT, buff=1.6)
        blobs.move_to(3.7 * RIGHT + 1.9 * DOWN)
        law = label("Liouville: beams can't be stacked", 38, YELLOW).move_to(3.4 * RIGHT + 2.4 * UP)
        self.play(FadeOut(miss), Write(law), FadeIn(blobs), run_time=1.2)
        self.play(blobs[0].animate.shift(0.75 * RIGHT), blobs[1].animate.shift(0.8 * LEFT), run_time=1.0)
        self.play(blobs[0].animate.stretch(0.8, 0), blobs[1].animate.stretch(0.8, 0), run_time=0.5,
                  rate_func=there_and_back)
        self.done(0.3)

        self.say("j2")
        self.play(FadeOut(Group(s_new, new_bad, l_new, law, blobs)), run_time=0.6)
        hm = Tex(R"\text{H}^{-}", font_size=54).set_color(BLUE).move_to(l_new)
        self.play(ShowCreation(new_good), Write(hm), run_time=1)
        s_h = stream(new_good, BLUE, end=0.74)
        self.play(FadeIn(s_h), run_time=0.5)
        self.upto(1)
        fx = new_good.pfp(0.74)[0]
        foil = Rectangle(0.07, 1.6).set_fill(GREY_A, 1).set_stroke(WHITE, 1).move_to([fx, 0, 0])
        f_lab = Tex(R"\text{carbon foil}, \; 1\,\mu\text{m}", font_size=42).move_to([fx, 2.4, 0])
        self.play(GrowFromCenter(foil), Write(f_lab), run_time=1.2)
        self.upto(2)
        # Electrons peel off where the ions meet the foil
        el = Group(*(get_proton(0.05, BLUE_B) for _ in range(18)))

        def fly(m):
            for i, e in enumerate(m):
                u = (clock.get_value() * 0.9 + i / len(m)) % 1
                s = 1 if i % 2 else -1
                e.move_to([fx + 1.6 * u, s * (0.1 + 1.7 * u**1.5), 0])
                e.set_opacity(1 - u)
        el.add_updater(fly)
        p_lab = Tex(R"p^{+}", font_size=54).set_color(RED).move_to([6.0, 0.55, 0])
        s_p = stream(new_good, RED, start=0.74)
        self.play(FadeIn(el), FadeIn(s_p), Write(p_lab), run_time=0.8)
        count = Integer(1, font_size=60).set_color(YELLOW)
        word = label("laps stacked", 42).move_to([4.2, -2.2, 0])
        laps = ValueTracker(1)

        def place(m):
            m.set_value(int(laps.get_value())).next_to(word, LEFT, buff=0.25)
            on_baseline((word, 0), (m, 0))
        count.add_updater(place)
        self.wait(max(self.left() - 4.0, 0.1))
        self.play(FadeIn(word), FadeIn(count), run_time=0.5)
        self.play(laps.animate.set_value(60), old.animate.set_stroke(width=16, opacity=0.8),
                  run_time=max(self.left(), 2))
        self.done(0.6)
        self.remove(clock)
        self.clear_all()


class L08_Focus(S07_Focus):
    pass


class L09_PhaseSpace(NarratedScene):
    Q = 6.22

    def construct(self):
        self.wiggle()
        self.cloud()
        self.damping()
        self.wire()

    def wiggle(self):
        c, R, amp, Q = 3.4 * LEFT, 2.35, 0.42, self.Q
        ring = DashedVMobject(Circle(radius=R), num_dashes=70).move_to(c).set_stroke(GREY_B, 1.5)
        s = ValueTracker(0)  # laps

        def pos(u):
            r = R + amp * math.cos(TAU * Q * u)
            return c + r * rotate_vector(UP, -TAU * u)
        proton = get_proton(0.11)
        proton.add_updater(lambda m: m.move_to(pos(s.get_value())))
        tail = VMobject()

        def draw(m):
            u = s.get_value()
            us = np.linspace(max(0, u - 1), max(u, 1e-3), 260)
            m.set_points_as_corners(np.array([pos(v) for v in us])).set_stroke(RED, 3)
        tail.add_updater(draw)
        self.say("q1")
        self.play(ShowCreation(ring), run_time=1)
        self.add(tail)
        self.play(FadeIn(proton), run_time=0.4)
        self.play(s.animate.set_value(1), run_time=max(self.left(1) - 0.2, 2), rate_func=linear)
        tune = Tex(R"Q = 6.22", font_size=84, t2c={"Q": YELLOW}).move_to(3.4 * RIGHT + 0.8 * UP)
        t_lab = label("wiggles per lap: the tune", 44).next_to(tune, DOWN, buff=0.4)
        self.play(Write(tune), Write(t_lab), run_time=1.4)
        s.set_value(0)
        self.play(s.animate.set_value(1), run_time=max(self.left() - 0.3, 1.5), rate_func=linear)
        self.done()

        self.say("q2")
        pc, scale = 3.5 * RIGHT + 0.2 * DOWN, 1.9
        gate = Line(c + (R - 0.75) * UP, c + (R + 0.75) * UP).set_stroke(YELLOW, 4)
        plane = phase_axes(pc)
        s.set_value(0)
        self.play(FadeOut(VGroup(tune, t_lab)), ShowCreation(gate), run_time=0.8)
        self.play(ShowCreation(plane[0]), run_time=0.8)
        self.upto(0, 5.8)
        self.play(FadeIn(plane[1][0]), run_time=0.7)
        self.play(FadeIn(plane[1][1]), run_time=0.7)
        self.upto(1, -0.2)

        def spot(k):
            ph = TAU * Q * k
            return pc + scale * np.array([math.cos(ph), -math.sin(ph), 0])
        dots = Group()
        T = max(self.left() - 1.6, 5)
        n = 9
        for k in range(n):
            d = GlowDot(spot(k), color=RED, radius=0.3)
            anims = [FadeIn(d, scale=2)]
            if k == 3:
                anims.append(ShowCreation(Circle(radius=scale).move_to(pc).set_stroke(WHITE, 1.5, 0.6), run_time=T / n))
            if k:
                anims.append(ShowCreation(ArcBetweenPoints(spot(k - 1), spot(k), angle=-TAU * (Q % 1)).set_stroke(YELLOW, 3)))
            if k < n - 1:
                anims.append(s.animate.set_value(k + 1))
            self.play(*anims, run_time=T / n, rate_func=linear)
            dots.add(d)
        jump = Tex(R"2\pi Q", font_size=50, t2c={"Q": YELLOW}).move_to(spot(0.5 * (Q % 1) / Q) * 1)
        jump.move_to(pc + 1.05 * rotate_vector(RIGHT, -PI * (Q % 1)))
        self.play(Write(jump), run_time=0.7)
        self.done(0.5)
        self.clear_all()

    def cloud(self):
        self.say("q3")
        c = 1.2 * LEFT
        plane = phase_axes(c, 3.0)
        pts = disc(1500, 1.35, 4)
        t, k, grow = ValueTracker(0), ValueTracker(0), ValueTracker(1)
        t.add_updater(lambda m, dt: m.increment_value(1.1 * dt))
        shape = VMobject()
        ring = np.array([[math.cos(a), math.sin(a)] for a in np.linspace(0, TAU, 80)]) * 1.38

        def lens(p):
            e = math.exp(k.get_value())
            return grow.get_value() * rot(rot(p, t.get_value()) * [e, 1 / e], 0.5 * k.get_value())
        dots = GlowDots(on_plane(pts, c), color=RED, radius=0.08)
        dots.add_updater(lambda m: m.set_points(on_plane(lens(pts), c)))
        shape.add_updater(lambda m: m.set_points_as_corners(on_plane(lens(ring), c)).set_stroke(YELLOW, 3))
        self.add(t)
        self.play(ShowCreation(plane[0]), FadeIn(plane[1]), FadeIn(dots), run_time=1)
        self.play(k.animate.set_value(0.6), run_time=1.4)
        self.play(k.animate.set_value(-0.6), run_time=1.6)
        self.upto(1)
        area = label("same area, always", 42).move_to(4.4 * RIGHT + 1.4 * UP)
        self.play(FadeIn(shape), Write(area), k.animate.set_value(0.5), run_time=1.2)
        emit = label("emittance", 60, YELLOW).next_to(area, DOWN, buff=0.4)
        self.play(Write(emit), k.animate.set_value(0), run_time=1.2)
        self.play(k.animate.set_value(-0.6), run_time=1.3)
        self.play(k.animate.set_value(0.0), run_time=max(self.left(2) - 0.1, 0.6))
        undo = label("can't be undone", 42, RED).move_to(area)
        self.play(grow.animate.set_value(1.6), emit.animate.set_color(RED), FadeTransform(area, undo), run_time=1.6)
        self.done(0.4)
        self.clear_all()
        self.remove(t)

    def damping(self):
        self.say("q4")
        o = 5.6 * LEFT + 1.9 * UP
        p = ValueTracker(1.6)
        fwd, side, tot = Arrow(LEFT, RIGHT), Arrow(LEFT, RIGHT), Arrow(LEFT, RIGHT)
        fwd.add_updater(lambda m: m.become(Arrow(o, o + p.get_value() * RIGHT, buff=0, thickness=4).set_color(P_COLOR)))
        side.add_updater(lambda m: m.become(Arrow(o + p.get_value() * RIGHT, o + p.get_value() * RIGHT + 0.85 * UP,
                                                  buff=0, thickness=4).set_color(ORANGE)))
        tot.add_updater(lambda m: m.become(Arrow(o, o + p.get_value() * RIGHT + 0.85 * UP, buff=0, thickness=4)))
        l1 = label("forward momentum grows", 38, P_COLOR).move_to([-2.9, 1.45, 0])
        l2 = label("sideways momentum doesn't", 38, ORANGE).next_to(l1, DOWN, buff=0.15, aligned_edge=LEFT)
        rng = np.random.default_rng(1)
        n = 2600
        xs, ys = rng.uniform(-6.8, 6.8, n), rng.normal(0, 1, n)
        grow = ValueTracker(0)

        def width(x):
            f = (x + 6.8) / 13.6
            return 0.72 / np.sqrt(1 + 7 * f * grow.get_value())
        beam = GlowDots(np.zeros((n, 3)), color=RED, radius=0.07)
        beam.add_updater(lambda m, dt: (
            xs.__iadd__(3 * dt), xs.__setitem__(xs > 6.8, xs[xs > 6.8] - 13.6),
            m.set_points(np.stack([xs, -1.6 + ys * width(xs), 0 * xs], 1))))
        self.play(FadeIn(fwd), FadeIn(side), FadeIn(tot), FadeIn(beam), run_time=1)
        self.wait(1.2)
        self.play(p.animate.set_value(9.5), grow.animate.set_value(1), FadeIn(l1, time_span=(0, 1)),
                  FadeIn(l2, time_span=(1.6, 2.6)), run_time=max(self.left() - 1.0, 3))
        self.done(0.4)
        self.clear_all()

    def wire(self):
        self.say("q5")
        c = 3.6 * LEFT
        pts = disc(2600, 0.72, 9, gaussian=True)
        beam = GlowDots(on_plane(pts, c), color=RED, radius=0.075)
        x = ValueTracker(-2.7)
        wire = Line(3 * DOWN, 3 * UP).set_stroke(GREY_A, 3)
        wire.add_updater(lambda m: m.move_to(c + x.get_value() * RIGHT))
        axes = Axes((-2.7, 2.7, 1), (0, 1.15, 1), width=5.4, height=3.6,
                    axis_config={"include_ticks": False, "stroke_color": GREY_A}).move_to(3.5 * RIGHT)
        xl = label("wire position", 34).next_to(axes.x_axis, DOWN, buff=0.2)
        yl = label("particles scattered", 34, YELLOW).next_to(axes.y_axis, UP, buff=0.15)
        # Count the actual dots of the cloud in a narrow strip around the wire
        grid = np.linspace(-2.7, 2.7, 60)
        counts = np.array([np.exp(-0.5 * ((pts[:, 0] - g) / 0.14)**2).sum() for g in grid])
        curve = np.array([axes.c2p(g, v / counts.max()) for g, v in zip(grid, counts)])
        trace = VMobject()

        def draw(m):
            k = max(int(np.searchsorted(grid, x.get_value())), 2)
            m.set_points_as_corners(curve[:k]).set_stroke(YELLOW, 4)
        trace.add_updater(draw)
        rng = np.random.default_rng(0)
        sparks = GlowDots(np.zeros((70, 3)), color=ORANGE, radius=0.12)
        dirs, age = rng.normal(0, 1, (70, 2)), rng.uniform(0, 1, 70)
        born = np.tile(c, (70, 1)).astype(float)

        def fly(m, dt):
            age[:] += 1.8 * dt
            dead = age > 1
            rate = np.interp(x.get_value(), grid, counts / counts.max())
            if dead.any():
                age[dead] = rng.uniform(0, 0.3, dead.sum())
                live = rng.uniform(size=dead.sum()) < rate
                born[dead] = np.where(live[:, None], c + np.stack(
                    [np.full(dead.sum(), x.get_value()), rng.normal(0, 0.6, dead.sum()), np.zeros(dead.sum())], 1), 50.0)
            m.set_points(born + on_plane(dirs * 1.6 * age[:, None]))
        sparks.add_updater(fly)
        self.play(FadeIn(beam), run_time=1)
        self.wait(1.4)
        self.play(FadeIn(wire), run_time=0.6)
        self.upto(1, -0.4)
        self.play(ShowCreation(axes), FadeIn(xl), FadeIn(yl), run_time=0.9)
        self.add(trace, sparks)
        self.play(x.animate.set_value(2.7), run_time=max(self.left() - 1.0, 3), rate_func=linear)
        self.remove(sparks)
        self.done(0.6)
        self.clear_all()


class L10_Resonance(NarratedScene):
    def construct(self):
        self.setup_view()
        self.integer()
        self.half()
        self.table()

    def setup_view(self):
        self.x0, self.x1, self.wall = -6.4, 1.2, 2.3
        self.axis = Line([self.x0, 0, 0], [self.x1, 0, 0]).set_stroke(GREY_C, 1.5)
        self.walls = VGroup(*(Line([self.x0, s * self.wall, 0], [self.x1, s * self.wall, 0]) for s in (1, -1)))
        self.walls.set_stroke(GREY_A, 6)
        self.kick = Arrow([self.x0, -0.95, 0], [self.x0, -0.1, 0], buff=0, thickness=5).set_color(YELLOW)
        self.k_lab = label("small kick", 36, YELLOW).next_to(self.kick, DOWN, buff=0.25).align_to(self.kick, LEFT)
        self.k_lab.shift(0.2 * LEFT).set_backstroke(BLACK, 8)

    def lap(self, Q, x, p, color, clip_wall=False):
        """One lap unrolled from left to right, starting with offset x and slope p."""
        s = np.linspace(0, 1, 240)
        y = x * np.cos(TAU * Q * s) + p * np.sin(TAU * Q * s)
        pts = np.stack([interpolate(self.x0, self.x1, s), y, 0 * s], 1)
        if clip_wall and (abs(y) > self.wall).any():
            pts = pts[:np.argmax(abs(y) > self.wall)]
        return polyline(pts, color, 3)

    def swing(self, pivot):
        ang, amp = ValueTracker(0), ValueTracker(0.12)
        ang.add_updater(lambda m, dt: m.increment_value(3.2 * dt))
        self.add(ang)

        def seat_at():
            return pivot + 2.6 * rotate_vector(DOWN, amp.get_value() * math.sin(ang.get_value()))
        rope = VMobject()
        rope.add_updater(lambda m: m.set_points_as_corners(np.array([pivot, seat_at()])).set_stroke(GREY_A, 3))
        seat = GlowDot(color=YELLOW, radius=0.55)
        seat.add_updater(lambda m: m.move_to(seat_at()))
        return Group(Line(pivot + LEFT, pivot + RIGHT).set_stroke(GREY_A, 5), rope, seat), amp, ang

    def integer(self):
        self.say("r1")
        self.play(ShowCreation(self.walls, lag_ratio=0), ShowCreation(self.axis), run_time=1)
        calm = self.lap(3.0, 0.5, 0, RED)
        one = label("one lap", 36, GREY_A)
        brace = Brace(self.axis, DOWN).shift((self.wall + 0.15) * DOWN)
        one.next_to(brace, DOWN, buff=0.1)
        self.play(ShowCreation(calm), GrowFromCenter(brace), FadeIn(one), run_time=1.6, rate_func=linear)
        self.upto(1, 1.6)
        self.play(FadeOut(calm), GrowArrow(self.kick), Write(self.k_lab), run_time=1.2)
        q = Tex(R"Q = \;?", font_size=80, t2c={"Q": YELLOW}).move_to([4.3, 2.0, 0])
        for Q in (3.17, 3.17):
            path = self.lap(Q, 0, 0.36, RED)
            self.play(ShowCreation(path, rate_func=linear), Indicate(self.kick, scale_factor=1.25, color=YELLOW), run_time=2.2)
            self.play(FadeOut(path), run_time=0.4)
        self.upto(None, -1.6)
        self.play(Write(q), run_time=0.9)
        self.done()

        self.say("r2")
        q1 = Tex(R"Q = 3.00", font_size=80, t2c={"Q": YELLOW}).move_to(q)
        self.play(FadeTransform(q, q1), run_time=0.7)
        k = 0.36
        n = 7
        T = (self.left(1) - 0.3) / 4
        laps = VGroup()
        for i in range(1, n):
            if i == 5:
                # Swing alongside the last laps
                self.upto(1)
                swing, amp, ang = self.swing(np.array([4.3, 1.1, 0]))
                self.play(FadeIn(swing), run_time=0.6)
                self.play(amp.animate.set_value(1.0), run_time=max(self.left() - 5.4, 2), rate_func=linear)
                word = label("resonance", 60, RED).move_to([4.3, -2.9, 0])
                self.play(Write(word), run_time=0.8)
            path = self.lap(3.0, 0, i * k, interpolate_color(YELLOW, RED, i / n), clip_wall=True)
            self.play(ShowCreation(path, rate_func=linear), Indicate(self.kick, scale_factor=1.25, color=YELLOW),
                      *([laps.animate.set_stroke(opacity=0.35)] if len(laps) else []),
                      run_time=T if i < 5 else 1.0)
            laps.add(path)
        last = self.lap(3.0, 0, n * k, RED, clip_wall=True)
        self.play(ShowCreation(last), run_time=0.7, rate_func=linear)
        boom = GlowDot(last.get_end(), color=ORANGE, radius=0.3)
        self.play(boom.animate.set_radius(1.6).set_opacity(0), Flash(last.get_end(), color=ORANGE), run_time=0.7)
        self.done(0.3)
        ang.clear_updaters()
        self.remove(ang)
        self.play(FadeOut(Group(laps, last, swing, word)), run_time=0.5)
        self.q_tex = q1

    def half(self):
        self.say("r3")
        q2 = Tex(R"Q = 3.50", font_size=80, t2c={"Q": YELLOW}).move_to(self.q_tex)
        self.play(FadeTransform(self.q_tex, q2), run_time=0.7)
        k = 1.0
        up = self.lap(3.5, 0, k, YELLOW)
        note = VGroup(label("lap 1: kicked", 44, YELLOW), label("lap 2: kicked back", 44, GREEN))
        note.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to([4.3, 0.2, 0])
        self.play(ShowCreation(up), Write(note[0]), run_time=2.4, rate_func=linear)
        self.wait(max(self.left(1) - 2.4, 0.1))
        flat = self.lap(3.5, 0, 0.001, GREEN)
        self.play(ShowCreation(flat), Write(note[1]), run_time=2.0, rate_func=linear)
        self.upto(1, 0.2)
        for _ in range(1):
            up2, flat2 = up.copy().set_stroke(YELLOW, 5), flat.copy().set_stroke(GREEN, 5)
            self.play(ShowCreation(up2), run_time=1.2, rate_func=linear)
            self.play(ShowCreation(flat2), run_time=1.2, rate_func=linear)
        self.upto(None, -2.0)
        frac = q2[".50"][0] if len(q2[".50"]) else q2[-3:]
        self.play(FlashAround(frac, color=RED), frac.animate.set_color(RED), run_time=1.4)
        self.done()
        self.clear_all()

    def table(self):
        self.say("r4")
        rows = Group()
        data = ((2, lambda x: 0.45, "whole numbers", R"Q = n"), (4, lambda x: 0.6 * x, "halves", R"Q = n + \tfrac{1}{2}"),
                (6, lambda x: 0.7 * x * x, "thirds", R"Q = n \pm \tfrac{1}{3}"))
        for (poles, f, name, tex), y in zip(data, (2.4, 0.0, -2.4)):
            icon = pole_magnet(poles, 0.95).move_to([-5.6, y, 0])
            ax = VGroup(Line([-1.1, 0, 0], [1.1, 0, 0]), Line([0, -0.8, 0], [0, 0.8, 0])).set_stroke(GREY_B, 2)
            xs = np.linspace(-1, 1, 40)
            graph = polyline([[x, f(x), 0] for x in xs], YELLOW, 5)
            plot = VGroup(ax, graph).move_to([-2.4, y, 0], aligned_edge=ORIGIN)
            graph.shift((ax[1].get_center() - plot.get_center()) * 0)
            text = VGroup(Tex(tex, font_size=60, t2c={"Q": YELLOW}), label(name, 38, GREY_A)).arrange(DOWN, buff=0.2)
            rows.add(Group(icon, plot, text.move_to([4.5, y, 0])))
        heads = label("kick against distance", 32, GREY_A).move_to([-2.4, 3.65, 0])
        self.play(FadeIn(rows[0]), FadeIn(heads), run_time=1)
        self.wait(1.0)
        self.play(FadeIn(rows[1][0]), ShowCreation(rows[1][1]), run_time=1.2)
        # A half-integer lap map with a focusing error, small panel
        c, w = np.array([1.2, 0.0, 0]), 1.3
        amp = 0.16
        growth = VGroup()
        for i in range(6):
            s = np.linspace(0, 1, 90)
            y = amp * (-1)**i * np.cos(TAU * 1.5 * s)
            growth.add(polyline(np.stack([c[0] - w + 2 * w * s, y, 0 * s], 1), interpolate_color(YELLOW, RED, i / 5), 2.5))
            amp *= 1.42
        self.play(LaggedStartMap(ShowCreation, growth, lag_ratio=0.8), run_time=max(self.left(1) - 1.6, 2))
        self.play(FadeIn(rows[1][2]), run_time=0.7)
        self.upto(1)
        self.play(FadeIn(rows[2][0]), ShowCreation(rows[2][1]), run_time=1)
        self.play(FadeIn(rows[2][2]), run_time=0.7)
        self.done(0.9)
        self.clear_all()


def sextupole_turns(x, p, q, turns):
    """Iterate the one-turn map: a rotation by the tune, after a six-pole kick."""
    c, s = math.cos(TAU * q), math.sin(TAU * q)
    for _ in range(turns):
        p = p + x * x
        x, p = c * x + s * p, -s * x + c * p
        far = x * x + p * p > 9
        if far.any():
            x, p = np.where(far, 50.0, x), np.where(far, 50.0, p)
    return x, p


class L11_Triangle(NarratedScene):
    def construct(self):
        c, scale = 2.2 * LEFT, 4.6
        plane = phase_axes(c, 3.4)
        q = ValueTracker(0.27)
        turns = 330
        n = 26
        start = np.linspace(0.02, 0.5, n)
        dots = GlowDots(np.zeros((n * turns, 3)), radius=0.045)
        shade = np.repeat(np.array([interpolate(color_to_rgb(YELLOW), color_to_rgb(RED), i / n) for i in range(n)])[None],
                          turns, 0).reshape(-1, 3)
        rgba = np.ones((n * turns, 4))
        rgba[:, :3] = shade
        fade = ValueTracker(0)
        shown = ValueTracker(1)
        turn_of = np.repeat(np.arange(turns), n)
        memo = {}

        def portrait(m):
            key = round(q.get_value(), 5)
            if memo.get("q") != key:
                # Start along the direction of one corner, so the triangle is filled evenly
                x, p = start * math.cos(0.9), start * math.sin(0.9)
                pts = np.zeros((turns, n, 2))
                for i in range(turns):
                    x, p = sextupole_turns(x, p, key, 1)
                    pts[i] = np.stack([x, p], 1)
                memo["q"], memo["pts"] = key, pts.reshape(-1, 2)
            pts = memo["pts"]
            m.set_points(on_plane(np.clip(pts, -20, 20), c, scale))
            # Leave out the orbits that escape: they would only scatter points around
            stays = np.tile(np.abs(pts).max(1).reshape(turns, n).max(0) < 0.72, turns)
            rgba[:, 3] = 0.8 * fade.get_value() * stays * (turn_of < shown.get_value())
            m.set_rgba_array(rgba)
        dots.add_updater(portrait)
        q_lab = Tex("Q = 6.270", font_size=72, t2c={"Q": YELLOW}).move_to(4.6 * RIGHT + 1.9 * UP)
        number = DecimalNumber(6.27, num_decimal_places=3, font_size=72)
        head = Tex("Q =", font_size=72, t2c={"Q": YELLOW}).move_to(q_lab, LEFT)

        def show(m):
            m.set_value(6 + q.get_value()).next_to(head, RIGHT, buff=0.25)
        number.add_updater(show)
        six = pole_magnet(6, 0.8).move_to(4.6 * RIGHT + 0.1 * UP)

        self.say("r5")
        self.play(ShowCreation(plane[0]), FadeIn(plane[1]), run_time=1)
        self.add(dots)
        self.play(fade.animate.set_value(1), FadeIn(head), FadeIn(number), FadeIn(six), run_time=1.0)
        self.play(shown.animate.set_value(turns), rate_func=lambda t: t**3, run_time=max(self.left(1) - 0.1, 2))
        self.upto(1)
        self.play(q.animate.set_value(0.3225), run_time=max(self.left(2) - 0.1, 3))
        safe = label("inside: safe", 42, YELLOW).move_to(4.6 * RIGHT + 1.5 * DOWN)
        self.play(FadeIn(safe), run_time=0.6)

        # Protons just outside, seen every third turn and joined up so that the flow looks smooth
        rng = np.random.default_rng(5)
        m = 420
        a, r = rng.uniform(0, TAU, m), rng.uniform(0.27, 0.34, m)
        first = np.stack([r * np.cos(a), r * np.sin(a)], 1)
        for k in range(12):  # spread them out along the way
            late = np.arange(m) % 12 > k
            moved = np.stack(sextupole_turns(*first.T, q.get_value(), 3), 1)
            first[late & (np.abs(moved).max(1) < 0.7)] = moved[late & (np.abs(moved).max(1) < 0.7)]
        state = {"now": first.copy(), "next": first.copy(), "u": 1.0}
        flow = GlowDots(np.zeros((m, 3)), color=BLUE, radius=0.09)

        def stream(mob, dt):
            state["u"] += 9 * dt
            if state["u"] >= 1:
                state["u"] %= 1
                now = state["next"]
                lost = np.abs(now).max(1) > 0.75
                now[lost] = first[lost]
                state["now"] = now
                state["next"] = np.stack(sextupole_turns(*now.T, q.get_value(), 3), 1)
            pts = interpolate(state["now"], state["next"], state["u"])
            mob.set_points(on_plane(np.where(np.abs(pts).max(1)[:, None] < 0.74, pts, 20), c, scale))
        flow.add_updater(stream)
        self.add(flow)
        lost = label("outside: no way back", 42, BLUE).move_to(4.6 * RIGHT + 2.2 * DOWN)
        self.play(FadeIn(flow), Write(lost), run_time=0.8)
        self.done(0.8)

        self.say("r6")
        flow.clear_updaters()
        self.play(FadeOut(Group(flow, safe, lost, six)), fade.animate.set_value(0), run_time=0.7)
        dots.clear_updaters()
        self.remove(dots)
        q.set_value(0.3175)
        m = 3000
        # Fill the triangle with a real beam: keep only what survives many turns
        pts = disc(9000, 0.36, 8)
        x, p = sextupole_turns(pts[:, 0], pts[:, 1], q.get_value() + 0.0008, 3000)
        ok = np.ones(len(x), bool)
        for _ in range(200):
            x, p = sextupole_turns(x, p, q.get_value() + 0.0008, 1)
            ok &= np.hypot(x, p) < 0.42
        beam = [x[ok][:m], p[ok][:m]]
        total = len(beam[0])
        cloud = GlowDots(np.zeros((total, 3)), color=RED, radius=0.06)
        gone = np.zeros(total, bool)
        history = [(0.0, 0.0)]
        clock = ValueTracker(0)

        due = [0.0]

        def leak(mob, dt):
            due[0] += 24 * dt if clock.get_value() > 0 else 0
            while due[0] >= 1:
                due[0] -= 1
                beam[:] = sextupole_turns(*beam, q.get_value(), 3)
            pts = np.stack(beam, 1)
            gone[:] |= np.abs(pts).max(1) > 0.72
            mob.set_points(on_plane(np.where(gone[:, None], 20, pts), c, scale))
        cloud.add_updater(leak)
        axes = Axes((0, 1, 1), (0, 1, 1), width=3.6, height=2.0,
                    axis_config={"include_ticks": False, "stroke_color": GREY_A}).move_to(4.7 * RIGHT + 1.4 * DOWN)
        a_lab = label("beam delivered", 34, GREEN).next_to(axes.y_axis, UP, buff=0.15).align_to(axes, LEFT)
        t_lab = label("time", 32).next_to(axes.x_axis, DOWN, buff=0.15)
        curve = VMobject().set_stroke(GREEN, 4)

        def record(mob):
            t = clock.get_value()
            if t > history[-1][0]:
                history.append((t, gone.mean()))
            pts = [axes.c2p(a, b) for a, b in history]
            mob.set_points_as_corners(pts if len(pts) > 1 else pts * 2)
        curve.add_updater(record)
        self.add(cloud)
        self.play(FadeIn(cloud), FadeIn(axes), FadeIn(a_lab), FadeIn(t_lab), run_time=0.9)
        self.add(curve)
        # The triangle's area falls with the square of the distance to a third, so approach as a square root
        third = 1 / 3
        d0 = third - q.get_value()
        self.play(
            UpdateFromAlphaFunc(q, lambda m, a: m.set_value(third - d0 * math.sqrt(max(1 - 0.985 * a, 0)))),
            clock.animate.set_value(1), run_time=max(self.left() + 0.4, 5), rate_func=linear)
        self.done(0.6)
        self.clear_all()


class L12_TuneMap(NarratedScene):
    def construct(self):
        self.web()
        self.smear()
        self.fade_with_energy()

    def web(self):
        tm = TuneMap(2.6 * LEFT, 6.4)
        qx, qy = tm.quiet_spot()
        xl = label("horizontal tune", 36).next_to(tm.box, DOWN, buff=0.15)
        yl = label("vertical tune", 36).rotate(PI / 2).next_to(tm.box, LEFT, buff=0.15)
        self.say("r7")
        self.play(ShowCreation(tm.box), FadeIn(xl), FadeIn(yl), run_time=1.2)
        self.wait(1.4)
        self.play(ShowCreation(tm.lines, lag_ratio=0.15), run_time=max(self.left(1) + 0.3, 2))
        key = VGroup(*(label(t, 38, c) for t, c in (
            ("whole numbers", RED), ("halves", ORANGE), ("thirds", YELLOW), ("quarters", GREY_B))))
        key.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to(4.2 * RIGHT + 1.6 * UP)
        self.play(LaggedStartMap(FadeIn, key, lag_ratio=0.3), run_time=1.2)
        dot = GlowDot(tm.to_point(qx, qy), color=GREEN, radius=0.45)
        core = Dot(tm.to_point(qx, qy), radius=0.07).set_fill(WHITE, 1)
        here = label("run here", 40, GREEN).next_to(key, DOWN, buff=0.7, aligned_edge=LEFT)
        self.play(FadeIn(dot, scale=3), FadeIn(core), Write(here), run_time=1)
        self.done(0.4)
        self.tm, self.dot, self.key, self.here, self.q0 = tm, Group(dot, core), key, here, (qx, qy)

    def smear(self):
        self.say("u1")
        c = 4.3 * RIGHT + 0.3 * DOWN
        pts = disc(1100, 0.62, 3, gaussian=True)
        pts = pts[np.hypot(*pts.T) < 1.6]
        bunch = GlowDots(on_plane(pts, c), color=RED, radius=0.08)
        arrows = VGroup(*(Arrow(c + 0.75 * d, c + 1.75 * d, buff=0, thickness=4).set_color(YELLOW)
                          for d in (rotate_vector(RIGHT, k * PI / 4) for k in range(8))))
        self.play(FadeOut(VGroup(self.key, self.here)), FadeIn(bunch), run_time=1)
        self.wait(0.8)
        self.play(LaggedStartMap(GrowArrow, arrows, lag_ratio=0.1), run_time=1.2)
        self.upto(1)
        push = label("repulsion fights the lenses", 38, YELLOW).next_to(c + 2.1 * DOWN, DOWN, buff=0.1)
        self.play(Write(push), run_time=1)
        self.upto(2, -0.2)
        # Tune shift falls with a proton's oscillation amplitude, so the centre moves the most
        rng = np.random.default_rng(4)
        n = 2200
        ax, ay = rng.rayleigh(1, n), rng.rayleigh(1, n)
        dx = -1 / (1 + 0.28 * ax**2 + 0.14 * ay**2)
        dy = -1 / (1 + 0.14 * ax**2 + 0.28 * ay**2)
        strength = ValueTracker(0)
        tm, (qx, qy) = self.tm, self.q0
        smear = GlowDots(np.zeros((n, 3)), color=GREEN, radius=0.07)

        def update(m):
            k = strength.get_value()
            s = tm.size / (tm.hi - tm.lo)
            m.set_points(on_plane(np.stack([dx, dy], 1) * k * s, tm.to_point(qx, qy)))
        smear.add_updater(update)
        self.add(smear)
        self.play(strength.animate.set_value(0.06), run_time=1.6)
        self.play(strength.animate.set_value(0.24), smear.animate.set_color(RED), run_time=max(self.left() - 0.3, 1.5))
        self.done(0.5)
        self.clear_all()

    def fade_with_energy(self):
        self.say("u2")
        b = ValueTracker(0.05)
        y = 1.25
        ps = Group(get_proton(0.28).move_to([-2.6, y, 0]), get_proton(0.28).move_to([-2.6, -y, 0]))

        def pair(sign, size, color, dx):
            g = VGroup(Arrow(LEFT, RIGHT), Arrow(LEFT, RIGHT))

            def upd(m):
                L = max(size(), 0.03)
                for a, s in zip(m, (1, -1)):
                    p = np.array([-2.6 + dx, s * y, 0])
                    a.become(Arrow(p, p + s * sign * L * UP, buff=0, thickness=5).set_color(color))
            g.add_updater(upd)
            return g
        rep = pair(1, lambda: 1.25, YELLOW, -0.45)
        att = pair(-1, lambda: 1.25 * b.get_value()**2, BLUE, 0.45)
        l_rep = label("electric: repel", 38, YELLOW).move_to([-5.2, 2.3, 0])
        l_att = label("magnetic: attract", 38, BLUE).move_to([0.4, 0.55, 0])
        ax = Axes((0, 1, 1), (0, 1.1, 1), width=4.4, height=3.4, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        ax.move_to(4.4 * RIGHT)
        full = ax.get_graph(lambda v: 1 - v * v, x_range=(0, 1, 0.02)).set_stroke(RED, 4)
        dot = GlowDot(color=WHITE, radius=0.35)
        dot.add_updater(lambda m: m.move_to(ax.c2p(b.get_value(), 1 - b.get_value()**2)))
        gl = VGroup(label("net push", 36, RED).next_to(ax.y_axis, UP, buff=0.12),
                    label("speed", 36, V_COLOR).next_to(ax.x_axis, DOWN, buff=0.15),
                    Tex("c", font_size=44).set_color(YELLOW).next_to(ax.c2p(1, 0), DOWN, buff=0.15))
        self.play(FadeIn(ps), FadeIn(rep), Write(l_rep), run_time=1.2)
        self.upto(0, 2.6)
        self.play(FadeIn(att), Write(l_att), ShowCreation(ax), FadeIn(gl), run_time=1.2)
        self.play(ShowCreation(full), FadeIn(dot), run_time=0.9)
        self.play(b.animate.set_value(0.985), run_time=max(self.left(1) - 0.7, 2))
        self.upto(1, -0.55)
        self.clear_all(0.5)

        frame = self.frame
        frame.reorient(-15, 72, 0, 0.9 * OUT, 7.2)
        rings = Group()
        ang = ValueTracker(0)
        ang.add_updater(lambda m, dt: m.increment_value(2.4 * dt))

        def running(k, z):
            return lambda m: m.move_to(z + 3 * rotate_vector(RIGHT, ang.get_value() + k * PI / 2))
        for k in range(4):
            z = 0.6 * k * OUT
            ring = Circle(radius=3).shift(z).set_stroke(TEAL, 6)
            halo = Circle(radius=3).shift(z).set_stroke(ORANGE, 20, 0.2)
            d = GlowDot(color=YELLOW, radius=0.5)
            d.add_updater(running(k, z))
            rings.add(Group(halo, ring, d))
        self.add(ang)
        self.play(FadeIn(rings[0]), run_time=0.7)
        frame.add_ambient_rotation(5 * DEG)
        self.upto(None, -5.2)
        self.play(LaggedStart(*(FadeIn(r, shift=0.4 * OUT) for r in rings[1:]), lag_ratio=0.5), run_time=1.6)
        four = label(R"4 rings, $\tfrac{1}{4}$ of the beam each", 48).fix_in_frame().to_edge(UP, buff=0.5)
        self.play(Write(four), run_time=1)
        self.done(0.8)
        frame.clear_updaters()
        self.remove(ang)
        self.clear_all()
        frame.to_default_state()
