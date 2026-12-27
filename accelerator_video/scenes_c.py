"""Part 3: the whole machine, collisions, and the takeaway."""
from common import *


class S08_Machine(NarratedScene):
    def construct(self):
        self.chain()
        self.targets()
        self.collision()

    def chain(self):
        frame = self.frame
        # True relative sizes, 1 unit = 100 m of radius
        linac = Line(1.2 * LEFT, ORIGIN).set_stroke(YELLOW, 5)
        booster = Circle(radius=0.25).shift(0.25 * UP).rotate(-PI / 2, about_point=0.25 * UP)
        c_ps = booster.get_center() + 1.25 * normalize(np.array([1, 0.5, 0]))
        ps = Circle(radius=1.0).move_to(c_ps)
        c_sps = c_ps + 12.0 * normalize(np.array([0.4, 1, 0]))
        sps = Circle(radius=11.0).move_to(c_sps)
        c_lhc = c_sps + 31.4 * normalize(np.array([-1, 0.55, 0]))
        lhc = Circle(radius=42.4).move_to(c_lhc)
        rings = [booster, ps, sps, lhc]
        for r, col in zip(rings, (TEAL, PURPLE_B, BLUE, BLUE_B)):
            r.set_stroke(col, 5)

        h0 = 2.4
        frame.set_height(h0).move_to(0.35 * LEFT + 0.35 * UP)

        def screen_dot(color=WHITE, size=0.45):
            d = GlowDot(color=color)
            d.add_updater(lambda m: m.set_radius(size * frame.get_height() / 8))
            return d
        bottle = VGroup(RoundedRectangle(0.16, 0.34, corner_radius=0.05), Rectangle(0.06, 0.06))
        bottle[1].next_to(bottle[0], UP, buff=0)
        bottle.set_fill(RED_E, 1).set_stroke(WHITE, 1).next_to(linac, LEFT, buff=0.06)
        h_lab = Tex(R"\text{H}", font_size=11).move_to(bottle[0])

        def tag(name, energy, height):
            t = VGroup(label(name, 44), label(energy, 40, P_COLOR)).arrange(DOWN, buff=0.12)
            return t.scale(height / 8).set_backstroke(BLACK, 8)

        beam = screen_dot()
        self.say("c1")
        t0 = tag("linac", "160 MeV", h0).next_to(linac, DOWN, buff=0.08)
        self.play(FadeIn(VGroup(bottle, h_lab)), run_time=1.0)
        self.upto(0, 2.0)
        self.play(ShowCreation(linac), FadeIn(t0), run_time=1.0)
        beam.move_to(linac.get_start())
        self.play(FadeIn(beam), run_time=0.2)
        self.play(beam.animate.move_to(linac.get_end()), rate_func=lambda t: t**2, run_time=max(self.left(1) - 0.1, 0.6))

        # Each ring: arrive, circle, hand over while the camera pulls out
        def circle_from(ring, turns, start_pt):
            c, r = ring.get_center(), ring.get_width() / 2
            a0 = angle_of_vector(start_pt - c)
            return lambda t: c + r * rotate_vector(RIGHT, a0 + turns * TAU * t)

        def ride(path, run_time, *others):
            self.play(UpdateFromAlphaFunc(beam, lambda m, a: m.move_to(path(a))), *others,
                      run_time=run_time, rate_func=linear)

        touch = {
            "ps": booster.get_center() + 0.25 * normalize(c_ps - booster.get_center()),
            "sps": c_ps + 1.0 * normalize(c_sps - c_ps),
            "lhc": c_lhc + 42.4 * normalize(c_sps - c_lhc),
        }
        budget = self.left(2)
        t1 = tag("Booster", "2 GeV", 3.2).next_to(booster, UL, buff=0.05).shift(0.25 * LEFT)

        def turns_between(ring, p, q, n):
            c = ring.get_center()
            return n + ((angle_of_vector(q - c) - angle_of_vector(p - c)) / TAU) % 1

        def arc_path(ring, p, q, n):
            return circle_from(ring, turns_between(ring, p, q, n), p)

        ride(arc_path(booster, ORIGIN, touch["ps"], 2), 0.26 * budget,
             FadeIn(booster, time_span=(0, 0.2)), FadeIn(t1, time_span=(0.1, 0.6)),
             FadeOut(t0, time_span=(0, 0.4)),
             frame.animate.set_height(4.2).move_to(0.6 * RIGHT + 0.5 * UP))
        t2 = tag("PS", "26 GeV", 5).move_to(c_ps)
        ride(arc_path(ps, touch["ps"], touch["sps"], 1), 0.30 * budget,
             FadeIn(ps, time_span=(0, 0.2)), FadeIn(t2, time_span=(0.1, 0.6)), FadeOut(t1, time_span=(0.2, 0.7)),
             frame.animate(rate_func=rush_into).set_height(9).move_to(c_ps + 1.5 * UP))
        t3 = tag("SPS", "450 GeV", 32).move_to(c_sps)
        ride(arc_path(sps, touch["sps"], touch["lhc"], 1), 0.44 * budget - 0.1,
             FadeIn(sps, time_span=(0, 0.2)), FadeIn(t3, time_span=(0.4, 1)), FadeOut(t2, time_span=(0.2, 0.7)),
             frame.animate(time_span=(0, 0.28 * budget)).set_height(36).move_to(c_sps))
        self.upto(2)
        big_h = 104
        t4 = tag("LHC", "6800 GeV", big_h).scale(1.25).move_to(c_lhc + 14 * UP)
        ride(circle_from(lhc, 1.4, touch["lhc"]), 2.6,
             FadeIn(lhc, time_span=(0, 0.3)), FadeIn(t4, time_span=(1, 1.8)), FadeOut(t3, time_span=(0.4, 1.4)),
             frame.animate.set_height(big_h).move_to(c_lhc))

        items = VGroup(
            VGroup(label("cavities", 54, E_COLOR), label("push", 54)),
            VGroup(label("magnets", 54, B_COLOR), label("bend", 54)),
            VGroup(label("lenses", 54, GREEN), label("focus", 54)),
        )
        for it in items:
            it.arrange(RIGHT, buff=0.3)
        on_baseline((items[0][0], 0), (items[0][1], 1))
        on_baseline((items[1][0], 0), (items[1][1], 0))
        items.arrange(DOWN, buff=0.35, aligned_edge=LEFT).scale(big_h / 8 * 0.72).move_to(c_lhc + 12 * DOWN + 8 * LEFT)
        path = circle_from(lhc, 3.0, beam.get_center())
        total = max(self.left() + 0.4, 2)
        ride(path, total, LaggedStartMap(FadeIn, items, lag_ratio=0.8, time_span=(max(total - 4.4, 0), total - 0.4)))
        self.done()
        beam.clear_updaters()
        self.clear_all()
        frame.to_default_state()

    def targets(self):
        self.say("c2")
        y1, y2 = 1.9, -1.7
        # Fixed target
        p1, tgt = get_proton(0.17), get_proton(0.17, BLUE)
        p1.move_to([-6, y1, 0])
        tgt.move_to([-1.5, y1, 0])
        tail = TracingTail(p1, time_traced=0.4, stroke_color=RED, stroke_width=(0, 8))
        self.play(FadeIn(tgt), FadeIn(p1), run_time=0.7)
        self.add(tail)
        self.wait(0.6)
        self.play(p1.animate.move_to(tgt), run_time=1.0, rate_func=linear)
        rng = np.random.default_rng(2)
        debris = GlowDots(np.repeat(tgt.get_center()[None], 26, 0), color=ORANGE, radius=0.22)
        ends = np.array([tgt.get_center() + np.array([rng.uniform(3.0, 5.6), rng.normal(0, 0.42), 0]) for _ in range(26)])
        self.remove(p1, tgt, tail)
        self.play(Flash(tgt.get_center(), color=ORANGE), debris.animate.set_points(ends), run_time=1.6, rate_func=linear)
        t1 = VGroup(label("available:", 42), Tex(R"113 \text{ GeV}", font_size=54).set_color(P_COLOR)).arrange(RIGHT)
        t1.move_to([-3.9, y1 - 1.0, 0])
        self.play(Write(t1), run_time=1)
        self.upto(1)

        # Collider
        rule = Line(6.5 * LEFT, 6.5 * RIGHT).set_stroke(GREY_D, 1).shift(0.1 * UP)
        a, b = get_proton(0.17), get_proton(0.17)
        a.move_to([-4, y2, 0])
        b.move_to([6, y2, 0])
        tails = [TracingTail(m, time_traced=0.4, stroke_color=RED, stroke_width=(0, 8)) for m in (a, b)]
        self.play(ShowCreation(rule), FadeIn(a), FadeIn(b), run_time=0.5)
        self.add(*tails)
        hit = np.array([1, y2, 0])
        self.play(a.animate.move_to(hit + 0.1 * LEFT), b.animate.move_to(hit + 0.1 * RIGHT), run_time=1.0, rate_func=linear)
        self.remove(a, b, *tails)
        n = 60
        burst = GlowDots(np.repeat(hit[None], n, 0), color=YELLOW, radius=0.22)
        th = rng.uniform(0, TAU, n)
        rr = rng.uniform(0.5, 1.4, n)
        ends = hit + np.stack([rr * np.cos(th) * 1.2, rr * np.sin(th), 0 * rr], 1)
        self.play(Flash(hit, color=YELLOW, flash_radius=0.8), burst.animate.set_points(ends), run_time=1.0, rate_func=rush_from)
        t2 = VGroup(label("available:", 42), Tex(R"13{,}600 \text{ GeV}", font_size=54).set_color(P_COLOR)).arrange(RIGHT)
        t2.move_to([-4.6, y2 - 1.3, 0]).align_to(t1, LEFT)
        self.play(Write(t2), run_time=0.8)
        times = Tex(R"120\times", font_size=84).set_color(YELLOW).move_to([5.0, y2, 0])
        self.wait(max(self.left() - 1.8, 0.1))
        self.play(Write(times), run_time=0.8)
        self.done()
        self.clear_all()

    def collision(self):
        frame = self.frame
        frame.reorient(-50, 70, 0, ORIGIN, 8)
        self.say("c3")
        pipe = Line(9 * LEFT, 9 * RIGHT).set_stroke(GREY_C, 2)
        shells = VGroup()
        for r in (1.2, 2.2, 3.2):
            for x in (-3, 0, 3):
                shells.add(Circle(radius=r).rotate(PI / 2, UP).shift(x * RIGHT))
        shells.set_stroke(BLUE_E, 1.5, 0.7)
        a, b = GlowDot(9 * LEFT, color=RED, radius=0.6), GlowDot(9 * RIGHT, color=RED, radius=0.6)
        self.play(FadeIn(pipe), FadeIn(shells), run_time=0.6)
        self.play(a.animate.move_to(ORIGIN), b.animate.move_to(ORIGIN), run_time=1.0, rate_func=linear)
        self.remove(a, b)
        frame.add_ambient_rotation(8 * DEG)
        rng = np.random.default_rng(8)
        tracks = VGroup()
        for i in range(46):
            pt = rng.uniform(0.5, 3.5)  # helix radius grows with transverse momentum
            q = rng.choice([-1, 1])
            ph = rng.uniform(0, TAU)
            pz = rng.normal(0, 1.0)
            s = np.linspace(0, min(3.4 / (pt * 1.2) + 0.5, 2.6), 50)
            y = pt * (np.sin(ph + q * s) - math.sin(ph)) * q
            z = -pt * (np.cos(ph + q * s) - math.cos(ph)) * q
            x = pz * s * pt * 0.7
            keep = (y**2 + z**2) < 3.3**2
            pts = np.stack([x, y, z], 1)[keep]
            tracks.add(VMobject().set_points_smoothly(pts).set_stroke(
                interpolate_color(YELLOW, ORANGE, rng.uniform()), 2, 0.8))
        # Two photons: the cleanest signature of the 2012 discovery
        photons = VGroup(
            Line(ORIGIN, [1.3, 2.0, 2.4]), Line(ORIGIN, [-0.9, -2.3, -2.1]),
        ).set_stroke(GREEN, 7)
        flash = GlowDot(ORIGIN, color=WHITE, radius=0.3)
        self.play(
            flash.animate.set_radius(3).set_opacity(0),
            *(ShowCreation(t) for t in tracks), run_time=1.6, rate_func=rush_from,
        )
        self.upto(1)
        higgs = Tex(R"H \to \gamma\gamma", font_size=72).set_color(GREEN).fix_in_frame().to_corner(UR, buff=0.7)
        self.play(tracks.animate.set_stroke(opacity=0.25), ShowCreation(photons, lag_ratio=0), Write(higgs), run_time=1.2)
        self.done(1.2)
        frame.clear_updaters()
        self.clear_all()
        frame.to_default_state()


