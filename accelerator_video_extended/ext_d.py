"""Part 4: resonances. Kicks that add up, the six-pole triangle, the web of tunes, space charge."""

from kit3d import *
from long_b import L10_Resonance


class E11_Resonance(ExtScene, L10_Resonance):
    def construct(self):
        self.setup_view()
        self.integer()
        self.half()
        self.table()
        self.arrows()

    def arrows(self):
        """Successive kicks added tip to tail. Each is turned by n times 2 pi Q against the one before."""
        K, size, start = 30, 0.6, np.array([-1.3, 0.1, 0])
        Q, shown, n = ValueTracker(0.43), ValueTracker(0), {"n": 2}
        dial_c = np.array([-4.7, -0.9, 0])

        def angle(k):
            return TAU * n["n"] * Q.get_value() * k

        def chain(m):
            a = angle(np.arange(K))
            steps = size * np.stack([np.cos(a), np.sin(a), 0 * a], 1)
            ends = start + np.concatenate([np.zeros((1, 3)), np.cumsum(steps, 0)])
            for k, part in enumerate(m):
                on = float(k < shown.get_value())
                d, side = steps[k] / size, np.array([-steps[k][1], steps[k][0], 0]) / size
                p, q = ends[k], ends[k + 1]
                part[0].set_points_as_corners([p, q]).set_stroke(YELLOW, 4, on)
                part[1].set_points_as_corners([q, q - 0.2 * d + 0.09 * side, q - 0.2 * d - 0.09 * side, q]).set_fill(YELLOW, on)

        total = VGroup(*(VGroup(VMobject(), VMobject().set_stroke(width=0)) for _ in range(K))).add_updater(chain)

        head = VGroup(
            label("focusing error", 44), Tex(R"\text{arrow turns by } 2 \times 2\pi Q", font_size=50, t2c={"Q": YELLOW})
        )
        head.arrange(DOWN, buff=0.2, aligned_edge=LEFT).to_corner(UL, buff=0.5)
        dial = Circle(radius=1.25).move_to(dial_c).set_stroke(GREY_B, 2)
        ghosts = VGroup()

        def hand(k, color=YELLOW, width=5.0):
            return Arrow(dial_c, dial_c + 1.25 * rotate_vector(RIGHT, angle(k)), buff=0, thickness=width).set_color(color)

        q_head = Tex("Q =", font_size=64, t2c={"Q": YELLOW}).move_to([4.6, 3.1, 0])
        value = DecimalNumber(0.43, num_decimal_places=3, font_size=64)
        value.add_updater(lambda m: m.set_value(Q.get_value()).next_to(q_head, RIGHT, buff=0.2))

        self.say("r8")
        self.wait(1.0)
        self.play(FadeIn(dial), GrowArrow(first := hand(0)), run_time=1.2)
        self.wait(0.8)
        self.play(FadeIn(head[0]), run_time=0.7)
        self.upto(0, 7.2)
        self.play(FadeIn(head[1]), FadeIn(q_head), FadeIn(value), run_time=0.8)
        now = first
        for k in range(1, 4):
            step = hand(k)
            ghosts.add(now.copy().set_opacity(0.3))
            self.add(ghosts)
            self.play(Rotate(now, angle(1), about_point=dial_c), run_time=0.9)
            self.remove(now)
            self.add(now := step)
        self.upto(1, -0.4)
        self.play(FadeOut(VGroup(ghosts, now)), FadeIn(spin := hand(0)), run_time=0.4)
        spin.add_updater(lambda m: m.become(hand(math.floor(max(shown.get_value() - 1, 0)))))
        self.add(total, spin)
        self.play(shown.animate.set_value(K), run_time=max(self.left(2) - 1.6, 3), rate_func=linear)
        self.upto(2)
        self.play(Q.animate.set_value(0.5), run_time=3.4, rate_func=smooth)
        self.play(FlashAround(VGroup(q_head, value), color=RED), run_time=0.9)
        self.upto(3)
        for order, name, q0, q1, turn in ((3, "6 poles", 0.285, 1 / 3, "3"), (4, "8 poles", 0.215, 0.25, "4")):
            new = VGroup(label(name, 44), Tex(Rf"\text{{arrow turns by }} {turn} \times 2\pi Q", font_size=50, t2c={"Q": YELLOW}))
            new.arrange(DOWN, buff=0.2, aligned_edge=LEFT).to_corner(UL, buff=0.5)
            self.play(
                FadeOut(head, time_span=(0, 0.25)),
                FadeIn(new, time_span=(0.25, 0.5)),
                shown.animate.set_value(0),
                Q.animate.set_value(q0),
                run_time=0.5,
            )
            n["n"] = order
            self.play(shown.animate.set_value(K), run_time=0.8)
            self.play(Q.animate.set_value(q1), run_time=1.4)
            head = new
        rule = Tex(R"n\, Q = \text{whole number}", font_size=72, t2c={"Q": YELLOW}).to_edge(DOWN, buff=0.55)
        rule[0].set_color(TEAL)
        self.play(Write(rule), run_time=1.3)
        self.play(ShowCreation(SurroundingRectangle(rule, buff=0.2).set_stroke(RED, 3)), run_time=0.8)
        self.done(1.8)
        self.clear_all()


