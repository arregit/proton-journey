"""Part 1: the question, electric pushes, the linac, and the speed limit."""
import itertools

from common import *


class S01_Hook(NarratedScene):
    lead_in = 1.0

    def construct(self):
        self.ring_intro()
        self.race()
        self.question()
        self.lorentz()

    def ring_intro(self):
        frame = self.frame
        frame.reorient(-25, 68, 0, ORIGIN, 9)
        plane = NumberPlane((-16, 16), (-16, 16))
        plane.set_stroke(GREEN_E, 1, 0.35)
        ring = Circle(radius=3.4).set_stroke(BLUE, 5)
        halo = Circle(radius=3.4).set_stroke(BLUE, 22, 0.15)
        angle = ValueTracker(0)
        angle.add_updater(lambda m, dt: m.increment_value(4.0 * dt))
        dot = GlowDot(color=YELLOW, radius=0.45)
        dot.add_updater(lambda m: m.move_to(ring.pfp((angle.get_value() / TAU) % 1)))
        tail = TracingTail(dot, time_traced=0.7, stroke_color=YELLOW, stroke_width=(0, 7))

        size = label("27 km around", 48).move_to(0.9 * UP).fix_in_frame()
        rate = Tex(R"11{,}245 \text{ laps per second}", font_size=48, t2c={"11{,}245": YELLOW})
        rate.fix_in_frame().to_edge(DOWN, buff=0.6)
        size.to_edge(UP, buff=0.7)

        self.say("h1")
        self.play(
            FadeIn(plane), ShowCreation(ring), FadeIn(halo, time_span=(1, 2)),
            frame.animate.reorient(0, 62, 0, ORIGIN, 8.5), run_time=2.5,
        )
        frame.add_ambient_rotation(3 * DEG)
        self.play(Write(size))
        self.upto(1)
        self.add(angle, tail, dot)
        self.play(FadeIn(dot), run_time=0.5)
        self.play(Write(rate), run_time=1.5)
        self.done(0.3)
        frame.clear_updaters()
        dot.clear_updaters()
        tail.clear_updaters()
        self.play(
            *(FadeOut(m) for m in (plane, ring, halo, dot, tail, size, rate)),
            frame.animate.to_default_state(), run_time=0.9,
        )
        self.remove(angle)

    def race(self):
        x0, x1 = -5.0, 5.8
        tracks = VGroup(Line(x0 * RIGHT, x1 * RIGHT), Line(x0 * RIGHT, x1 * RIGHT))
        tracks.arrange(DOWN, buff=1.6).set_stroke(GREY_C, 2)
        tracks.set_x((x0 + x1) / 2)
        light = GlowDot(tracks[0].get_start(), color=YELLOW, radius=0.6)
        proton = get_proton().move_to(tracks[1].get_start())
        names = VGroup(label("light", 42, YELLOW), label("proton", 42, RED))
        for n, tr in zip(names, tracks):
            n.next_to(tr, LEFT, buff=0.35)
        dist = Integer(0, font_size=60)
        unit = label("meters", 48)
        counter = VGroup(dist, unit).arrange(RIGHT, buff=0.25, aligned_edge=DOWN).to_edge(UP, buff=0.9)

        def count(m):
            m.set_value(int(299_792_458 * (light.get_x() - x0) / (x1 - x0)))
            m.next_to(unit, LEFT, buff=0.25)
            on_baseline((unit, 0), (m, 0))
        dist.add_updater(count)
        counter.shift(1.6 * RIGHT)

        self.say("h2")
        self.play(ShowCreation(tracks, lag_ratio=0), Write(names), FadeIn(light), FadeIn(proton), run_time=1.5)
        self.upto(1)
        self.play(FadeIn(counter), run_time=0.4)
        tails = [TracingTail(m, time_traced=0.6, stroke_color=c, stroke_width=(0, 6))
                 for m, c in ((light, YELLOW), (proton, RED))]
        self.add(*tails)
        self.play(
            light.animate.set_x(x1), proton.animate.set_x(x1),
            run_time=max(self.left(2) - 0.2, 1), rate_func=linear,
        )
        self.upto(2)
        dist.clear_updaters()
        dist.set_value(299_792_458)  # positions are float32, so land on the exact value
        dist.next_to(unit, LEFT, buff=0.25)
        on_baseline((unit, 0), (dist, 0))

        # Zoom into the finish
        lens = Circle(radius=2.6).set_stroke(WHITE, 3).set_fill(BLACK, 1).move_to(0.6 * DOWN)
        seed = Circle(radius=0.12).set_stroke(WHITE, 2).move_to(VGroup(*[t.copy() for t in tracks]).get_right())
        big_light = GlowDot(lens.get_center() + 1.6 * RIGHT + 0.5 * UP, color=YELLOW, radius=1.0)
        big_proton = get_proton(0.24).move_to(lens.get_center() + 1.6 * LEFT + 0.5 * UP)
        gap = Line(big_proton.get_center(), big_light.get_center())
        brace = Brace(gap, DOWN, buff=0.45)
        lag = Tex(R"2.85 \text{ m}", font_size=60).next_to(brace, DOWN)
        for tail in tails:
            tail.clear_updaters()
        self.play(
            FadeOut(Group(tracks, names, light, proton, *tails)),
            ReplacementTransform(seed, lens), run_time=0.9,
        )
        self.play(FadeIn(big_light), FadeIn(big_proton), GrowFromCenter(brace), Write(lag), run_time=1)
        self.done(0.5)
        self.play(FadeOut(Group(lens, big_light, brace, lag, counter)),
                  big_proton.animate.move_to(ORIGIN), run_time=0.8)
        self.proton = big_proton

    def question(self):
        proton = self.proton
        start = Tex("v = 0", font_size=60, t2c={"v": V_COLOR}).next_to(proton, DOWN, buff=0.8)
        end = Tex(R"v = 0.99999999\,c", font_size=60, t2c={"v": V_COLOR}).move_to(start)
        q = label("How?", 72, YELLOW).next_to(proton, UP, buff=0.9)
        self.say("h3")
        self.play(FadeIn(start, 0.3 * UP))
        self.wait(max(self.left() - 3.2, 0.1))
        self.play(TransformMatchingTex(start, end), run_time=1.2)
        self.play(Write(q))
        self.done()
        self.play(FadeOut(Group(proton, end, q)), run_time=0.6)

    def lorentz(self):
        eq = Tex(
            R"\vec{F} = q\vec{E} + q\,\vec{v} \times \vec{B}", font_size=84,
            t2c={R"\vec{E}": E_COLOR, R"\vec{B}": B_COLOR, R"\vec{v}": V_COLOR},
        )
        name = label("Lorentz force", 40, GREY_A)
        self.say("h4")
        self.wait(1.2)
        self.play(Write(eq), run_time=2)
        name.next_to(eq, UP, buff=0.7)
        self.play(FadeIn(name, 0.2 * UP))
        self.upto(1, -0.6)
        self.play(FadeOut(name), eq.animate.to_edge(UP, buff=0.7), run_time=0.6)

        e_part = eq[R"q\vec{E}"][0]
        b_part = eq[R"q\,\vec{v} \times \vec{B}"][0]
        divider = Line(1.5 * UP, 3.4 * DOWN).set_stroke(GREY_C, 1)

        # Push
        left = 3.6 * LEFT + 1 * DOWN
        arrows = VGroup(*(
            Arrow(2.3 * LEFT, 2.3 * RIGHT, buff=0, thickness=2.5).shift(left + y * UP)
            for y in np.linspace(-1.5, 1.5, 5)
        )).set_color(E_COLOR).set_opacity(0.45)
        p1 = get_proton().move_to(left + 2.2 * LEFT)
        rect = SurroundingRectangle(e_part, buff=0.15).set_stroke(E_COLOR, 3)
        push = label("push", 44, E_COLOR).next_to(arrows, DOWN, buff=0.25)
        self.play(ShowCreation(rect), LaggedStartMap(GrowArrow, arrows, lag_ratio=0.1),
                  FadeIn(p1), Write(push), run_time=1.0)
        self.play(p1.animate.shift(4.4 * RIGHT), rate_func=lambda t: t**2, run_time=1.8)
        self.upto(2, -0.2)

        # Turn
        right = 3.6 * RIGHT + 1 * DOWN
        crosses = get_crosses(5, 3.6, 0.6, opacity=0.6).move_to(right)
        p2 = get_proton()
        ang = ValueTracker(-PI / 2)
        ang.add_updater(lambda m, dt: m.increment_value(2.2 * dt))
        p2.add_updater(lambda m: m.move_to(right + 1.2 * rotate_vector(RIGHT, ang.get_value())))
        p2.update()
        tail = TracingTail(p2, time_traced=2.2, stroke_color=RED, stroke_width=(0, 5))
        turn = label("turn", 44, B_COLOR).next_to(crosses, DOWN, buff=0.25)
        turn.match_y(push)
        rect2 = SurroundingRectangle(b_part, buff=0.15).set_stroke(B_COLOR, 3)
        self.play(ReplacementTransform(rect, rect2), ShowCreation(divider),
                  FadeIn(crosses, lag_ratio=0.01), Write(turn), run_time=1.0)
        self.add(ang, tail)
        self.play(FadeIn(p2), run_time=0.4)
        self.upto(3)
        self.play(FadeOut(rect2), run_time=0.5)
        self.play(FlashAround(eq, color=WHITE, time_width=1.2), run_time=2)
        self.done()
        self.remove(ang)
        self.clear_all()


