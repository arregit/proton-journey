"""Part 2: the Booster. Bending, rigidity, and filling the ring through a foil."""

from kit3d import *
from long_b import L06_Bend, bent_path


class E06_Bend(ExtScene, L06_Bend):
    def construct(self):
        self.arrival()
        self.turning()
        self.cyclotron()
        self.synchrotron()
        self.ranges()

    def arrival(self):
        self.say("b0")
        self.wait(0.3)
        long_line = Line(5.5 * LEFT, 6.5 * RIGHT).set_stroke(YELLOW, 5)
        dot = GlowDot(long_line.get_start(), color=WHITE, radius=0.4)
        half = Tex(R"v \approx 0.52\,c", font_size=60, t2c={"v": V_COLOR}).shift(1.2 * UP)
        self.play(ShowCreation(long_line), FadeIn(dot), Write(half), run_time=1.2)
        self.play(dot.animate.move_to(8 * RIGHT), run_time=max(self.left(1) - 0.8, 1), rate_func=linear)
        self.play(FadeOut(Group(long_line, half, dot)), run_time=0.5)
        self.map_stop(0, "Booster", ("157 m around", R"160 MeV $\to$ 2 GeV"), run_time=1.8)
        self.done(1.6)
        self.leave_map()

    def turning(self):
        """A proton between two round poles. The field points up, so it turns clockwise."""
        theta, R = -24, 1.75
        side = rotate_vector(RIGHT, theta * DEG)
        self.look(theta, 60, 7.6, 2.45 * side + 0.1 * IN)
        self.glide(40, turn=34, tilt=-22)
        floor, roof = annulus(0, 2.7, -1.3, NORTH, 0.6), annulus(0, 2.7, 1.3, BLUE, 0.13)
        spots = [(x, y) for x in np.arange(-2.4, 2.5, 0.8) for y in np.arange(-2.4, 2.5, 0.8) if math.hypot(x, y) < 2.6]
        field = (
            VGroup(*(Arrow(ORIGIN, 2.4 * UP, buff=0, thickness=2).rotate(PI / 2, RIGHT).move_to([x, y, 0]) for x, y in spots))
            .set_color(B_COLOR)
            .set_opacity(0.45)
        )
        b_lab = pointer(R"\vec{B}", B_COLOR, lambda: np.array([-2.5, 1.2, 1.7]), self.frame, 54)
        ang = ValueTracker(PI / 2)
        ang.add_updater(lambda m, dt: m.increment_value(-1.3 * dt))

        def pos():
            return R * rotate_vector(RIGHT, ang.get_value())

        def ahead():
            return rotate_vector(DOWN, ang.get_value())

        def vec(direction, color):
            arrow = Arrow(ORIGIN, RIGHT, buff=0, thickness=5).set_color(color)
            return arrow.add_updater(lambda m: m.put_start_and_end_on(pos() + 0.14 * direction(), pos() + 1.3 * direction()))

        proton = Ball().add_updater(lambda m: m.put(pos()))
        v_arrow, f_arrow = vec(ahead, V_COLOR), vec(lambda: -pos() / R, YELLOW)
        v_lab = pointer(R"\vec{v}", V_COLOR, lambda: pos() + 1.6 * ahead(), self.frame)
        f_lab = pointer(R"\vec{F}", YELLOW, lambda: pos() * (1 - 1.62 / R) + 0.25 * OUT, self.frame)
        tail = TracingTail(proton, time_traced=4.8, stroke_color=RED, stroke_width=(1, 5))

        self.say("b1")
        self.play(FadeIn(floor), FadeIn(roof), run_time=0.9)
        self.add(field, roof)
        self.play(LaggedStartMap(FadeIn, field, shift=0.5 * OUT, lag_ratio=0.03), FadeIn(b_lab), run_time=1.6)
        self.upto(1)
        self.add(ang, tail)
        self.play(appear(proton), FadeIn(v_arrow), FadeIn(v_lab), run_time=0.6)
        self.play(FadeIn(f_arrow), FadeIn(f_lab), run_time=0.7)
        self.add(roof)
        work = formula(R"\vec{F} \perp \vec{v}", 72, **{R"\vec{F}": YELLOW, R"\vec{v}": V_COLOR})
        same = caption("it turns, but never speeds up", 40)
        VGroup(work, same).arrange(DOWN, buff=0.45).move_to([3.7, 0.9, 0])
        self.play(Write(work), run_time=1)
        self.upto(1, 4.6)
        self.play(Write(same), run_time=1.2)
        self.done(1.2)

        self.say("b2")
        circ = Circle(radius=R).set_stroke(WHITE, 2, 0.8)
        spoke = VMobject().set_stroke(WHITE, 3).add_updater(lambda m: m.set_points_as_corners([ORIGIN, pos()]))
        rho = pointer(R"\rho", WHITE, lambda: 0.5 * pos() + 0.28 * ahead(), self.frame, 54)
        self.play(FadeOut(VGroup(work, same)), ShowCreation(circ), run_time=1.4)
        self.play(FadeOut(VGroup(f_arrow, f_lab)), FadeIn(spoke), FadeIn(rho), run_time=0.8)
        self.upto(1)
        kw = {"v": V_COLOR, "B": B_COLOR, "p": P_COLOR, "q": RED}
        eqs = [formula(t, 76, **kw).move_to([3.7, 0.6, 0]) for t in (R"q v B = {p v \over \rho}", R"q B = {p \over \rho}")]
        eqs.append(formula(R"B \rho = {p \over q}", 104, **kw).move_to([3.7, 0.6, 0]))
        self.play(Write(eqs[0]), run_time=1.8)
        self.upto(2)
        strike = VGroup(*(Line(DL, UR).set_height(0.55).move_to(m) for m in eqs[0]["v"])).set_stroke(YELLOW, 5).fix_in_frame()
        self.play(ShowCreation(strike), run_time=0.7)
        self.wait(0.6)
        self.play(FadeOut(strike), TransformMatchingTex(eqs[0], eqs[1]), run_time=1.2)
        self.upto(3)
        self.play(TransformMatchingTex(eqs[1], eqs[2]), run_time=1.3)
        box = SurroundingRectangle(eqs[2], buff=0.3).set_stroke(YELLOW, 3).fix_in_frame()
        self.play(ShowCreation(box), run_time=0.8)
        self.done(1.8)

        # Three momenta in the same field, side by side where they enter
        self.say("b2r")
        self.play(
            FadeOut(Group(proton, v_arrow, v_lab, circ, spoke, rho, box)),
            Fade(tail, lambda m, a: m.stroke_config.update(opacity=(0, 1 - a)), remover=True),
            eqs[2].animate.scale(0.75).move_to([3.9, 2.4, 0]),
            run_time=0.9,
        )
        self.remove(ang)
        name = caption("magnetic rigidity", 48, YELLOW).next_to(eqs[2], DOWN, buff=0.4).fix_in_frame()
        start = 2.45 * LEFT
        t = self.clock()
        orbits, balls, tags = VGroup(), Group(), VGroup()

        def circling(c, r):
            return lambda m: m.put(c + r * rotate_vector(LEFT, -2.6 * t.get_value() / r))

        for k, col in enumerate((GREEN_B, GREEN_C, GREEN_D)):
            r = 0.8 * (k + 1)
            c = start + r * RIGHT
            orbits.add(Arc(PI, -TAU, radius=r, arc_center=c).set_stroke(col, 4))
            balls.add(Ball(0.11).add_updater(circling(c, r)))
            tags.add(
                face_camera(
                    Tex(("p", "2p", "3p")[k], font_size=44).set_color(P_COLOR).set_backstroke(BLACK, 8), self.frame
                ).move_to(c + 1.0 * r * rotate_vector(RIGHT, -62 * DEG) + 0.3 * rotate_vector(RIGHT, -62 * DEG))
            )
        self.play(Write(name), run_time=0.9)
        for k in range(3):
            self.play(ShowCreation(orbits[k]), appear(balls[k]), FadeIn(tags[k]), run_time=1.0)
        numbers = formula(R"B\rho~[\text{T\,m}] \approx 3.34~p~[\text{GeV}/c]", 42, p=P_COLOR, B=B_COLOR)
        numbers.next_to(name, DOWN, buff=0.6).fix_in_frame()
        self.upto(0, 6.4)
        self.play(FadeIn(numbers, 0.2 * UP), run_time=0.8)
        self.done(1.4)
        self.remove(t)
        self.fade_flat()

    def cyclotron(self):
        """Seen from above, flat, so that the half turns and the pushes across the gap are easy to follow."""
        R, gap = 2.8, 0.13
        self.look(0, 0, 7.6, 1.7 * RIGHT)
        dees = VGroup()
        for s in (1, -1):
            dee = VMobject().set_points_as_corners(
                [[s * (gap + R * math.cos(a)), R * math.sin(a), 0] for a in (*np.linspace(-PI / 2, PI / 2, 61), -PI / 2)]
            )
            dees.add(dee.set_stroke(GREY_A, 2).set_fill(GREY_B, 0.3))
        n = 18
        radii = 2.6 * np.sqrt(np.arange(1, n + 1) / n)  # equal steps of energy at each crossing of the gap
        centres = np.concatenate([[0], np.cumsum(-((-1.0) ** np.arange(1, n)) * np.diff(radii))])
        centres -= centres[-6:].mean()
        # Half circles that start where the last one ended, on the other side of the gap. Each takes the same time
        when, track = [], []
        for i, (r, c) in enumerate(zip(radii, centres)):
            a = PI / 2 - PI * (i + np.linspace(0, 1, 60))
            cross = gap / (PI * r)
            when.append(i + np.linspace(cross, 1 - cross, 60))
            track.append(np.stack([r * np.cos(a) + (-1) ** i * gap, c + r * np.sin(a)], 1))
        when, track = np.concatenate(when), np.concatenate(track)

        def at(u):
            return np.stack([np.interp(u, when, track[:, 0]), np.interp(u, when, track[:, 1]), 0 * u + 0.05], 1)

        u = ValueTracker(0)
        proton = Ball(0.12).add_updater(lambda m: m.put(at(np.array([u.get_value()]))[0]))
        trail = VMobject().add_updater(
            lambda m: m.set_points_as_corners(at(np.append(when[when < u.get_value()], [u.get_value()] * 2))).set_stroke(RED, 3.5)
        )

        def polarity(m):
            v = math.cos(PI * u.get_value())
            for dee, sign in zip(m, (-1, 1)):
                dee.set_fill(interpolate_color(GREY_B, RED if v * sign > 0 else BLUE, 0.75 * abs(v)), 0.3)

        polarity(dees)
        trend = formula(R"p \uparrow ~~ \Rightarrow ~~ \rho \uparrow", 60, p=P_COLOR).move_to([4.6, 1.3, 0])
        name = caption("cyclotron", 60, YELLOW).move_to([4.6, 0.1, 0])

        self.say("b3")
        self.play(FadeIn(dees), run_time=0.9)
        dees.add_updater(polarity)
        self.add(trail, proton)
        self.play(appear(proton), run_time=0.4)
        self.play(
            u.animate.set_value(0.62 * n),
            Write(trend, time_span=(3.0, 4.2)),
            run_time=max(self.left(1) - 1.5, 3),
            rate_func=linear,
        )
        self.play(u.animate.set_value(0.8 * n), run_time=1.4, rate_func=linear)
        self.play(u.animate.set_value(n - 0.01), Write(name, time_span=(0, 0.9)), run_time=1.6, rate_func=linear)
        self.done(1.0)
        self.cyc = Group(trail, proton, trend, name)
        self.dees = dees

    def synchrotron(self):
        R = 2.65
        self.say("b4")
        width = Line([-2.95, -3.15, 0], [2.95, -3.15, 0]).set_stroke(WHITE, 3)
        ends = VGroup(*(Line(0.18 * DOWN, 0.18 * UP).move_to(width.pfp(a)) for a in (0, 1))).set_stroke(WHITE, 3)
        size = caption("5.6 km", 60).move_to([4.6, 0.6, 0])
        why = caption("to reach LHC momentum", 38, GREY_A).next_to(size, DOWN, buff=0.3).fix_in_frame()
        self.play(
            FadeOut(self.cyc, time_span=(0, 0.5)),
            ShowCreation(width),
            FadeIn(ends),
            Write(size, time_span=(0.5, 1.5)),
            FadeIn(why, time_span=(0.5, 1.5)),
            run_time=1.5,
        )
        self.upto(1)

        n = 12
        level = ValueTracker(0.05)
        rng = np.random.default_rng(0)
        lower, upper = (
            Group(
                *(sector_block(R - 0.36, R + 0.36, TAU * i / n + 0.07, TAU * (i + 1) / n - 0.07, z, z + 0.38) for i in range(n))
            )
            for z in (-0.62, 0.24)
        )
        u = np.linspace(0, TAU, 121)
        v = np.linspace(0, TAU, 13)
        pipe = Glass(
            np.stack(
                [
                    np.stack(
                        [(R + 0.16 * np.cos(b)) * np.cos(u), (R + 0.16 * np.cos(b)) * np.sin(u), 0 * u + 0.16 * np.sin(b)], 1
                    )
                    for b in v
                ]
            ),
            GREY_B,
            0.18,
        )
        ang = ValueTracker(0)
        ang.add_updater(lambda m, dt: m.increment_value(-2.9 * dt))
        jitter = rng.normal(0, 1, (260, 3)) * [0.12, 0.06, 0.06]
        beam = Swarm(np.zeros((260, 3)), RED, 0.05, 0.16)

        def run(m):
            a = ang.get_value() + jitter[:, 0]
            r = R + jitter[:, 1]
            m.put(np.stack([r * np.cos(a), r * np.sin(a), jitter[:, 2]], 1))

        beam.add_updater(run)

        def shine(m):
            color = interpolate_color("#0d2136", BLUE_C, level.get_value())
            for half, opacity in zip(m, (1, 0.3)):
                for part in half.family_members_with_points():
                    part.set_fill(color, opacity)

        bars, labs = VGroup(), VGroup()
        for i, (tex, col) in enumerate((("p", P_COLOR), ("B", B_COLOR))):
            bar = Rectangle(0.7, 1).set_fill(col, 0.85).set_stroke(WHITE, 1).fix_in_frame()
            bar.base = np.array([4.3 + 1.3 * i, -1.9, 0])
            bar.add_updater(lambda m: m.set_height(3.6 * level.get_value(), stretch=True).move_to(m.base, DOWN))
            bars.add(bar)
            labs.add(formula(tex, 60, col).next_to(bar.base, DOWN, buff=0.25))
        labs.fix_in_frame()
        self.dees.clear_updaters()
        self.play(FadeOut(Group(self.dees, width, ends, size, why)), run_time=0.6)
        self.look(-20, 56, 7.6, 1.7 * rotate_vector(RIGHT, -20 * DEG))
        self.glide(8, turn=-36, far=1.35)
        magnets = Group(lower, upper)
        shine(magnets)
        self.play(FadeIn(magnets), FadeIn(pipe), run_time=1.0)
        self.add(magnets, ang, lower, beam, pipe, upper)
        self.add(Group(magnets).add_updater(lambda m: shine(m[0])), lower, beam, pipe, upper)
        self.play(appear(beam), FadeIn(bars), FadeIn(labs), run_time=0.7)
        self.play(level.animate.set_value(1), run_time=max(self.left(2) - 0.1, 1), rate_func=linear)
        name = caption("synchrotron", 60, YELLOW).to_corner(UL, buff=0.6)
        rule = formula(R"B \rho = {p \over q}", 56, B=B_COLOR, p=P_COLOR, q=RED).next_to(name, DOWN, buff=0.4, aligned_edge=LEFT)
        self.play(Write(name), run_time=0.8)
        self.play(FadeIn(rule.fix_in_frame(), 0.2 * UP), run_time=0.7)
        self.done(1.4)
        self.fade_flat()


