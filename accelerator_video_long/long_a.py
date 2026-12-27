"""Part 1: the journey, the source, the linac and why its bunches hold together."""
from kit import *
from scenes_a import S01_Hook, S02_Push, S03_Linac


class L01_Hook(S01_Hook, JourneyScene):
    def construct(self):
        super().construct()
        self.journey()

    def journey(self):
        cx = Complex()
        frame = self.frame
        start, end = cx.view(-1), cx.view(3, 1.25)
        frame.set_height(start[1]).move_to(start[0])
        bottle = VGroup(RoundedRectangle(0.12, 0.28, corner_radius=0.04), Rectangle(0.045, 0.05))
        bottle[1].next_to(bottle[0], UP, buff=0)
        bottle.set_fill(RED_E, 1).set_stroke(WHITE, 1).next_to(cx.linac, LEFT, buff=0.04)
        names = ("hydrogen", "linac", "Booster", "PS", "SPS", "LHC")
        colors = (RED, YELLOW, *RING_COLORS)
        rows = VGroup(*(label(t, 46, c) for t, c in zip(names, colors)))
        rows.arrange(DOWN, buff=0.38, aligned_edge=LEFT).to_edge(LEFT, buff=0.6).fix_in_frame()
        rows.set_backstroke(BLACK, 8)

        self.say("i1")
        self.play(FadeIn(bottle), FadeIn(rows[0]), run_time=1)
        self.upto(1)
        T = self.left(2) - 0.4
        end = (end[0] + 0.2 * end[1] * LEFT, end[1])
        # Each ring fades in as the camera's height reaches it
        spans = []
        for r in cx.rings:
            t = math.log(max(1.1 * r.get_height(), start[1]) / start[1]) / math.log(end[1] / start[1])
            spans.append(clip(0.12 + 0.72 * t, 0.12, 0.85) * T)
        self.zoom(start, end, T,
                  ShowCreation(cx.linac, time_span=(0, 0.9)), FadeIn(rows[1], time_span=(0.2, 0.9)),
                  *(FadeIn(r, time_span=(t, t + 0.6)) for r, t in zip(cx.rings, spans)),
                  *(FadeIn(row, time_span=(t, t + 0.6)) for row, t in zip(rows[2:], spans)))
        self.upto(2)
        troubles = VGroup(*(label(t, 34, GREY_A) for t in (
            "", "stragglers", "resonances", "transition", "instabilities", "sheer energy")))
        for t, row in zip(troubles[1:], rows[1:]):
            t.next_to(row, RIGHT, buff=0.4)
        troubles.fix_in_frame().set_backstroke(BLACK, 10)
        self.play(LaggedStartMap(FadeIn, VGroup(*troubles[1:]), shift=0.2 * RIGHT, lag_ratio=0.6), run_time=3.2)
        self.done(0.5)
        self.clear_all()
        frame.to_default_state()