def plate(sign, x, gap=0.55, height=3.2):
    """Metal plate with a hole for the beam; sign is +1, -1."""
    color = RED if sign > 0 else BLUE
    h = (height - gap) / 2
    parts = VGroup(*(
        Rectangle(0.16, h).move_to([x, s * (gap / 2 + h / 2), 0]) for s in (1, -1)
    ))
    return parts.set_fill(color, 0.8).set_stroke(WHITE, 1)


def lightning(start, end, n=14, jitter=0.35, seed=0):
    rng = np.random.default_rng(seed)
    ts = np.linspace(0, 1, n)
    pts = np.array([interpolate(start, end, t) for t in ts])
    pts[1:-1, 1] += rng.normal(0, jitter, n - 2)
    pts[1:-1, 0] += rng.normal(0, 0.08, n - 2)
    bolt = VMobject().set_points_as_corners(pts)
    glow = bolt.copy().set_stroke(BLUE_A, 16, 0.25)
    return VGroup(glow, bolt.set_stroke(WHITE, 4))


class S02_Push(NarratedScene):
    def construct(self):
        self.gap_scene()
        self.loop_scene()

    def gap_scene(self):
        left, right = plate(1, -2), plate(-1, 2)
        signs = VGroup(Tex("+", font_size=72).set_color(RED), Tex("-", font_size=72).set_color(BLUE))
        signs[0].next_to(left, UP)
        signs[1].next_to(right, UP).match_y(signs[0])
        arrows = VGroup(*(
            Arrow(1.8 * LEFT, 1.8 * RIGHT, buff=0, thickness=3).shift(y * UP)
            for y in (-1.3, -0.8, 0.8, 1.3)
        )).set_color(E_COLOR).set_opacity(0.7)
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

        # Energy = qV
        eq = Tex(R"\Delta \text{Energy} = q V", font_size=66, t2c={"V": E_COLOR, "q": RED}).to_edge(DOWN, buff=0.8)
        volt = Tex(R"1 \text{ volt}", font_size=48).set_color(E_COLOR)
        brace = Brace(Line(2 * LEFT, 2 * RIGHT), UP).shift(2.2 * UP)
        volt.next_to(brace, UP, buff=0.15)
        ev = Tex(R"+1 \text{ eV}", font_size=60).set_color(P_COLOR)
        self.say("p2")
        proton.move_to(1.75 * LEFT)
        self.play(Write(eq), FadeIn(proton))
        self.upto(1)
        self.play(FadeOut(signs), GrowFromCenter(brace), Write(volt), e_lab.animate.shift(0.25 * DOWN).set_opacity(0), run_time=0.8)
        self.play(proton.animate.move_to(2 * RIGHT), rate_func=lambda t: t**2, run_time=1.0)
        ev.next_to(proton, RIGHT, buff=0.4).shift(0.7 * UP)
        self.play(proton.animate.move_to(4.4 * RIGHT), FadeIn(ev, 0.4 * UP), rate_func=linear, run_time=0.7)
        self.done()

        # The naive battery
        self.say("p3")
        volts = Integer(1, font_size=66).set_color(E_COLOR)
        unit = label("volts", 54, E_COLOR)
        group = VGroup(volts, unit)
        target = VGroup(
            label("LHC proton:", 48),
            Tex(R"6{,}800{,}000{,}000{,}000 \text{ eV}", font_size=48).set_color(P_COLOR),
        ).arrange(RIGHT, buff=0.3).to_edge(UP, buff=0.35)
        self.play(
            FadeOut(Group(eq, ev, proton, volt)),
            Group(left, right, arrows, path, brace).animate.shift(0.5 * DOWN), run_time=0.6,
        )
        self.play(Write(target), run_time=1.5)
        exp = ValueTracker(0)
        unit.next_to(brace, UP, buff=0.2)
        volts.add_updater(lambda m: m.set_value(int(6.8 * 10**exp.get_value())))

        def place(m):
            m.arrange(RIGHT, buff=0.25)
            on_baseline((volts, 0), (unit, 1))
            m.next_to(brace, UP, buff=0.2)
        group.add_updater(place)
        self.upto(1)
        self.play(FadeIn(group), run_time=0.4)
        self.play(exp.animate.set_value(6), run_time=max(self.left(), 1), rate_func=linear)

        self.say("p4")
        self.play(exp.animate.set_value(7.2), arrows.animate.set_stroke(width=6).set_opacity(1),
                  run_time=self.left(1) - 0.1, rate_func=linear)
        volts.clear_updaters()
        group.clear_updaters()
        flash = FullScreenRectangle().set_fill(WHITE, 0.6).set_stroke(width=0)
        for i in range(5):
            bolt = lightning(left.get_right() * RIGHT + (0.9 - 0.45 * i) * UP,
                             right.get_left() * RIGHT + (0.6 - 0.4 * i) * UP, seed=i)
            self.add(bolt)
            if i % 3 == 0:
                self.add(flash)
            self.wait(0.07)
            self.remove(flash)
            self.wait(0.1)
            self.remove(bolt)
        self.play(group.animate.set_color(GREY_C), arrows.animate.set_opacity(0.1),
                  Group(left, right).animate.set_color(GREY_D), run_time=0.4)
        self.done()
        self.clear_all()

    def loop_scene(self):
        R = 2.3
        center = 2.6 * LEFT + 0.2 * DOWN
        ring = Circle(radius=R).move_to(center).set_stroke(GREY_B, 2)
        hw = 0.32
        lp = plate(1, 0, 0.4, 1.3).rotate(0).move_to(center + R * UP + hw * RIGHT)
        rp = plate(-1, 0, 0.4, 1.3).move_to(center + R * UP + hw * LEFT)

        phase = ValueTracker(-0.0)  # laps completed, measured from the gap

        def pos(laps):
            return center + R * rotate_vector(UP, TAU * laps)

        proton = get_proton(0.14)
        proton.add_updater(lambda m: m.move_to(pos(phase.get_value())))

        # Energy readout, as a bar
        base = np.array([3.2, -2.7, 0])
        bar = Rectangle(1.0, 1).set_fill(P_COLOR, 0.8).set_stroke(WHITE, 1)
        frame_line = Line(base + 1.1 * LEFT, base + 1.1 * RIGHT).set_stroke(WHITE, 2)
        bar_label = label("energy", 42, P_COLOR).next_to(frame_line, DOWN, buff=0.2)
        energy = {"f": lambda laps: 0.6 + 0.7 * np.floor(laps + 1)}
        unit = 0.75

        def update_bar(m):
            m.set_height(max(energy["f"](phase.get_value()) * unit, 0.02), stretch=True)
            m.move_to(base, DOWN)
        bar.add_updater(update_bar)

        self.say("p5")
        self.play(ShowCreation(ring), FadeIn(lp), FadeIn(rp), run_time=1.5)
        phase.set_value(-0.35)
        energy["f"] = lambda laps: 0.5 + 0.8 * sum(
            smooth(clip((laps - n) / 0.05 + 0.5, 0, 1)) for n in range(6))
        self.play(FadeIn(proton), FadeIn(bar), ShowCreation(frame_line), Write(bar_label))
        t = max(self.left() + 0.2, 2)
        self.play(phase.animate.set_value(4.4), run_time=t, rate_func=lambda s: s**1.3)
        self.done(0.3)

        # Constant field: what the gap gives, the return path takes back
        self.say("p6")
        phase.set_value(-0.5)
        energy["f"] = lambda laps: 1.0 + 1.6 * (
            clip((((laps + 0.5) % 1) - 0.5) / 0.05 + 0.5, 0, 1) - ((laps + 0.5) % 1))
        back = VGroup()
        for a in np.linspace(0.12, 0.88, 12):
            p = pos(a)
            tangent = rotate_vector(LEFT, TAU * a)
            back.add(Arrow(p + 0.28 * tangent, p - 0.28 * tangent, buff=0, thickness=2.5))
        back.set_color(E_COLOR)
        fwd = Arrow(center + R * UP + 0.25 * RIGHT, center + R * UP + 0.25 * LEFT, buff=0, thickness=4).set_color(E_COLOR)
        self.play(LaggedStartMap(GrowArrow, back, lag_ratio=0.08), GrowArrow(fwd), run_time=1.5)
        self.play(phase.animate.set_value(1.5), run_time=self.left(1) - 0.7, rate_func=linear)
        integral = Tex(R"\oint \vec{E} \cdot d\vec{\ell} = 0", font_size=60, t2c={R"\vec{E}": E_COLOR})
        integral.move_to(center)
        self.play(Write(integral), run_time=0.7)
        self.upto(1)

        # Potential as a height
        old = Group(ring, lp, rp, proton, bar, frame_line, bar_label, back, fwd, integral)
        self.play(FadeOut(old), run_time=0.4)
        H = 1.6
        n_steps = 18
        steps = VGroup()
        for i in range(n_steps):
            a0, a1 = TAU * i / n_steps, TAU * (i + 1) / n_steps
            z = H * (1 - i / n_steps)
            quad = Polygon(*(
                np.array([r * math.cos(a), r * math.sin(a), h])
                for r, a, h in ((3, a0, z), (3, a1, z), (2, a1, z), (2, a0, z))
            ))
            riser = Polygon(*(
                np.array([r * math.cos(a1), r * math.sin(a1), h])
                for r, h in ((2, z), (3, z), (3, z - H / n_steps), (2, z - H / n_steps))
            ))
            quad.set_fill(interpolate_color(YELLOW_D, BLUE_E, i / n_steps), 0.9).set_stroke(WHITE, 1)
            riser.set_fill(GREY_D, 0.9).set_stroke(WHITE, 0.5)
            steps.add(quad, riser)
        wall = Polygon(*(np.array([r, 0, h]) for r, h in ((2, 0), (3, 0), (3, H), (2, H))))
        wall.set_fill(RED_E, 0.9).set_stroke(RED, 2)
        steps.apply_depth_test()
        wall.apply_depth_test()
        self.frame.reorient(-20, 55, 0, 0.5 * OUT, 7.5)
        ball = GlowDot(color=RED, radius=0.5)
        s = ValueTracker(0)

        def ball_pos(m):
            i = min(s.get_value(), 0.999)
            z = H * (1 - math.floor(i * n_steps) / n_steps)
            m.move_to(np.array([2.5 * math.cos(TAU * i), 2.5 * math.sin(TAU * i), z + 0.2]))
        ball.add_updater(ball_pos)
        self.play(FadeIn(steps), run_time=0.6)
        self.add(ball)
        self.play(s.animate.set_value(0.985), self.frame.animate.increment_theta(25 * DEG),
                  run_time=max(self.left() - 0.6, 1.5), rate_func=linear)
        self.play(FadeIn(wall), run_time=0.4)
        self.done(0.4)
        self.play(FadeOut(Group(steps, wall, ball)), run_time=0.4)
        self.frame.to_default_state()

        # Flip the plates while the proton is away
        self.say("p7")
        lp.set_color(BLUE)
        rp.set_color(RED)
        phase.set_value(-0.45)

        def gap_v(laps):
            return math.cos(TAU * laps)

        def color_plates(m):
            v = gap_v(phase.get_value())
            m[0].set_fill(interpolate_color(BLUE, RED, (1 + v) / 2))
            m[1].set_fill(interpolate_color(BLUE, RED, (1 - v) / 2))
        plates = VGroup(lp, rp)
        plates.add_updater(color_plates)
        energy["f"] = lambda laps: 0.5 + 0.8 * sum(
            smooth(clip((laps - n) / 0.05 + 0.5, 0, 1)) for n in range(6))
        arrow = Arrow(ORIGIN, 0.5 * LEFT, buff=0).set_color(E_COLOR)

        def field_arrow(m):
            v = gap_v(phase.get_value())
            w = 0.5 * (abs(v) + 0.05) * np.sign(v)
            c = center + R * UP
            m.become(Arrow(c + w / 2 * RIGHT, c - w / 2 * RIGHT, buff=0, thickness=4).set_color(E_COLOR))
        arrow.add_updater(field_arrow)
        self.play(*(FadeIn(m) for m in (ring, plates, arrow, proton, bar, frame_line, bar_label)), run_time=0.7)
        self.play(phase.animate.set_value(4.4), run_time=self.left() + 2.2, rate_func=linear)
        self.wait(0.2)
        self.clear_all()