class E12_Triangle(ExtScene):
    """The beam near a third-order resonance, seen once every three laps.

    The motion follows the level lines of H = a r^2 - b (x^3 - 3 x p^2), where a grows with the distance
    of the tune from a third and b with the strength of the six-pole magnet.
    """

    B0 = 0.105

    def flow(self, pts, h):
        a, b = self.a.get_value(), self.b.get_value()

        def slope(q):
            x, p = q[:, 0], q[:, 1]
            return np.stack([2 * a * p + 6 * b * x * p, -2 * a * x + 3 * b * (x * x - p * p)], 1)

        k1 = slope(pts)
        k2 = slope(pts + 0.5 * h * k1)
        k3 = slope(pts + 0.5 * h * k2)
        return pts + h * (k1 + 2 * k2 + 2 * k3 + slope(pts + h * k3)) / 6

    def height(self, x, p):
        v = self.a.get_value() * (x * x + p * p) - self.b.get_value() * (x**3 - 3 * x * p * p)
        return self.lift.get_value() * 1.5 * np.tanh(v / 1.5)

    def lifted(self, pts, up=0.06):
        out = np.zeros((len(pts), 3))
        out[:, :2] = pts
        far = np.hypot(*pts.T) > 3.35
        out[:, 2] = self.height(*np.where(far[:, None], 0, pts).T) + up
        out[far] = AWAY
        return out

    def corner(self):
        return 2 * self.a.get_value() / (3 * self.b.get_value())

    def construct(self):
        self.a, self.b, self.lift = ValueTracker(0.95), ValueTracker(self.B0), ValueTracker(0)
        pace = ValueTracker(1.7)
        third, per_a = 1 / 3, 0.0667
        side = 2.35
        self.look(0, 0, 8.0, side * RIGHT)

        n = 1700
        first = disc(n, 0.82, 4)
        beam = {"pts": first.copy()}
        shade = blend(YELLOW, RED, np.hypot(*first.T) / 0.82)
        inner = Swarm(self.lifted(first), RED, 0.036, 0.05).tint(shade)

        def orbit(m, dt):
            pts = beam["pts"]
            live = np.hypot(*pts.T) < 3.5
            for _ in range(3):
                pts[live] = self.flow(pts[live], pace.get_value() * dt / 3)
                live &= np.hypot(*pts.T) < 3.5
            m.put(self.lifted(pts))

        inner.add_updater(orbit)

        def triangle(m):
            r = self.corner()
            pts = []
            for k in range(3):
                p0, p1 = (r * np.array([math.cos(q), math.sin(q)]) for q in (TAU * k / 3, TAU * (k + 1) / 3))
                pts.append(np.linspace(p0, p1, 25))
            pts = np.clip(np.concatenate(pts), -3.6, 3.6)
            m.set_points_as_corners(np.column_stack([pts, self.height(*pts.T) + 0.03]))

        fence = VMobject().set_stroke(YELLOW, 4).add_updater(triangle).apply_depth_test()

        axes = VGroup(Line(3.4 * LEFT, 3.4 * RIGHT), Line(3.4 * DOWN, 3.4 * UP)).set_stroke(DIM, 2)
        labs = VGroup(Tex("x", font_size=44).move_to([3.5, -0.35, 0]), Tex("x'", font_size=44).move_to([0.4, 3.35, 0]))
        head = formula("Q =", 68, Q=YELLOW).move_to([3.7, 2.7, 0])
        number = DecimalNumber(6.27, num_decimal_places=3, font_size=68).fix_in_frame()
        number.add_updater(lambda m: m.set_value(6 + third - per_a * self.a.get_value()).next_to(head, RIGHT, buff=0.22))
        six = pole_magnet(6, 0.8).fix_in_frame().move_to([4.7, 0.9, 0])

        self.say("r5")
        self.play(ShowCreation(axes), FadeIn(labs), run_time=0.9)
        self.add(inner)
        self.play(appear(inner), FadeIn(head), FadeIn(number), FadeIn(six), run_time=1.0)
        self.upto(1)
        self.play(self.a.animate.set_value(0.3), run_time=max(self.left(2) - 0.9, 3))
        self.add(fence)
        self.play(FadeIn(fence), run_time=0.6)
        self.upto(2)
        safe = caption("inside: safe", 42, YELLOW).move_to([4.7, -0.9, 0])
        self.play(FadeIn(safe), run_time=0.6)

        # Protons just outside. They follow an edge and then stream off along an arm.
        rng = np.random.default_rng(5)
        m = 420

        def outside(count):
            k, u = rng.integers(0, 3, count), rng.uniform(0.02, 0.98, count)
            r = self.corner()
            p0, p1 = (r * np.stack([np.cos(q), np.sin(q)], 1) for q in (TAU * k / 3, TAU * (k + 1) / 3))
            mid = 0.5 * (p0 + p1)
            return (
                p0 + u[:, None] * (p1 - p0) + mid / np.linalg.norm(mid, axis=1)[:, None] * rng.uniform(0.03, 0.16, count)[:, None]
            )

        lost = {"pts": outside(m)}
        for k in range(14):
            late = np.arange(m) % 14 > k
            lost["pts"][late] = self.flow(lost["pts"][late], 0.25)
        lost["pts"][~np.isfinite(lost["pts"]).all(1) | (np.abs(lost["pts"]).max(1) > 3.4)] = 50
        outer = Swarm(self.lifted(np.clip(lost["pts"], -9, 9)), BLUE, 0.045, 0.1)

        def stream(mob, dt):
            pts = lost["pts"]
            gone = ~(np.hypot(*pts.T) < 3.4)
            pts[gone] = outside(gone.sum())
            for _ in range(3):
                pts[:] = self.flow(pts, pace.get_value() * dt / 3)
            mob.put(self.lifted(np.clip(np.nan_to_num(pts, nan=9), -9, 9)))

        outer.add_updater(stream)
        away = caption("outside: no way back", 42, BLUE).move_to([4.7, -1.6, 0])
        self.add(outer)
        self.play(appear(outer), Write(away), run_time=0.9)
        self.done(1.2)

        # The same plane as a landscape
        self.say("r5b")
        g = np.linspace(-3.3, 3.3, 89)
        land = Terrain(g, g, self.height, low="#0f2e45", high=TEAL_D, z_range=(-0.7, 1.4), ribs=(13, 13))
        land.add_updater(lambda mob: mob.mould(self.height))
        theta = -20
        at = 1.9 * rotate_vector(RIGHT, theta * DEG) + 0.1 * OUT
        self.play(FadeOut(VGroup(axes, labs, safe, away, six)), run_time=0.5)
        self.add(land, inner, outer, fence)
        self.play(
            appear(land, time_span=(0, 1.2)),
            self.frame.animate.reorient(theta, 50, 0, at, 8.9),
            self.lift.animate.set_value(1),
            run_time=2.4,
        )
        passes = GlowDots(
            np.array([[*(self.corner() * rotate_vector(RIGHT, k * TAU / 3)[:2]), 0] for k in range(3)]), color=ORANGE, radius=0.5
        )
        passes.shift((4 * self.a.get_value() ** 3 / (27 * self.b.get_value() ** 2) + 0.1) * OUT)
        self.play(FadeIn(passes, rate_func=there_and_back), run_time=1.6)
        self.upto(1)
        self.play(vanish(outer), run_time=0.5)
        outer.clear_updaters()
        size = formula(
            R"\text{size} \propto {|Q - 6\tfrac{1}{3}| \over k_2}", 56, **{R"|Q - 6\tfrac{1}{3}|": TEAL_B, "k_2": ORANGE}
        )
        size.move_to([4.9, 1.0, 0])
        self.play(Write(size), run_time=1.2)
        for tracker, value in ((self.a, 0.225), (self.a, 0.3), (self.b, 0.135), (self.b, self.B0)):
            self.play(tracker.animate.set_value(value), run_time=1.5)
        self.done(1.2)

        # Slow extraction
        self.say("r6")
        self.play(FadeOut(size), self.a.animate.set_value(0.205), run_time=1.6)
        t = ValueTracker(0)
        a0 = self.a.get_value()
        history = [(0.0, 0.0)]
        gone0 = float(np.mean(~(np.hypot(*beam["pts"].T) < 3.3)))
        axes = Axes((0, 1, 1), (0, 1, 1), width=3.8, height=2.1, axis_config={"include_ticks": False, "stroke_color": GREY_A})
        axes.move_to([4.9, -1.7, 0])
        a_lab = label("beam delivered", 36, GREEN).next_to(axes.y_axis, UP, buff=0.15).align_to(axes, LEFT)
        t_lab = label("time", 32).next_to(axes.x_axis, DOWN, buff=0.15)
        curve = VMobject()

        def record(mob):
            if t.get_value() > history[-1][0]:
                share = np.mean(~(np.hypot(*beam["pts"].T) < 3.3))
                history.append((t.get_value(), (share - gone0) / (1 - gone0)))
            pts = [axes.c2p(*h) for h in history]
            mob.set_points_as_corners(pts if len(pts) > 1 else pts * 2).set_stroke(GREEN, 5)

        curve.add_updater(record)
        plot = VGroup(axes, a_lab, t_lab)
        VGroup(a_lab, t_lab).set_backstroke(BLACK, 6)
        for part in (plot, curve):
            part.fix_in_frame()
        self.play(FadeIn(plot), pace.animate.set_value(5), run_time=0.7)
        self.add(curve)
        # The area of the triangle goes with the square of a, so this shrinks it at a steady rate
        self.play(
            UpdateFromAlphaFunc(self.a, lambda mob, s: mob.set_value(a0 * math.sqrt(1 - 0.975 * s))),
            t.animate.set_value(1),
            run_time=max(self.left() + 0.6, 6),
            rate_func=linear,
        )
        self.done(1.2)
        for mob in (inner, land, fence, curve):
            mob.clear_updaters()
        self.fade_flat()