class L02_Source(NarratedScene):
    def construct(self):
        self.atom_shift = ValueTracker(0)
        rng = np.random.default_rng(3)
        bottle = VGroup(RoundedRectangle(1.0, 2.5, corner_radius=0.35), Rectangle(0.35, 0.35))
        bottle[1].next_to(bottle[0], UP, buff=0)
        bottle.set_fill(RED_E, 1).set_stroke(WHITE, 2).move_to(5.7 * LEFT + 0.6 * DOWN)
        h2 = Tex(R"\text{H}_2", font_size=54).move_to(bottle[0])
        x0, x1, h = -3.3, 1.2, 1.5
        hole = 0.28
        walls = polyline([[x0, 0.95, 0], [x0, h, 0], [x1, h, 0], [x1, hole, 0]], GREY_A, 5)
        walls2 = polyline([[x0, 0.65, 0], [x0, -h, 0], [x1, -h, 0], [x1, -hole, 0]], GREY_A, 5)
        top = bottle[1].get_top()
        pipe = VGroup(*(polyline([top + s * 0.12 * RIGHT, [top[0] + s * 0.12, 1.9 - s * 0.15, 0],
                                  [-3.9 - s * 0.12, 1.9 - s * 0.15, 0], [-3.9 - s * 0.12, 0.8 - s * 0.15, 0],
                                  [x0, 0.8 - s * 0.15, 0]], GREY_B, 3) for s in (1, -1)))
        n = 150
        pos = np.stack([rng.uniform(x0 + 0.15, x1 - 0.15, n), rng.uniform(-h + 0.15, h - 0.15, n)], 1)
        vel = rng.normal(0, 0.9, (n, 2))
        split = ValueTracker(0)
        out = {"on": False}
        # Pairs of dots: whole molecules first, then a loose proton and electron each
        side = rng.uniform(0, TAU, n)
        gas = GlowDots(np.zeros((2 * n, 3)), radius=0.11)
        rgba = np.ones((2 * n, 4))
        epos, evel = pos.copy(), rng.normal(0, 1.8, (n, 2))
        escaped = np.zeros(n, bool)

        def step(m, dt):
            s = split.get_value()
            for p, v in ((pos, vel), (epos, evel)):
                p += v * dt * (0.6 + s)
                inside = ~escaped if p is pos else np.ones(n, bool)
                for d, (a, b) in enumerate(((x0 + 0.1, x1 - 0.1), (-h + 0.1, h - 0.1))):
                    hit = inside & ((p[:, d] < a) | (p[:, d] > b))
                    v[hit, d] *= -1
                    p[inside, d] = np.clip(p[inside, d], a, b)
            if s < 1:
                epos[:] = pos + (0.06 + 0.4 * s) * np.stack([np.cos(side), np.sin(side)], 1)
            if out["on"]:
                near = (~escaped) & (pos[:, 0] > x1 - 1.2) & (abs(pos[:, 1]) < 0.7) & (rng.uniform(size=n) < 6 * dt)
                pos[near, 0] = x1
                pos[near, 1] = rng.uniform(-0.1, 0.1, near.sum())
                vel[near] = [2.0, 0]
                escaped[near] = True
                vel[escaped, 0] += 5 * dt
                gone = escaped & (pos[:, 0] > 7.6)
                pos[gone] = np.stack([rng.uniform(x0 + 0.2, x0 + 0.8, gone.sum()), rng.uniform(-1, 1, gone.sum())], 1)
                vel[gone] = rng.normal(0, 0.9, (gone.sum(), 2)) + [0.5, 0]
                escaped[gone] = False
            m.set_points(np.concatenate([on_plane(pos), on_plane(epos)]))
            rgba[:n, :3] = interpolate(np.ones(3), color_to_rgb(RED), s)
            rgba[n:, :3] = interpolate(np.ones(3), color_to_rgb(BLUE), s)
            m.set_rgba_array(rgba)
        gas.add_updater(step)

        self.say("a1")
        self.play(FadeIn(bottle, 0.3 * UP), Write(h2), run_time=1.2)
        self.play(ShowCreation(pipe, lag_ratio=0), ShowCreation(walls), ShowCreation(walls2), run_time=0.9)
        self.add(gas)
        self.upto(1)
        plasma = label("plasma", 48).move_to([(x0 + x1) / 2, h + 0.4, 0])
        self.play(split.animate.set_value(1), Write(plasma), run_time=1.6)
        self.wait(1.6)
        plate = VGroup(*(Rectangle(0.16, 1.3).move_to([2.6, s * 1.0, 0]) for s in (1, -1)))
        plate.set_fill(BLUE, 0.8).set_stroke(WHITE, 1)
        volts = label("high voltage", 38, E_COLOR).next_to(plate, UP, buff=0.2)
        self.play(FadeIn(plate), Write(volts), run_time=0.9)
        out["on"] = True
        self.done(0.8)
        self.clear_all()

        # H minus
        self.say("a2")
        core = get_proton(0.42)
        t = ValueTracker(0)
        t.add_updater(lambda m, dt: m.increment_value(dt))
        electrons = Group()
        orbits = VGroup()
        for k, (a, b, tilt, w) in enumerate(((2.0, 0.75, 0.5, 2.6), (2.0, 0.75, -0.5, -2.1))):
            orbits.add(Ellipse(width=2 * a, height=2 * b).rotate(tilt).set_stroke(BLUE, 1.5, 0.5))
            e = get_proton(0.13, BLUE)
            e[2].remove(e[2][1])  # leave only the minus sign
            e.add_updater(self.orbiting(a, b, tilt, w, k, t))
            electrons.add(e)
        core.add_updater(lambda m: m.move_to(self.atom_c()))
        orbits.add_updater(lambda m: m.move_to(self.atom_c()))
        self.add(t)
        self.play(FadeIn(core), run_time=0.7)
        self.wait(1.6)
        self.play(FadeIn(electrons), FadeIn(orbits), run_time=0.8)
        name = Tex(R"\text{H}^{-}", font_size=110).move_to(3.2 * RIGHT + 0.7 * UP)
        tally = Tex(R"+1 - 2 = -1", font_size=60, t2c={"+1": RED, "2": BLUE}).next_to(name, DOWN, buff=0.5)
        self.play(self.atom_shift.animate.set_value(-2.6), Write(name), run_time=1.2)
        self.play(FadeIn(tally, 0.2 * UP), run_time=0.8)
        self.upto(1)
        later = label("useful later", 46, YELLOW).next_to(tally, DOWN, buff=0.6)
        self.play(Write(later), run_time=1)
        self.upto(None, -1.6)
        self.play(FadeOut(electrons), FadeOut(orbits), FadeOut(VGroup(name, tally, later)), run_time=0.8)
        self.done(0.2)
        self.clear_all()

    def atom_c(self):
        return self.atom_shift.get_value() * RIGHT

    def orbiting(self, a, b, tilt, w, k, t):
        def update(m):
            u = w * t.get_value() + k
            # Place each part by itself: a fade can leave them out of step, which would shift the group for good
            for part in m:
                part.move_to(self.atom_c() + rotate_vector(np.array([a * math.cos(u), b * math.sin(u), 0]), tilt))
        return update