class S03_Linac(NarratedScene):
    def construct(self):
        n_cells = 8
        speeds = np.sqrt(0.55 + np.arange(n_cells))
        lengths = speeds / speeds.sum() * 11.6
        x_gaps = -5.3 + np.concatenate([[0], np.cumsum(lengths)])
        gap = 0.26
        y0 = 1.0
        r = 0.42

        time = ValueTracker(-0.5)  # in half periods; the proton meets gap n at time n

        def x_of(t):
            if t < 0:
                return x_gaps[0] + t * lengths[0] * 0.8
            if t >= n_cells:
                return x_gaps[-1] + (t - n_cells) * lengths[-1]
            n = int(t)
            return x_gaps[n] + (t - n) * lengths[n]

        # Tube k sits between gap k and gap k+1. Tube -1 is the source side.
        tubes = VGroup()
        edges = [(-6.9, x_gaps[0])] + list(itertools.pairwise(x_gaps)) + [(x_gaps[-1], 7.6)]
        for a, b in edges:
            body = Rectangle(b - a - gap, 2 * r).move_to([(a + b) / 2, y0, 0])
            cap_r = Ellipse(width=0.16, height=2 * r).move_to(body.get_right())
            cap_l = Ellipse(width=0.16, height=2 * r).move_to(body.get_left())
            tube = VGroup(body, cap_l, cap_r)
            tubes.add(tube.set_stroke(WHITE, 1.5))

        def potential(k, t):
            return (-1)**(k + 1) * math.cos(PI * t)

        def color_tubes(m):
            for k, tube in enumerate(m, start=-1):
                c = interpolate_color(BLUE_D, RED_D, (1 + potential(k, time.get_value())) / 2)
                tube.set_fill(c, 0.45)
        tubes.add_updater(color_tubes)

        rails = VGroup()
        for s in (1, -1):
            y = y0 + s * 1.15
            rails.add(Line([-6.6, y, 0], [6.9, y, 0]))
        for i, (a, b) in enumerate(edges):
            s = 1 if i % 2 == 0 else -1
            x = (a + b) / 2
            rails.add(Line([x, y0 + s * r, 0], [x, y0 + s * 1.15, 0]))
        rails.set_stroke(GREY_B, 2)

        fields = VGroup()

        def make_fields(m):
            t = time.get_value()
            new = VGroup()
            for n, x in enumerate(x_gaps):
                f = (-1)**n * math.cos(PI * t)
                w = 0.36 * f
                if abs(w) < 0.03:
                    w = 0.03
                for dy in (-0.24, 0.24):
                    new.add(Arrow([x - w / 2, y0 + dy, 0], [x + w / 2, y0 + dy, 0], buff=0, thickness=3))
            m.set_submobjects(list(new.set_color(E_COLOR)))
        fields.add_updater(make_fields)

        proton = get_proton(0.13)
        proton.add_updater(lambda m: m.move_to([x_of(time.get_value()), y0, 0]))

        # Voltage trace
        axes = Axes((0, 8, 1), (-1.2, 1.2, 1), width=9, height=1.7,
                    axis_config={"include_ticks": False, "stroke_color": GREY_B})
        axes.move_to(2.1 * DOWN)
        wave = axes.get_graph(lambda t: math.cos(PI * t)).set_stroke(E_COLOR, 3)
        v_lab = label("voltage", 36, E_COLOR).next_to(axes, LEFT)
        t_lab = label("time", 36).next_to(axes.x_axis, RIGHT)
        vdot = GlowDot(color=WHITE, radius=0.3)
        vdot.add_updater(lambda m: m.move_to(
            axes.c2p(clip(time.get_value(), 0, 8), math.cos(PI * clip(time.get_value(), 0, 8)))))

        self.say("l1")
        self.play(LaggedStartMap(FadeIn, tubes, shift=0.3 * RIGHT, lag_ratio=0.12), run_time=2.2)
        self.play(ShowCreation(rails, lag_ratio=0.05), run_time=1.6)
        time.set_value(0)
        self.play(ShowCreation(axes), FadeIn(v_lab), FadeIn(t_lab), ShowCreation(wave), run_time=1.5)
        self.add(vdot)
        self.play(time.animate.set_value(4), run_time=self.left(1), rate_func=linear)
        self.play(FadeOut(vdot), run_time=0.3)
        time.set_value(-0.5)
        no_field = VGroup(label(R"$\vec{E} = 0$ inside", 36, GREY_A))
        no_field.next_to(tubes[4], DOWN, buff=0.25).set_backstroke(BLACK, 8)
        self.play(FadeIn(fields), FadeIn(no_field), run_time=0.8)
        time.set_value(0)
        self.play(FlashAround(VGroup(*fields[0:2]), color=YELLOW), run_time=1.2)
        self.done()
        self.play(FadeOut(no_field), run_time=0.3)

        self.say("l2")
        time.set_value(-0.5)
        self.play(FadeIn(proton), FadeIn(vdot), run_time=0.8)
        self.add(proton)
        self.play(time.animate.set_value(3.3), run_time=self.left() - 0.6, rate_func=linear)
        self.play(time.animate.set_value(8.6), run_time=4.0, rate_func=linear)

        self.say("l3")
        braces = VGroup(*(
            Brace(tubes[k + 1], DOWN, buff=0.1) for k in (0, 3, 7)
        ))
        formula = Tex(R"L = v \cdot \tfrac{1}{2} T", font_size=60, t2c={"v": V_COLOR, "L": WHITE})
        formula.move_to(2.2 * DOWN)
        self.play(LaggedStartMap(GrowFromCenter, braces, lag_ratio=0.3),
                  FadeOut(proton), run_time=1.6)
        time.set_value(-0.5)
        self.add(proton)
        self.play(time.animate.set_value(2.5), run_time=max(self.left(1), 1), rate_func=linear)
        vdot.clear_updaters()
        total = self.left() + 0.8
        self.play(
            FadeOut(Group(axes, wave, v_lab, t_lab, vdot), time_span=(0, 0.5)),
            Write(formula, time_span=(0.5, 1.7)),
            time.animate.set_value(8.6), run_time=total, rate_func=linear,
        )
        self.done(0.7)
        tubes.clear_updaters()
        self.clear_all(0.5)
        self.cavity()

    def cavity(self):
        n = 6
        w = 1.9
        xs = np.linspace(-n * w / 2, n * w / 2, 600)

        def wall(x):
            u = ((x + n * w / 2) / w) % 1
            return 0.55 + 1.25 * math.sin(PI * u)**0.8
        top = VMobject().set_points_smoothly([[x, wall(x), 0] for x in xs[::6]])
        cavity = VGroup(top, top.copy().flip(RIGHT, about_point=ORIGIN))
        cavity.set_stroke(GREY_A, 4)
        t = ValueTracker(0)
        speed = w  # one cell per half period

        # Standing wave: neighbouring cells point opposite ways, and oscillate in time
        def field(x, time):
            return -math.sin(PI * (x + n * w / 2) / w) * -1 * math.sin(PI * time)

        wave = VMobject()

        def update_wave(m):
            m.set_points_smoothly([[x, 0.95 * field(x, t.get_value()), 0] for x in xs[::8]])
            m.set_stroke(E_COLOR, 4)
        wave.add_updater(update_wave)
        arrows = VGroup()

        def update_arrows(m):
            new = []
            for x in -n * w / 2 + w * (np.arange(n) + 0.5):
                f = field(x, t.get_value())
                l = 0.75 * (f if abs(f) > 0.06 else 0.06)
                for y in (-0.55, 0.55):
                    new.append(Arrow([x - l, y, 0], [x + l, y, 0], buff=0, thickness=3.5).set_color(E_COLOR).set_opacity(0.6))
            m.set_submobjects(new)
        arrows.add_updater(update_arrows)
        bunch = Group(*(get_proton(0.13) for _ in range(3)))

        def update_bunch(m):
            for i, p in enumerate(m):
                p.move_to([-n * w / 2 + speed * (t.get_value() - 2 * i), 0, 0])
        bunch.add_updater(update_bunch)
        name = label("radio-frequency cavity", 48).to_edge(UP, buff=0.7)

        self.say("l4")
        self.play(ShowCreation(cavity, lag_ratio=0), Write(name), run_time=1.5)
        self.add(arrows, wave, bunch)
        t.set_value(0)
        self.play(t.animate.set_value(6.0 + 0.6), run_time=self.left() + 0.5, rate_func=linear)
        self.clear_all()


