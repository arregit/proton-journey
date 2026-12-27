"""Part 6, second half: chromaticity and its cure, and other ways to keep a crowded beam calm."""

from kit3d import *


class E25_Chromaticity(ExtScene):
    def construct(self):
        self.lens()
        self.six_poles()

    def lens(self):
        xl, y0, near, far = -3.4, -0.25, 0.5, 3.6
        axis = Line([-7.2, y0, 0], [7.2, y0, 0]).set_stroke(GREY_C, 1.5)
        lens = get_lens(4.0, True, 0.55).move_to([xl, y0, 0])

        def rays(focus, color, size, end=5.6):
            return VGroup(
                *(
                    polyline([[-7.2, y0 + h, 0], [xl, y0 + h, 0], [end, y0 + h - h * (end - xl) / (focus - xl), 0]], color, 4)
                    for h in (size, -size)
                )
            )

        blue, red = rays(near, BLUE, 1.55), rays(far, RED, 1.47)
        self.say("y5")
        eq = formula(
            R"{\Delta Q \over Q} = \xi\, {\Delta p \over p}", 64, **{R"\xi": YELLOW, "Q": RED, R"\Delta p": ORANGE}
        ).move_to([-3.4, 3.05, 0])
        name = label("chromaticity", 50, YELLOW).move_to([1.6, 3.05, 0])
        to = Arrow(name.get_left(), eq.get_right(), buff=0.25, thickness=4).set_color(YELLOW)
        self.play(FadeIn(eq), run_time=0.7)
        self.play(Write(name), GrowArrow(to), run_time=0.9)
        self.upto(0, 3.6)
        glass = label("glass: colours", 42).move_to([5.2, -3.4, 0])
        self.play(ShowCreation(axis), FadeIn(lens), FadeIn(glass), run_time=0.8)
        self.play(ShowCreation(blue), ShowCreation(red), run_time=1.6, rate_func=linear)
        self.upto(0, 8.3)
        magnet = label("magnet: momenta", 42).move_to(glass, RIGHT)
        drops = VGroup(*(DashedLine([x, y0, 0], [x, -2.35, 0]).set_stroke(GREY_B, 2) for x in (near, far)))
        lo, hi = label("low $p$", 42, BLUE).move_to([near, -2.7, 0]), label("high $p$", 42, RED).move_to([far, -2.7, 0])
        self.play(FadeTransform(glass, magnet), FadeIn(lo), FadeIn(hi), FadeIn(drops), run_time=0.9)
        strength = formula(R"{\Delta k \over k} = -{\Delta p \over p}", 56, **{"k": BLUE, R"\Delta p": ORANGE}).move_to(
            [xl, -3.2, 0]
        )
        self.play(FadeIn(strength, shift=0.2 * DOWN), run_time=0.8)
        self.upto(0, 12.6)
        sign = formula(R"\xi < 0", 72, **{R"\xi": YELLOW}).move_to([5.4, 3.05, 0])
        self.play(Write(sign), run_time=0.8)
        self.upto(0, 14.6)
        wrong = label("above transition: wrong sign", 40, RED).next_to(sign, DOWN, buff=0.3).to_edge(RIGHT, buff=0.35)
        self.play(FadeIn(wrong), run_time=0.8)
        self.upto(1)
        want = label("stronger for more momentum", 46, YELLOW).move_to([3.2, 3.05, 0])
        self.play(
            FadeOut(VGroup(name, to, sign, wrong, strength), time_span=(0, 0.4)), FadeIn(want, time_span=(0.4, 0.9)), run_time=0.9
        )
        self.play(Transform(red, rays(near, RED, 1.47)), hi.animate.move_to([near, -3.25, 0]), FadeOut(drops[1]), run_time=1.5)
        self.upto(1, 3.9)
        self.fade_flat(0.45)

    def six_poles(self):
        """The magnet with six poles, on a beam that is spread sideways by momentum."""
        self.look(-42, 68, 8.2)
        six = multipole(6, 1.7, 1.2, 2.9, flip=True)  # the field on the middle plane then points up
        rng = np.random.default_rng(7)
        n, long = 1500, 11.0
        t = self.clock()
        p = np.clip(rng.normal(0, 0.5, n), -1.15, 1.15)  # momentum error, which dispersion turns into a sideways shift
        x0, y, z = rng.uniform(0, long, n), 1.05 * p + rng.normal(0, 0.05, n), rng.normal(0, 0.075, n)
        beam = Swarm(np.zeros((n, 3)), RED, 0.04, 0.09).tint(blend(BLUE, RED, (p + 1) / 2))
        beam.add_updater(lambda m: m.put(np.stack([(x0 + 2.2 * t.get_value()) % long - long / 2, y, z], 1)))
        self.add(six)
        self.play(FadeIn(six), run_time=0.8)
        self.frame.add_ambient_rotation(4 * DEG)
        self.add(beam)
        self.play(appear(beam), run_time=0.7)
        self.upto(1, 6.8)
        poles = caption("six poles", 52).move_to([4.9, 2.9, 0])
        self.play(Write(poles), run_time=0.8)
        self.upto(2, -0.3)

        # Look along the beam. The field on the middle plane is C x^2, upwards on both sides
        self.frame.clear_updaters()
        beam.clear_updaters()
        self.play(self.frame.animate.reorient(90, 90, 0, [0, 2.6, -0.35], 8.6), FadeOut(poles), vanish(beam), run_time=1.5)
        few = 1100
        slab = Swarm(np.stack([rng.uniform(-0.8, 0.8, few), 1.05 * p[:few] + 0.03 * z[:few], z[:few]], 1), RED, 0.04, 0.09)
        slab.tint(blend(BLUE, RED, (p[:few] + 1) / 2))
        self.add(slab)
        spots = np.array([-1.3, -1.05, -0.8, -0.5, 0.5, 0.8, 1.05, 1.3])
        field = Arrows(len(spots), B_COLOR, 6, 0.22, self.frame)
        up = ValueTracker(0)
        field.add_updater(lambda m: m.put([[1.2, s, 0] for s in spots], [[1.2, s, up.get_value() * 0.75 * s * s] for s in spots]))
        kw = {"C": GREY_A, "B": B_COLOR, "D": ORANGE, R"\Delta p": ORANGE, "x": TEAL_B}
        lines = VGroup(
            formula(R"B = C\,x^2", 56, **kw),
            formula(R"{dB \over dx} = 2C\,x", 56, **kw),
            formula(R"x = D\,{\Delta p \over p}", 56, **kw),
            formula(R"\Rightarrow~ \Delta k = {2C D \over B\rho}\,{\Delta p \over p}", 56, **{**kw, R"\Delta k": BLUE}),
        )
        lines.arrange(DOWN, buff=0.42, aligned_edge=LEFT).move_to([4.1, 0.3, 0]).fix_in_frame()
        self.add(field)
        self.play(appear(slab), up.animate.set_value(1), FadeIn(lines[0]), run_time=1.0)
        weak, strong = get_lens(0.95, False, 0.27), get_lens(0.95, True, 0.31)
        icons = VGroup(weak.move_to([-3.5, -3.35, 0]), strong.move_to([-1.35, -3.35, 0])).fix_in_frame()
        marks = VGroup(
            label("low $p$", 38, BLUE).next_to(weak, LEFT, buff=0.25),
            label("high $p$", 38, RED).next_to(strong, RIGHT, buff=0.25),
        ).fix_in_frame()
        self.upto(2, 2.6)
        self.play(FadeIn(lines[1]), FadeIn(icons), run_time=0.8)
        self.upto(2, 4.7)
        self.play(FadeIn(lines[2]), FadeIn(marks), run_time=0.8)
        self.upto(2, 5.9)
        self.play(FadeIn(lines[3]), run_time=0.8)
        self.upto(3, 0.6)
        field.clear_updaters()
        self.play(FadeOut(VGroup(lines, icons, marks, field)), vanish(slab), run_time=0.5)
        beam.add_updater(lambda m: m.put(np.stack([(x0 + 2.2 * t.get_value()) % long - long / 2, y, z], 1)))
        self.add(beam)
        side = rotate_vector(RIGHT, 48 * DEG)
        bad, good = (
            caption("feeds a resonance", 50, RED).move_to([3.9, 1.5, 0]),
            caption("cures an instability", 50, GREEN).move_to([3.9, 0.2, 0]),
        )
        self.play(
            self.frame.animate.reorient(48, 70, 0, 3.0 * side, 8.4), appear(beam), FadeIn(bad, time_span=(0.2, 0.9)), run_time=1.6
        )
        self.play(FadeIn(good), run_time=0.8)
        self.upto(3, 4.9)
        enough = formula(R"\xi \gtrsim 0", 72, **{R"\xi": YELLOW}).move_to([3.9, -1.3, 0])
        self.play(FadeIn(enough), run_time=0.8)
        self.done(1.6)
        beam.clear_updaters()
        self.fade_flat()