class L03_Push(S02_Push):
    pass


class L04_Linac(S03_Linac):
    pass


class L05_Stability(NarratedScene):
    """Below transition: phase stability on the rising side of the wave."""

    def construct(self):
        self.ragged()
        self.ride()

    def ragged(self):
        rng = np.random.default_rng(6)
        n = 1600
        pts = np.stack([rng.normal(0, 0.9, n), rng.normal(0, 0.34, n)], 1)
        spread = ValueTracker(1)
        cloud = GlowDots(on_plane(pts), color=RED, radius=0.08)
        cloud.add_updater(lambda m: m.set_points(on_plane(pts * [spread.get_value(), 1])))
        self.say("k1")
        self.play(FadeIn(cloud), run_time=1)
        count = Tex(R"\sim 10^{11} \text{ protons}", font_size=54).to_edge(DOWN, buff=1.2)
        self.wait(1.2)
        self.play(Write(count), run_time=1)
        self.upto(1)
        late = label("late", 48, BLUE).move_to(3.6 * LEFT + 1.3 * UP)
        early = label("early", 48, YELLOW).move_to(3.6 * RIGHT + 1.3 * UP)
        go = Arrow(1 * LEFT, 1 * RIGHT).set_color(GREY_A).move_to(1.6 * UP)
        self.play(FadeOut(count), FadeIn(early), FadeIn(go), spread.animate.set_value(1.7), run_time=1)
        self.play(FadeIn(late), run_time=0.8)
        self.play(spread.animate.set_value(7), run_time=max(self.left() - 0.2, 1), rate_func=rush_into)
        self.done(0.1)
        self.clear_all()

    def ride(self):
        axes = Axes((0, TAU, PI), (-1.3, 1.3, 1), width=11, height=4.6,
                    axis_config={"include_ticks": False, "stroke_color": GREY_A}).shift(0.1 * DOWN)
        wave = axes.get_graph(np.sin).set_stroke(E_COLOR, 4)
        x_lab = label("arrival time", 36).next_to(axes.x_axis.get_right(), UP, buff=0.2).shift(0.9 * LEFT)
        y_lab = label("push", 36, E_COLOR).next_to(axes.y_axis, UP, buff=0.12)

        def marker(phi, color, text=None, side=UP):
            p = axes.c2p(phi, math.sin(phi))
            out = Group(Line(axes.c2p(phi, 0), p).set_stroke(color, 4), GlowDot(p, color=color, radius=0.4),
                        Dot(p, radius=0.07).set_fill(color, 1).set_stroke(width=0))
            if text:
                out.add(label(text, 36, color).next_to(p, side, buff=0.2))
            return out
        rng = np.random.default_rng(2)
        n = 260
        state = {"x": rng.normal(0, 0.13, n), "d": rng.normal(0, 0.05, n), "phi_s": PI / 2, "speed": 0.0}
        dots = GlowDots(np.zeros((n, 3)), color=RED, radius=0.12)

        def step(m, dt):
            h = state["speed"] * dt / 2
            for _ in range(2):
                state["d"] += h * (np.sin(state["phi_s"] + state["x"]) - math.sin(state["phi_s"]))
                state["x"] -= h * state["d"]  # below transition: more energy, earlier next time
            phi = np.clip(state["phi_s"] + state["x"], 0, TAU)
            m.set_points(np.array([axes.c2p(a, math.sin(a)) for a in phi]))
        dots.add_updater(step)

        self.say("k2")
        self.play(ShowCreation(axes), FadeIn(x_lab), FadeIn(y_lab), run_time=1)
        self.play(ShowCreation(wave), run_time=1.2)
        self.wait(1.6)
        lead = marker(PI / 2, WHITE, "ideal")
        self.play(FadeIn(lead), run_time=0.8)
        self.upto(1)
        pair = Group(marker(PI / 2 - 0.55, YELLOW, "early", UL), marker(PI / 2 + 0.55, BLUE, "late", UR))
        level = DashedLine(axes.c2p(PI / 2 - 1.1, 1), axes.c2p(PI / 2 + 1.1, 1)).set_stroke(WHITE, 1.5)
        self.play(FadeIn(pair), ShowCreation(level), run_time=1)
        self.wait(1.6)
        self.add(dots)
        self.play(FadeOut(pair), FadeOut(level), FadeIn(dots), run_time=0.6)
        state["speed"] = 2.4
        self.done(0.6)

        self.say("k3")
        dots.suspend_updating()
        phi_s = 40 * DEG
        lead2 = marker(phi_s, WHITE)
        self.play(FadeOut(dots), Transform(lead[:3], lead2), FadeOut(lead[3]), run_time=1.0)
        self.upto(1)
        late = marker(phi_s + 0.5, BLUE, "late", UL)
        more = label("bigger push: catches up", 40, BLUE).move_to(axes.c2p(4.3, 0.85))
        arr1 = CurvedArrow(axes.c2p(phi_s + 0.62, 0.86), axes.c2p(phi_s + 0.12, 0.56), angle=-1.6).set_color(GREEN)
        self.play(FadeIn(late), run_time=0.7)
        self.play(Write(more), run_time=1)
        self.play(ShowCreation(arr1), run_time=0.7)
        self.upto(2)
        early = marker(phi_s - 0.45, YELLOW, "early", UL)
        less = label("smaller push: drops back", 40, YELLOW).next_to(more, DOWN, buff=0.3, aligned_edge=LEFT)
        self.play(FadeIn(early), Write(less), FadeOut(arr1), run_time=1)
        self.done(0.4)

        self.say("k4")
        state.update(phi_s=phi_s, x=rng.normal(0, 0.24, n), d=rng.normal(0, 0.18, n), speed=2.4)
        self.play(FadeOut(Group(late, early, more, less)), run_time=0.5)
        dots.resume_updating()
        self.remove(lead)
        self.add(dots, *lead[:3])
        self.play(FadeIn(dots), run_time=0.5)
        name = label("phase stability", 60, YELLOW).move_to(axes.c2p(4.4, 1.2))
        self.upto(0, 2.8)
        self.play(Write(name), run_time=1)
        self.upto(1)
        rule = label(R"more energy $\Rightarrow$ arrives sooner", 46)
        rule.next_to(name, DOWN, buff=0.35)
        self.play(Write(rule), run_time=1.4)
        self.upto(None, -4.2)
        self.play(FlashAround(rule, color=RED), rule.animate.set_color(RED), run_time=1.6)
        self.done(0.5)
        self.clear_all()