class S09_Outro(NarratedScene):
    def construct(self):
        # The bucket again: a cloud held together by its own errors
        phi_s = 150 * DEG
        rng = np.random.default_rng(4)
        n = 4200
        phi = rng.uniform(-2.0, 2.4, n) + phi_s
        delta = rng.uniform(-1.6, 1.6, n)
        phi_u = PI - phi_s

        def ham(p, d):
            return 0.5 * d**2 + np.cos(p) + p * math.sin(phi_s)
        h0, h1 = ham(phi_s, 0), ham(phi_u, 0)
        depth = (ham(phi, delta) - h0) / (h1 - h0)
        keep = (depth < 0.97) & (phi > phi_u)
        phi, delta, depth = phi[keep], delta[keep], depth[keep]
        self.state = (phi, delta)
        scale = np.array([2.3, 1.9])
        dots = GlowDots(np.zeros((len(phi), 3)), radius=0.085)
        rgba = np.ones((len(phi), 4))
        rgba[:, :3] = color_to_rgb(YELLOW) + depth[:, None] * (color_to_rgb(BLUE) - color_to_rgb(YELLOW))
        dots.set_rgba_array(rgba)
        up = ValueTracker(0)

        def step(m, dt):
            for _ in range(2):
                self.state = synchrotron_step(*self.state, 1.1 * dt, phi_s)
            p, d = self.state
            pts = np.stack([(p - phi_s) * scale[0] + 0.8, d * scale[1] + up.get_value(), 0 * p], 1)
            m.set_points(pts)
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
        self.done(1.8)
        self.play(FadeOut(quote), dots.animate.set_opacity(0.0), run_time=1.0)
        self.clear()

        credits = VGroup(
            label("Animated with ManimGL", 44),
            label("Original score synthesised in Python, narration by Kokoro TTS", 36, GREY_A),
            label("Numbers: CERN AXEL lectures, R. Steerenberg (2023)", 36, GREY_A),
            label("In the style of 3Blue1Brown, not affiliated with it", 36, GREY_A),
        ).arrange(DOWN, buff=0.4)
        self.play(FadeIn(credits, lag_ratio=0.1), run_time=1)
        self.wait(3.5)
        self.play(FadeOut(credits), run_time=1)
        self.wait(0.3)