class E13_TuneMap(ExtScene):
    def construct(self):
        self.pendulums()
        self.web()
        self.smear()
        self.formula()
        self.four_rings()

    def pendulums(self):
        """Two equal pendulums joined by a weak spring trade their motion back and forth."""
        self.look(-14, 80, 7.2, 0.2 * IN)
        length, top = 2.7, 1.7
        pivots = [np.array([x, 0, top]) for x in (-1.6, 1.6)]
        q, v = np.array([0.5, 0.0]), np.zeros(2)
        w2, k = 4.3**2, 3.6
        bar = Prism(5.4, 0.35, 0.16, color=GREY_D, shading=SOFT).move_to([0, 0, top + 0.08])
        rods = VGroup(*(VMobject().set_stroke(GREY_A, 4) for _ in range(2)))
        bobs = Group(Ball(0.26, RED), Ball(0.26, BLUE))
        spring = VMobject()

        def swing(m, dt):
            for _ in range(10):
                h = dt / 10
                v[:] += h * (-w2 * q + k * (q[::-1] - q))
                q[:] += h * v
            ends = [p + length * np.array([math.sin(a), 0, -math.cos(a)]) for p, a in zip(pivots, q)]
            for rod, bob, p, e in zip(rods, m, pivots, ends):
                rod.set_points_as_corners([p, e])
                bob.put(e)
            a, b = (interpolate(p, e, 0.62) for p, e in zip(pivots, ends))
            u = np.linspace(0, 1, 60)
            coil = a + u[:, None] * (b - a)
            coil[:, 2] += 0.1 * np.sin(TAU * 11 * u) * (u > 0.06) * (u < 0.94)
            spring.set_points_as_corners(coil).set_stroke(YELLOW, 3)

        names = VGroup(
            caption("horizontal", 46, RED).move_to([-2.0, -3.0, 0]), caption("vertical", 46, BLUE).move_to([2.0, -3.0, 0])
        )
        tunes = VGroup(formula("Q_x", 60, RED).move_to([-2.0, 3.2, 0]), formula("Q_y", 60, BLUE).move_to([2.0, 3.2, 0]))
        self.say("r7")
        bobs.add_updater(swing)
        self.play(FadeIn(bar), FadeIn(rods), appear(bobs), FadeIn(tunes), FadeIn(names), run_time=1.0)
        self.upto(0, 5.0)
        self.add(spring)
        self.play(FadeIn(spring), run_time=0.6)
        self.upto(1, -0.55)
        bobs.clear_updaters()
        self.fade_flat()

    def web(self):
        tm = TuneMap(2.6 * LEFT, 6.4)
        qx, qy = tm.quiet_spot()
        xl = Tex("Q_x", font_size=52).set_color(RED).next_to(tm.box, DOWN, buff=0.15)
        yl = Tex("Q_y", font_size=52).set_color(BLUE).next_to(tm.box, LEFT, buff=0.2)
        eq = Tex(R"m\, Q_x + n\, Q_y = p", font_size=66, t2c={"Q_x": RED, "Q_y": BLUE}).move_to([4.0, 2.6, 0])
        whole = Tex(R"m, n, p \in \mathbb{Z}", font_size=46).set_color(GREY_A).next_to(eq, DOWN, buff=0.3)
        self.play(Write(eq), ShowCreation(tm.box), FadeIn(xl), FadeIn(yl), run_time=1.6)
        self.play(FadeIn(whole), run_time=0.7)
        self.play(ShowCreation(tm.lines[:6], lag_ratio=0.3), run_time=max(self.left(2) - 0.2, 1.5))
        self.upto(2)
        key = VGroup(
            *(label(t, 38, c) for t, c in (("whole numbers", RED), ("halves", ORANGE), ("thirds", YELLOW), ("quarters", GREY_B)))
        )
        key.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([4.0, -0.2, 0])
        self.play(ShowCreation(tm.lines[6:], lag_ratio=0.12), FadeIn(key, lag_ratio=0.3), run_time=2.0)
        dot = Group(
            GlowDot(tm.to_point(qx, qy), color=GREEN, radius=0.5), Dot(tm.to_point(qx, qy), radius=0.08).set_fill(WHITE, 1)
        )
        here = label("run here", 44, GREEN).next_to(key, DOWN, buff=0.6, aligned_edge=LEFT)
        self.play(FadeIn(dot, scale=3), Write(here), run_time=1)
        self.done(1.3)
        self.tm, self.dot, self.side, self.q0 = tm, dot, VGroup(eq, whole, key, here), (qx, qy)

    def smear(self):
        self.say("u1")
        c = 4.3 * RIGHT + 0.3 * DOWN
        rng = np.random.default_rng(3)
        n = 1300
        pts = rng.normal(0, 0.6, (n, 3))
        pts = pts[np.linalg.norm(pts, axis=1) < 1.75]
        puff = ValueTracker(0)
        bunch = Swarm(pts + c, RED, 0.05, 0.08)
        bunch.add_updater(lambda m: m.put(pts * (1 + 0.16 * puff.get_value()) + c))
        arrows = VGroup(
            *(
                Arrow(c + 1.35 * d, c + 2.25 * d, buff=0, thickness=4).set_color(YELLOW)
                for d in (rotate_vector(RIGHT, k * PI / 4) for k in range(8))
            )
        )
        self.add(bunch)
        self.play(FadeOut(self.side, time_span=(0, 0.5)), appear(bunch, time_span=(0.5, 1.1)), run_time=1.1)
        self.upto(0, 4.4)
        self.play(LaggedStartMap(GrowArrow, arrows, lag_ratio=0.1), puff.animate.set_value(1), run_time=1.3)
        self.upto(1)
        push = label("repulsion fights the lenses", 38, YELLOW).move_to([4.3, 3.2, 0])
        self.play(Write(push), run_time=1)
        # The shift falls with the size of a proton's own wiggle, so the ones near the middle move the most
        n = 2400
        ax, ay = rng.rayleigh(1, n), rng.rayleigh(1, n)
        dx, dy = -1 / (1 + 0.28 * ax**2 + 0.14 * ay**2), -1 / (1 + 0.14 * ax**2 + 0.28 * ay**2)
        strength = ValueTracker(0)
        tm, (qx, qy) = self.tm, self.q0
        smear = GlowDots(np.zeros((n, 3)), color=GREEN, radius=0.07)
        smear.add_updater(
            lambda m: m.set_points(
                on_plane(np.stack([dx, dy], 1) * strength.get_value() * tm.size / (tm.hi - tm.lo), tm.to_point(qx, qy))
            )
        )
        self.upto(1, 5.6)
        middle = (
            VGroup(label("middle: most", 38, GREEN), label("edge: least", 38, GREEN))
            .arrange(RIGHT, buff=0.6)
            .move_to([4.3, -3.2, 0])
        )
        self.add(smear)
        self.play(strength.animate.set_value(0.05), FadeIn(middle[0]), run_time=1.8)
        self.play(FadeIn(middle[1]), run_time=0.8)
        self.upto(2)
        self.play(strength.animate.set_value(0.11), run_time=1.0)
        self.upto(2, 2.2)
        self.play(strength.animate.set_value(0.24), smear.animate.set_color(RED), run_time=max(self.left() - 0.6, 1.5))
        self.done(1.3)
        self.clear_all()

    def formula(self):
        self.say("u2")
        eq = Tex(
            R"\Delta Q = -{r_0\, N \over 2\pi\, \varepsilon \left({v \over c}\right)^2 \gamma^3}",
            font_size=110,
            t2c={"Q": YELLOW, "N": RED, R"\varepsilon": ORANGE, "v": V_COLOR, R"\gamma": P_COLOR},
        ).move_to(0.4 * UP)
        self.play(Write(eq), run_time=2.2)

        def note(target, text, color, side):
            words = label(text, 42, color)
            words.next_to(target, side, buff=0.75)
            line = Line(words.get_edge_center(-side), target.get_edge_center(side), buff=0.12).set_stroke(color, 2)
            return VGroup(words, line)

        n1 = note(eq["N"][0], "more protons: worse", RED, UP)
        n2 = note(eq[R"\varepsilon"][0], "wider beam: better", ORANGE, DOWN)
        self.upto(0, 4.9)
        self.play(FadeIn(n1), Indicate(eq["N"][0], color=RED, scale_factor=1.3), run_time=1.0)
        self.upto(0, 7.0)
        self.play(FadeIn(n2), Indicate(eq[R"\varepsilon"][0], color=ORANGE, scale_factor=1.3), run_time=1.0)
        self.upto(1)
        low = eq[R"\left({v \over c}\right)^2 \gamma^3"][0]
        box = SurroundingRectangle(low, buff=0.12).set_stroke(P_COLOR, 4)
        fast = label("fades as the beam speeds up", 42, P_COLOR).next_to(box, DOWN, buff=0.5).to_edge(RIGHT, buff=0.6)
        self.upto(1, 1.2)
        self.play(ShowCreation(box), FadeOut(n2), run_time=0.9)
        self.upto(1, 4.9)
        self.play(Write(fast), run_time=1.0)
        self.upto(2, 0.1)
        self.clear_all(0.45)

        # Two charges side by side
        self.look(-20, 74, 8.4, 0.9 * RIGHT)
        b = ValueTracker(0.05)
        t = self.clock()
        y = 1.4
        pair = Group(Ball(0.3), Ball(0.3))
        for ball, s in zip(pair, (1, -1)):
            ball.put([-2.2, 0, s * y])
        streaks = VGroup(*(Line(ORIGIN, RIGHT) for _ in range(26))).set_stroke(GREY_B, 2, 0.5)
        where = np.random.default_rng(2).uniform(-1, 1, (26, 3)) * [6.5, 2.4, 2.4]

        def rush(m):
            for line, p in zip(m, where):
                x = (p[0] - 5.5 * b.get_value() * t.get_value() + 6.5) % 13 - 6.5
                line.set_points_as_corners([[x, p[1], p[2]], [x + 1.3 * b.get_value(), p[1], p[2]]])

        streaks.add_updater(rush)

        def forces(dx, sign, size, color):
            def build():
                return VGroup(
                    *(
                        face_out(
                            np.array([-2.2 + dx, 0, s * (y + 0.36 if sign > 0 else y - 0.3)]), s * sign * max(size(), 0.04), color
                        )
                        for s in (1, -1)
                    )
                )

            return always_redraw(build)

        def face_out(p, d, color):
            return Arrow(ORIGIN, d * UP, buff=0, thickness=6).set_color(color).rotate(PI / 2, RIGHT, about_point=ORIGIN).shift(p)

        grown = ValueTracker(0)
        electric = forces(0.0, 1, grown.get_value, YELLOW)
        magnetic = forces(0.0, -1, lambda: b.get_value() ** 2, BLUE)
        words = VGroup(
            caption("electric: apart", 40, YELLOW).move_to([-5.2, 2.6, 0]),
            caption("magnetic: together", 40, BLUE).move_to([-5.2, 0.2, 0]),
        )
        net = formula(R"F = F_{\mathrm{el}} \left(1 - {v^2 \over c^2}\right)", 62, v=V_COLOR).move_to([4.0, 1.2, 0])
        speed = formula(R"v = ", 60, v=V_COLOR).move_to([3.2, -0.6, 0])
        value = DecimalNumber(0.05, num_decimal_places=2, font_size=60).fix_in_frame()
        value.add_updater(lambda m: m.set_value(b.get_value()).next_to(speed, RIGHT, buff=0.2))
        unit = formula("c", 60).add_updater(lambda m: m.next_to(value, RIGHT, buff=0.1))
        self.add(streaks, pair)
        self.add(electric)
        self.play(appear(*pair), grown.animate.set_value(1), FadeIn(words[0]), FadeIn(streaks), run_time=0.8)
        self.play(FadeIn(magnetic), FadeIn(words[1]), FadeIn(net), FadeIn(speed), FadeIn(value), FadeIn(unit), run_time=0.8)
        self.play(b.animate.set_value(0.99), run_time=max(self.left() + 0.4, 3))
        self.done(1.3)
        self.fade_flat()

    def four_rings(self):
        self.look(-15, 72, 7.4, 0.9 * OUT)
        self.say("u3")
        t = self.clock()
        rng = np.random.default_rng(1)
        R, per = 3.0, 90
        rings, beams = VGroup(), Group()
        blob = rng.normal(0, 1, (4 * per, 3)) * [0.1, 0.07, 0.07]
        lead = np.repeat(np.arange(4), per) * TAU / 4

        def circulate(z):
            def update(m):
                a = lead + blob[:, 0] + 1.7 * t.get_value()
                r = R + blob[:, 1]
                m.put(np.stack([r * np.cos(a), r * np.sin(a), z + blob[:, 2]], 1))

            return update

        for k in range(4):
            z = 0.62 * k
            rings.add(Circle(radius=R).shift(z * OUT).set_stroke(TEAL, 5).apply_depth_test())
            beams.add(Swarm(np.zeros((4 * per, 3)), RED, 0.05, 0.15).add_updater(circulate(z)))
        self.frame.add_ambient_rotation(4 * DEG)
        self.add(beams[0])
        self.play(FadeIn(rings[0]), appear(beams[0]), run_time=0.9)
        self.upto(0, 4.6)
        self.add(*beams[1:])
        self.play(LaggedStart(*(FadeIn(r, shift=0.4 * OUT) for r in rings[1:]), lag_ratio=0.5), appear(*beams[1:]), run_time=1.8)
        four = formula(R"4 \text{ rings, } \tfrac{1}{4} \text{ of the beam each}", 54).to_edge(UP, buff=0.5)
        self.play(Write(four), run_time=1)
        self.upto(1)
        old, new = formula(R"50\ \text{MeV}", 60, GREY_A), formula(R"160\ \text{MeV}", 60, YELLOW)
        arrow = formula(R"\rightarrow", 60)
        twice = formula(R"\Rightarrow~2 \times \text{ the protons}", 60, RED)
        VGroup(old, arrow, new, twice).arrange(RIGHT, buff=0.35).to_edge(DOWN, buff=0.45).fix_in_frame()
        self.upto(1, 1.0)
        self.play(FadeIn(old), run_time=0.6)
        self.play(FadeIn(arrow), FadeIn(new, 0.3 * RIGHT), run_time=0.8)
        self.upto(1, 5.6)
        self.play(FadeIn(twice, 0.3 * RIGHT), run_time=0.9)
        self.done(1.4)
        self.fade_flat()