class S04_Speed(NarratedScene):
    def construct(self):
        axes = Axes((0, 6, 1), (0, 1.4, 0.5), width=10, height=4.9,
                    axis_config={"stroke_color": GREY_A})
        axes.move_to(0.15 * DOWN + 0.3 * RIGHT)
        axes.x_axis.add_numbers(range(1, 6), font_size=28)
        x_lab = label("kinetic energy (GeV)", 36).next_to(axes.x_axis, DOWN, buff=0.45)
        y_lab = label("speed", 36, V_COLOR).next_to(axes.y_axis, UP, buff=0.15)
        m = 0.938272
        rel = axes.get_graph(lambda k: math.sqrt(1 - 1 / (1 + k / m)**2), x_range=(0.0, 6, 0.01)).set_stroke(V_COLOR, 5)
        newton = axes.get_graph(lambda k: math.sqrt(2 * k / m), x_range=(0, 0.92, 0.01)).set_stroke(GREY_B, 3)
        newton_lab = label("Newton", 32, GREY_B).next_to(newton.get_end(), RIGHT, buff=0.2)
        c_line = DashedLine(axes.c2p(0, 1), axes.c2p(6, 1)).set_stroke(YELLOW, 2)
        c_lab = Tex("c", font_size=48).set_color(YELLOW).next_to(c_line, LEFT)

        self.say("s1")
        self.play(ShowCreation(axes), Write(x_lab), Write(y_lab), run_time=1.4)
        dot = GlowDot(color=RED, radius=0.4).move_to(rel.get_start())
        a = ValueTracker(0)
        rel_full = rel.copy()
        rel.add_updater(lambda m: m.pointwise_become_partial(rel_full, 0, a.get_value()))
        dot.add_updater(lambda m: m.move_to(rel.get_end()))
        self.add(rel, dot)
        self.play(a.animate.set_value(0.2), ShowCreation(newton), FadeIn(newton_lab, time_span=(1.2, 2)),
                  run_time=max(self.left(1) - 0.1, 1))
        self.play(ShowCreation(c_line), Write(c_lab), run_time=0.8)
        self.play(a.animate.set_value(1), run_time=max(self.left() - 0.2, 1), rate_func=linear)
        self.done()
        self.clear_all()

        # Injection against collision energy
        rows = VGroup(
            VGroup(label("into the LHC", 42), Tex(R"450 \text{ GeV}", font_size=54).set_color(P_COLOR),
                   Tex(R"0.9999978\,c", font_size=54).set_color(V_COLOR)),
            VGroup(label("top energy", 42), Tex(R"6800 \text{ GeV}", font_size=54).set_color(P_COLOR),
                   Tex(R"0.99999999\,c", font_size=54).set_color(V_COLOR)),
        )
        for row, y in zip(rows, (1.0, -1.4)):
            for mob, x in zip(row, (-4.6, 0, 4.4)):
                mob.move_to([x, y, 0])
        heads = VGroup(label("energy", 42, P_COLOR).move_to([0, 2.6, 0]), label("speed", 42, V_COLOR).move_to([4.4, 2.6, 0]))
        on_baseline((heads[0], 0), (heads[1], 2))
        rule = Line(6.5 * LEFT, 6.5 * RIGHT).set_stroke(GREY_C, 1).shift(2.1 * UP)
        arr = VGroup(*(Arrow([x, 0.6, 0], [x, -1.0, 0], buff=0.1).set_color(GREY_A) for x in (-0.6, 3.6)))
        gains = VGroup(
            Tex(R"\times 15", font_size=54).set_color(P_COLOR).next_to(arr[0], RIGHT),
            Tex(R"+0.0002\%", font_size=54).set_color(V_COLOR).next_to(arr[1], RIGHT),
        )
        self.say("s2")
        self.play(FadeIn(heads), ShowCreation(rule), FadeIn(rows[0], 0.2 * UP))
        self.upto(1)
        self.play(FadeIn(rows[1], 0.2 * DOWN), LaggedStartMap(GrowArrow, arr), run_time=1)
        self.play(Write(gains[0]), run_time=0.8)
        self.wait(max(self.left() - 3.4, 0.1))
        self.play(Write(gains[1]), run_time=1)
        self.done()
        self.clear_all()

        self.say("s3")
        eqs = VGroup(
            Tex(R"E = \gamma\, m c^2", font_size=72, t2c={"E": P_COLOR, R"\gamma": YELLOW}),
            Tex(R"p = \gamma\, m v", font_size=72, t2c={"p": P_COLOR, R"\gamma": YELLOW, "v": V_COLOR}),
        ).arrange(RIGHT, buff=1.6).shift(0.9 * UP)
        num = Integer(480, font_size=66).set_color(YELLOW)
        gam = Tex(R"\gamma =", font_size=66, t2c={R"\gamma": YELLOW}).move_to(1.3 * DOWN + 1 * LEFT)
        num.next_to(gam, RIGHT, buff=0.25)
        num.add_updater(lambda m: m.next_to(gam, RIGHT, buff=0.25))
        self.play(Write(eqs), run_time=1.8)
        self.play(FadeIn(gam), FadeIn(num), run_time=0.5)
        g = ValueTracker(480)
        num.add_updater(lambda m: m.set_value(int(g.get_value())))
        self.play(g.animate.set_value(7247), run_time=max(self.left(), 1))
        self.done(0.5)
        self.clear_all()