class E07_Foil(ExtScene):
    def construct(self):
        a = 20 * DEG
        # Always turning the same way: from above, to the merging beams, to the foil, and aside for the last panel
        above, merge = (32, 22, 10.4, 1.0, 0.3, 0), (-14, 52, 8.0, 1.16, -0.29, 0)
        close, aside = (-44, 64, 5.6, 2.6, 0, 0.3), (-54, 64, 6.2, 4.1, -1.9, 0.2)
        self.fly(20, above, merge)
        t = self.clock()
        magnet = Group(block((1.9, 3.0, 0.45), NORTH, [0, 0, -0.85]), block((1.9, 3.0, 0.45), BLUE, [0, 0, 0.85], opacity=0.3))
        out = 30.0  # far enough for the beams not to end inside the picture
        paths = {"old": bent_path(a, 0, 6, out), "bad": bent_path(-a, -2 * a, 6, out), "good": bent_path(-a, 0, 6, out)}

        s_old = Stream(paths["old"], RED, t, 840, seed=1)
        l_old = pointer(R"\text{already there}", RED, lambda: np.array([-2.7, -1.9, 0]), self.frame, 40)
        l_new = pointer(R"\text{new}", ORANGE, lambda: np.array([-2.7, 1.7, 0]), self.frame, 40)
        self.say("j1")
        self.play(FadeIn(magnet), run_time=1)
        self.add(s_old, magnet[1])
        self.play(appear(s_old), FadeIn(l_old), run_time=0.8)
        self.upto(1)
        s_bad = Stream(paths["bad"], ORANGE, t, 840, seed=2)
        self.add(s_bad, magnet[1])
        self.play(appear(s_bad), FadeIn(l_new), run_time=1.2)
        miss = caption("same charge, same turn", 42).move_to([3.7, 2.9, 0])
        self.upto(1, 3.0)
        self.play(Write(miss), run_time=1)
        self.upto(2)

        # Liouville: two clouds in phase space can be squeezed against each other, but never stacked
        mid, gap = np.array([4.0, 0.2, 0]), ValueTracker(2.5)
        panel = Rectangle(5.4, 5.2).move_to(mid + 0.2 * UP).set_fill(BLACK, 0.88).set_stroke(GREY_C, 1).fix_in_frame()
        law = caption("Liouville's theorem", 44, YELLOW).move_to([4.0, 2.55, 0])
        axes = VGroup(Line(2.2 * LEFT, 2.2 * RIGHT), Line(1.7 * DOWN, 1.7 * UP)).set_stroke(DIM, 2)
        axes.move_to(mid + 0.15 * DOWN).fix_in_frame()
        pts = disc(700, 0.72, 3)
        clouds = Group(*(GlowDots(on_plane(pts), color=c, radius=0.07).fix_in_frame() for c in (RED, ORANGE)))

        def squeeze(m):
            d = gap.get_value()
            w = min(1.0, d / 1.5)
            for cloud, sgn in zip(m, (-1, 1)):
                cloud.set_points(on_plane(pts * [w, 1 / w], mid + 0.15 * DOWN + sgn * d / 2 * RIGHT))

        clouds.add_updater(squeeze)
        never = caption("squeezed, never stacked", 36).move_to([4.0, -1.92, 0])
        self.play(FadeOut(miss), FadeIn(panel), FadeIn(axes), FadeIn(clouds), Write(law), run_time=1.0)
        self.play(gap.animate.set_value(0.72), run_time=2.4)
        self.play(FadeIn(never), gap.animate.set_value(0.9), run_time=1.0)
        self.done(1.2)

        self.say("j2")
        self.fly(self.left(1) + 1.5, merge, close)
        self.play(FadeOut(Group(panel, axes, clouds, law, never, l_new)), vanish(s_bad), run_time=0.7)
        fx, size, speed = 3.4, 0.75, 3.0
        at_foil = paths["good"].get_arc_length() - (out - fx)
        drop, cut = ValueTracker(1.75), {"t": None}  # height of the foil, and when it reached the beam

        def reach():
            """How far the first stripped ion has come. Those ahead of it passed before the foil was there."""
            return at_foil + (speed * (t.get_value() - cut["t"]) if cut["t"] is not None else 0)

        hm = pointer(R"\text{H}^{-}", BLUE, lambda: np.array([-1.9, 1.55, 0]), self.frame, 60)
        s_ion = Stream(paths["good"], BLUE, t, 840, speed=speed, seed=4, where=lambda u: (u < at_foil) | (u >= reach()))
        self.upto(0, 3.4)
        self.add(s_ion, magnet[1])
        self.play(FadeOut(l_old), FadeIn(hm), appear(s_ion), run_time=1.2)
        both = caption("opposite charge, opposite turn", 42).move_to([3.4, 2.9, 0])
        self.play(Write(both), run_time=1.2)
        self.play(FadeOut(hm), run_time=0.6)
        self.upto(1)
        foil = Glass(np.array([[[fx, y, z] for y in (-size, size)] for z in (-size, size)]), GREY_A, 0.55)
        edge = VMobject().set_points_as_corners(
            [[fx, y * size, z * size] for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
        )
        edge.set_stroke(WHITE, 2)

        def lower(m):
            m.move_to([fx, 0, drop.get_value()])
            if cut["t"] is None and drop.get_value() < size:
                cut["t"] = t.get_value()

        for part in (foil, edge):
            part.add_updater(lower)
        f_lab = formula(R"\text{carbon foil},~1\,\mu\text{m}", 44).move_to([-4.2, 3.1, 0])
        self.play(FadeOut(both, time_span=(0, 0.4)), FadeIn(foil), FadeIn(edge), Write(f_lab, time_span=(0.4, 1.3)), run_time=1.3)
        self.upto(2, -1.6)
        rng = np.random.default_rng(8)
        m = 120
        born, way = rng.uniform(0, 1, m), normalize_along_axis(rng.normal(0, 1, (m, 2)), 1)

        def fly(mob):
            u = (born + 0.7 * t.get_value()) % 1
            pts = np.stack([fx + 1.9 * u, way[:, 0] * 1.7 * u**1.3, way[:, 1] * 1.7 * u**1.3], 1)
            hit = cut["t"] is not None and t.get_value() - cut["t"]
            mob.put(np.where((u < 0.7 * hit)[:, None], pts, AWAY))
            mob.tint(color_to_rgb(BLUE_B) * np.sqrt(1 - u)[:, None])

        loose = Swarm(np.zeros((m, 3)), BLUE_B, 0.045, 0.14).add_updater(fly)
        s_pro = Stream(paths["good"], RED, t, 840, speed=speed, seed=4, where=lambda u: (u >= at_foil) & (u < reach()))
        names = VGroup(
            pointer(R"\text{H}^{-}", BLUE, lambda: np.array([fx - 1.5, 0, 0.5]), self.frame),
            pointer("p^{+}", RED, lambda: np.array([fx + 2.6, 0, -0.55]), self.frame),
            pointer("2\\,e^{-}", BLUE_B, lambda: np.array([fx + 1.6, 0, 1.75]), self.frame),
        )
        self.add(s_pro, loose, foil, edge)
        self.play(drop.animate.set_value(0), FadeIn(names[0]), run_time=1.6)
        self.play(FadeIn(names[1:]), run_time=0.8)
        self.upto(3)

        # Painting: every lap adds a small blob a little further out, while the cloud keeps turning
        laps = ValueTracker(0)
        N, per = 48, 34
        r = 1.45 * np.sqrt((np.arange(N) + 0.3) / N)
        spots = (np.stack([r, 0 * r], 1)[:, None] + rng.normal(0, 0.09, (N, per, 2))).reshape(-1, 2)
        birth = np.repeat(np.arange(N), per)
        mid = np.array([4.2, -0.35, 0])
        panel = Rectangle(4.9, 6.1).move_to([4.2, 0.0, 0]).set_fill(BLACK, 0.9).set_stroke(GREY_C, 1).fix_in_frame()
        axes = VGroup(Line(1.9 * LEFT, 1.9 * RIGHT), Line(1.9 * DOWN, 1.9 * UP)).set_stroke(DIM, 2).move_to(mid).fix_in_frame()
        paint = GlowDots(np.zeros((N * per, 3)), color=RED, radius=0.07).fix_in_frame()

        def fill(m):
            age = laps.get_value() - birth
            m.set_points(np.where((age >= 0)[:, None], on_plane(rot(spots, TAU * 0.2764 * age), mid), AWAY))

        paint.add_updater(fill)
        brush = Circle(radius=0.2).set_stroke(YELLOW, 3).fix_in_frame()
        brush.add_updater(lambda m: m.move_to(mid + r[int(clip(laps.get_value(), 0, N - 1))] * RIGHT))
        word = caption("lap", 44).move_to([3.9, 2.45, 0])
        count = Integer(1, font_size=52).set_color(YELLOW).fix_in_frame()

        def tally(m):
            m.set_value(max(1, min(int(laps.get_value()), N))).next_to(word, RIGHT, buff=0.22)
            on_baseline((word, 0), (m, 0))

        count.add_updater(tally)
        self.fly(3, close, aside)
        self.play(FadeOut(f_lab), FadeOut(names[1:]), FadeIn(panel), FadeIn(axes), FadeIn(word), FadeIn(count), run_time=0.7)
        self.add(paint, brush)
        self.play(laps.animate.set_value(N + 4), run_time=max(self.left() - 1.0, 4), rate_func=linear)
        self.play(FadeOut(brush), laps.animate.set_value(N + 7), run_time=1.0, rate_func=linear)
        self.done(0.8)
        self.fade_flat()