class E26_Cures(ExtScene):
    def construct(self):
        self.disagree()
        self.damper()
        self.electrons()

    def disagree(self):
        """Protons that start together, and then each follow a tune of their own."""
        self.look(-18, 74, 7.6, 1.05 * IN)
        rng = np.random.default_rng(2)
        n, w, spread, size, begin = 1600, 5.0, 0.6, 0.95, 4.6
        x, y, z, g = rng.normal(0, 1, (4, n))
        t = self.clock()

        def points():
            s = t.get_value()
            wiggle = size * np.cos(w * s + spread * g * max(s - begin, 0))
            return np.stack([1.45 * x, 0.2 * y, 0.17 * z + wiggle], 1)

        plain, tuned = np.tile(color_to_rgb(RED), (n, 1)), blend(BLUE, YELLOW, (g + 1.8) / 3.6)
        beam = Swarm(points(), RED, 0.042, 0.09)

        def move(m):
            m.put(points())
            m.tint(plain + clip((t.get_value() - begin) / 0.8, 0, 1) * (tuned - plain))

        beam.add_updater(move)
        # The average of very many protons
        ts = np.linspace(0, 11.2, 600)
        mean = np.cos(w * ts) * np.exp(-0.5 * (spread * np.maximum(ts - begin, 0)) ** 2)
        base = Line([-6.2, -2.7, 0], [6.2, -2.7, 0]).set_stroke(GREY_B, 2).fix_in_frame()
        full = np.stack([-6.2 + 12.4 * ts / ts[-1], -2.7 + 0.72 * mean, 0 * ts], 1)
        curve = VMobject().fix_in_frame()
        curve.add_updater(
            lambda m: m.set_points_as_corners(full[: max(2, np.searchsorted(ts, t.get_value()))]).set_stroke(YELLOW, 4)
        )
        word = caption("average", 42, YELLOW).move_to([-5.6, -1.55, 0])
        self.say("y6")
        self.add(beam)
        self.play(appear(beam), FadeIn(base), FadeIn(word), run_time=0.8)
        self.add(curve)
        self.upto(0, begin + 0.2)
        differ = caption("slightly different tunes", 46).to_edge(UP, buff=0.45)
        self.play(FadeIn(differ), run_time=0.8)
        self.upto(1, -0.45)
        for m in (beam, curve):
            m.clear_updaters()
        self.fade_flat(0.45)

    def damper(self):
        """Position measured at one place, angle corrected a quarter of a wiggle later (plus whole halves)."""
        R, a_pick, a_kick = 2.9, 200 * DEG, 340 * DEG
        tune = 1.25 / ((a_kick - a_pick) / TAU)
        self.look(-6, 56, 7.6, 0.15 * DOWN)
        self.glide(8, turn=-40, far=1.3)
        laps = 14
        turns = np.linspace(0, laps, laps * 720 + 1)  # laps since the pick-up
        kick_at = (a_kick - a_pick) / TAU
        gain = 0.85
        first_kick = 5
        state = complex(0.62, 0)
        height = np.zeros(len(turns))
        step = np.exp(-1j * TAU * tune * (turns[1] - turns[0]))
        for i, u in enumerate(turns):
            if i and int(u - kick_at) != int(turns[i - 1] - kick_at) and u - kick_at >= first_kick:
                state = complex(state.real, state.imag * (1 - gain))
            height[i] = state.real
            state *= step
        u = ValueTracker(0)

        def place(v):
            a = a_pick + TAU * v
            return np.stack([R * np.cos(a), R * np.sin(a), np.interp(v, turns, height)], -1)

        rng = np.random.default_rng(6)
        blob = rng.normal(0, 1, (260, 3)) * 0.1
        ring = Circle(radius=R).set_stroke(GREY_B, 3).apply_depth_test()
        bunch = Swarm(blob, RED, 0.045, 0.14).add_updater(lambda m: m.put(blob + place(np.array(u.get_value()))))
        tail = VMobject().add_updater(
            lambda m: m.set_points_as_corners(
                place(np.linspace(max(0, u.get_value() - 0.75), u.get_value() + 1e-4, 150))
            ).set_stroke(RED, 3, 0.8)
        )
        rate = 0.95
        T = self.left() + 2.0  # the whole shot, so that the kicks start on their words

        def plates(a, color):
            c = R * rotate_vector(RIGHT, a)
            return Group(
                *(Prism(0.32, 0.75, 0.1, color=color, shading=SOFT).rotate(a, OUT).move_to(c + s * 0.85 * OUT) for s in (1, -1))
            )

        pick, kick = plates(a_pick, BLUE_D), plates(a_kick, YELLOW_D)
        p, q = (R * rotate_vector(RIGHT, a) for a in (a_pick, a_kick))
        wire = DashedLine(p, q, dash_length=0.12).set_stroke(GREEN, 3, 0.7)
        pulse = Ball(0.09, GREEN, 0.5)

        def run(m):
            v = (u.get_value() % 1) / kick_at
            m.put(interpolate(p, q, v) if v <= 1 else AWAY)

        measure, push = caption("measure", 46, BLUE).move_to([-5.7, -2.2, 0]), caption("kick", 46, YELLOW).move_to([5.7, -2.2, 0])
        self.play(ShowCreation(ring), appear(bunch), run_time=0.6)
        self.add(tail, bunch)
        go = u.animate(rate_func=linear, run_time=T - 0.6).set_value(rate * (T - 0.6))
        beat = self.time
        rest = self.line_start + self.line["starts"][1]
        at = lambda s: s - (beat - rest)
        self.play(
            go,
            FadeIn(pick, time_span=(at(2.5), at(3.2))),
            FadeIn(measure, time_span=(at(2.5), at(3.2))),
            ShowCreation(wire, time_span=(at(4.4), at(5.2))),
            FadeIn(kick, time_span=(at(5.4), at(6.0))),
            FadeIn(push, time_span=(at(5.4), at(6.0))),
            UpdateFromFunc(pulse, lambda m: run(m) if self.time - beat > at(4.8) else m.put(AWAY)),
            run_time=T - 0.6,
        )
        for m in (bunch, tail):
            m.clear_updaters()
        self.fade_flat()

    def electrons(self):
        """A bunch pulls every electron through the middle. Whatever hits the wall hard knocks more out of it."""
        R, half, speed, tick, cap = 1.75, 9.0, 26.0, 1 / 60, 1600
        self.look(-32, 74, 7.6, 0.85 * OUT)
        self.say("y7")
        rng = np.random.default_rng(11)
        pos, vel = np.tile(AWAY, (cap, 1)), np.zeros((cap, 3))
        alive, waiting = np.zeros(cap, bool), np.zeros(cap, bool)
        pos[0], vel[0], alive[0] = [0.4, -0.9, -1.1], [0.05, 0.1, 0.06], True
        passes = [4.7, 9.4, 11.6, 13.0, *np.arange(14.2, 45, 0.62)]  # seconds into the line
        spark, age = np.tile(AWAY, (120, 1)), np.full(120, 9.0)
        now = {"time": 1.6, "start": -99.0, "out": 2.0, "spark": 0}
        release = ValueTracker(2.0)  # electrons that leave the wall for each one that hits it hard

        def advance():
            now["time"] += tick
            if passes and now["time"] >= passes[0]:
                now["start"] = passes.pop(0)
                waiting[:] = alive
            front = -half + speed * (now["time"] - now["start"])
            pulled = waiting & (pos[:, 0] <= front)
            waiting[pulled] = False
            r = pos[pulled, 1:]
            d = np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 0.25)
            vel[pulled, 1:] = -r / d * rng.uniform(5.5, 8.0, (pulled.sum(), 1)) + rng.normal(0, 0.7, (pulled.sum(), 2))
            pos[alive] += vel[alive] * tick
            age[:] += tick
            for i in np.flatnonzero(alive & (np.linalg.norm(pos[:, 1:], axis=1) > R - 0.06)):
                out = pos[i, 1:] / np.linalg.norm(pos[i, 1:])
                hard = np.linalg.norm(vel[i, 1:]) > 3
                pos[i, 1:] = out * (R - 0.08)
                slots = [i]
                if hard:
                    spark[now["spark"]], age[now["spark"]] = pos[i], 0.0
                    now["spark"] = (now["spark"] + 1) % len(age)
                    more = release.get_value()
                    count = int(more) + (rng.random() < more % 1)
                    if count == 0:
                        alive[i], pos[i] = False, AWAY
                    slots = [i, *np.flatnonzero(~alive)[: count - 1]] if count else []
                for j in slots:
                    alive[j], pos[j] = True, pos[i]
                    turn = rng.normal(0, 0.45)
                    vel[j, 1:] = -rng.uniform(0.3, 1.0) * out + turn * np.array([-out[1], out[0]])
                    vel[j, 0] = rng.normal(0, 0.5)

        cloud = Swarm(pos, BLUE, 0.038, 0.12)

        def step(m, dt):
            for _ in range(round(dt / tick)):
                advance()
            few = 1 + 2.4 * math.exp(-alive.sum() / 12)
            m.put(pos).show(few * clip((now["time"] - 1.6) / 0.6, 0, 1))

        cloud.add_updater(step)
        sparks = Halo(spark, color=YELLOW, radius=0.3, opacity=0.4)
        sparks.add_updater(lambda m: m.set_points(spark).set_radii(0.34 * np.exp(-7 * age)))
        blob = rng.normal(0, 1, (300, 3)) * [0.55, 0.12, 0.12]
        bunch = Swarm(blob + AWAY, RED, 0.045, 0.14)

        def fly(m):
            x = -half + speed * (now["time"] - now["start"])
            sway = 0.4 * (alive.sum() / cap) ** 2 * math.sin(1.1 * x + 9 * now["start"])
            m.put(blob + ([x, sway, 0.6 * sway] if x < half + 1 else AWAY))

        bunch.add_updater(fly)
        pipe = tube(R, 2 * half, GREY_B, 0.1, 13)
        heat = ValueTracker(0)
        word = caption("electrons", 48).move_to([5.2, 2.6, 0])
        number = Integer(1, font_size=76).set_color(BLUE).set_backstroke(BLACK, 8).fix_in_frame()
        number.add_updater(lambda m: m.set_value(int(alive.sum())).next_to(word, UP, buff=0.2))
        self.play(FadeIn(pipe), run_time=0.9)
        pipe[0].add_updater(
            lambda m: m.set_color(interpolate_color(GREY_B, RED, heat.get_value()), 0.1 + 0.16 * heat.get_value())
        )
        self.frame.add_ambient_rotation(0.8 * DEG)
        self.upto(0, 1.6)
        self.add(cloud, sparks, bunch, pipe)
        self.upto(0, 2.3)
        self.play(FadeIn(word), FadeIn(number), run_time=0.6)
        self.upto(1, 1.6)
        release.set_value(1.6)
        self.play(heat.animate.set_value(1), run_time=max(self.left(2) - 0.2, 1))
        self.upto(2)
        scrub = caption("scrubbing", 52, GREEN).move_to([5.2, 1.6, 0])
        release.set_value(1.0)
        self.play(FadeIn(scrub), run_time=0.8)
        self.play(release.animate.set_value(0.25), heat.animate.set_value(0), run_time=max(self.left() - 2.2, 3))
        self.done(1.6)
        for m in (cloud, sparks, bunch, pipe[0], number):
            m.clear_updaters()
        self.fade_flat()
