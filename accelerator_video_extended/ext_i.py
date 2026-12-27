"""Part 7: the Large Hadron Collider. Filling it, bending two beams at once, the ramp, and keeping it all safe."""

from kit3d import *
from lhc_dipole import APART, MM, coil_turns, coil_wedges, dipole


def across(theta, d=1.0):
    """A step of d towards the right of the picture, for a camera turned by theta degrees."""
    return d * rotate_vector(RIGHT, theta * DEG)


def facing_disc(radius, color, center, shading=(0.05, 0.05, 0.2)):
    """A flat disc that faces +x."""
    return Disk3D(radius=radius, color=color, shading=shading).rotate(PI / 2, UP).move_to(center)


class E27_LHC(ExtScene):
    def construct(self):
        self.say("z0")
        self.map_stop(3, "Large Hadron Collider", ("26.7 km around", "100 m underground", R"450 GeV $\to$ 6800 GeV"))
        self.done(1.3)
        self.leave_map()
        self.filling()
        self.opposite()
        self.twin()
        self.row()
        self.rule()
        self.cold()
        self.orbits()
        self.vacuum()

    def filling(self):
        """The pilot goes around alone. Then trains stream in from both transfer lines."""
        self.look(-8, 56, 7.4, [1.5, -0.45, 0])
        t = self.clock()
        reach, speed = 3.3, 3.7
        centre, unit = ring_track(LHC).points[:-1].mean(0), 3.0 / 42.4
        beams = ((Route(LHC), 1.0, RED), (Route(LHC, "ti8"), 0.92, BLUE))  # way in, size of the ring, colour

        def shrink(track, size=1.0, closed=False):
            """Bring a track to the size of the picture. The inner beam's line moves in little by little."""
            p = track.points[:-1] if closed else track.points
            return Track((p - centre) * unit * np.broadcast_to(size, len(p))[:, None], closed)

        def way(route, size, _):
            """Around part of the SPS, along the transfer line while s < 0, and then around the LHC."""
            line = shrink(route.lead, np.linspace(1, size, len(route.lead.points)))
            before = shrink(ring_track(SPS).from_near(route.lead.points[0], SENSE[SPS]), closed=True)
            arc = before.at(np.linspace(line.length - reach, 0, 60)[:-1])
            return Track(np.concatenate([arc, line.points])), shrink(route.ring, size, closed=True)

        ways = [way(*b) for b in beams]

        def path(s, k):
            lead, ring = ways[k]
            place = np.where((s < 0)[..., None], lead.at(s + lead.length), ring.at(np.maximum(s, 0)))
            return np.where((s > -reach)[..., None], place, AWAY)

        rings = VGroup(*(ring.line(c, 3).set_stroke(opacity=0.45) for (_, ring), (_, _, c) in zip(ways, beams)))
        lines = VGroup(*(shrink(b[0].lead, np.linspace(1, b[1], len(b[0].lead.points))).line(GREY_B, 2) for b in beams)).shift(
            0.01 * IN
        )
        sps = shrink(ring_track(SPS), closed=True).line(RING_COLORS[SPS], 3).shift(0.02 * IN)
        name = pointer(R"\text{SPS}", RING_COLORS[SPS], lambda: sps.get_center(), self.frame, 40)
        rng = np.random.default_rng(3)
        faint = rng.normal(0, 0.07, (28, 3))
        self.say("z1")
        self.play(FadeIn(rings), FadeIn(lines), FadeIn(sps), FadeIn(name), run_time=0.9)
        start = t.get_value()
        pilot = Swarm(np.tile(AWAY, (28, 1)), RED_B, 0.035, 0.16)
        pilot.add_updater(lambda m: m.put(faint + path(np.array(4.3 * (t.get_value() - start) - reach), 0)))
        self.add(pilot)
        self.upto(0, 4.7)
        word = caption("pilot", 54, RED_B).move_to([4.9, 0.6, 0])
        self.play(FadeIn(word), run_time=0.7)
        self.upto(1, 1.2)
        pilot.clear_updaters()
        self.play(FadeOut(word), vanish(pilot), run_time=0.6)

        trains, each = 12, 14
        begin = t.get_value()
        words = (
            VGroup(caption("about", 44), caption("bunches each way", 44))
            .arrange(DOWN, buff=1.3)
            .move_to([4.9, 0.4, 0])
            .fix_in_frame()
        )

        def places(k):
            slot = ways[k][1].length * 0.985 / trains
            lag = np.add.outer(np.arange(trains) * slot, np.arange(each) * 0.8 * slot / each).ravel()
            return speed * (t.get_value() - begin) - reach - lag

        def chain(k):
            return Swarm(np.tile(AWAY, (trains * each, 1)), beams[k][2], 0.052, 0.16).add_updater(
                lambda m: m.put(path(places(k), k))
            )

        count = Integer(1, font_size=88).set_color(YELLOW).set_backstroke(BLACK, 8).fix_in_frame()
        count.add_updater(lambda m: m.set_value(max(1, int(2500 * (places(0) > 0).mean()))).move_to(words))
        self.add(chain(0), chain(1))
        self.play(FadeIn(words), FadeIn(count), run_time=0.7)
        self.done(1.6)
        self.fade_flat()

    def opposite(self):
        """Turning both v and B around leaves the force as it was."""
        self.look(-10, 58, 7.8, [2.0, 0, 0.1])
        R = 2.5
        t = self.clock(1.15)
        ring = Circle(radius=R).set_stroke(GREY_B, 3).apply_depth_test()

        def spots():
            a = np.array([PI * 0.62 - t.get_value(), PI * 0.38 + t.get_value()])
            return R * np.stack([np.cos(a), np.sin(a), 0 * a], 1), np.stack([np.sin(a), -np.cos(a), 0 * a], 1) * [[1], [-1]]

        pair = Group(Ball(0.16, RED), Ball(0.16, BLUE))

        def carry(m):
            for ball, p in zip(m, spots()[0]):
                ball.put(p)

        pair.add_updater(carry)
        grow = [ValueTracker(0) for _ in range(3)]
        way = np.array([[0, 0, 1.0], [0, 0, -1.0]])

        def vectors(k, color, direction):
            out = Arrows(2, color, 6, 0.26, self.frame)

            def put(m):
                p, v = spots()
                m.put(p, p + 1.25 * grow[k].get_value() * direction(p, v))

            return out.add_updater(put)

        v_arrows = vectors(0, V_COLOR, lambda p, v: v)
        f_arrows = vectors(1, YELLOW, lambda p, v: -p / R)
        b_arrows = vectors(2, B_COLOR, lambda p, v: way)
        self.say("z2")
        self.add(pair)
        self.play(ShowCreation(ring), appear(pair), run_time=0.8)
        same = caption("same charge", 48).move_to([4.7, 2.6, 0])
        self.upto(0, 1.6)
        self.play(FadeIn(same), run_time=0.6)
        against = caption("opposite directions", 48, V_COLOR).move_to([4.7, 1.8, 0])
        self.upto(0, 2.8)
        self.add(v_arrows)
        self.play(FadeIn(against), grow[0].animate.set_value(1), run_time=0.8)
        self.upto(0, 4.6)
        kw = {R"\vec F": YELLOW, R"\vec v": V_COLOR, R"\vec B": B_COLOR}
        eq = VGroup(formula(R"\vec F = q\,\vec v \times \vec B", 60, **kw), formula(R"= q\,(-\vec v) \times (-\vec B)", 60, **kw))
        eq.arrange(DOWN, buff=0.45)
        eq[1].align_to(eq[0][2], LEFT)
        eq.move_to([6.75, -0.6, 0], RIGHT).fix_in_frame()
        self.add(f_arrows)
        self.play(FadeIn(eq[0]), grow[1].animate.set_value(1), run_time=0.9)
        self.upto(0, 6.5)
        self.add(b_arrows)
        self.play(FadeIn(eq[1]), grow[2].animate.set_value(1), run_time=0.9)
        self.upto(1, 0.1)
        for m in (pair, v_arrows, f_arrows, b_arrows):
            m.clear_updaters()
        self.fade_flat(0.45)

    def twin(self):
        """The two-in-one magnet: one block of iron, two pipes, and coils that make opposite fields in them."""
        gap = APART * MM
        self.fly(6.5, (24, 62, 11.5, -1.2, 0.3, -0.3), (77, 81, 4.1, 0, 0, 0.08))
        magnet = dipole()
        pipes = Group(*(tube(26.5 * MM, 1.5, GREY_A, 0.14, 3).shift([0.85, s * gap, 0]) for s in (1, -1)))
        t = self.clock(2.6)
        rng = np.random.default_rng(8)
        each, bunches, far = 170, 5, 6.0
        blob = rng.normal(0, 1, (bunches * each, 3)) * [0.2, 0.045, 0.045]
        head = np.repeat(np.arange(bunches) * far / bunches, each)

        def stream(s, color):
            def put(m):
                x = (head + s * t.get_value()) % far
                pts = np.stack([x - 1, 0 * x + s * gap, 0 * x], 1) + blob
                m.put(np.where((pts[:, :1] > 0.14) & (pts[:, :1] < 1.6), pts, AWAY))  # only where the pipe is

            return Swarm(blob, color, 0.024, 0.1).add_updater(put)

        flows = Group(stream(1, RED), stream(-1, BLUE))
        self.play(FadeIn(magnet), run_time=0.9)
        self.add(*flows, pipes)
        self.play(FadeIn(pipes), appear(*flows), run_time=0.8)
        self.upto(1, 3.2)
        names = VGroup(
            pointer(R"\text{iron}", WHITE, lambda: np.array([0.2, 1.97, 0.66]), self.frame, 28),
            pointer(R"\text{steel collars}", WHITE, lambda: np.array([0.2, -1.35, -1.25]), self.frame, 26),
            pointer(R"\text{coils}", ORANGE, lambda: np.array([0.2, 0, 0.86]), self.frame, 28),
            pointer(R"\text{helium}", BLUE_B, lambda: np.array([0.2, 0.72, 1.58]), self.frame, 28),
        )
        ties = VGroup(
            *(Line([0.2, s * 0.14, 0.75], [0.2, s * 0.55, 0.36]).set_stroke(ORANGE, 2.5) for s in (1, -1)),
            Line([0.2, -1.3, -1.13], [0.2, -1.2, -0.66]).set_stroke(WHITE, 2),
        )
        self.play(FadeIn(names), FadeIn(ties), run_time=1.0)
        up, down = ValueTracker(0), ValueTracker(0)
        field = Arrows(6, WHITE, 5, 0.11, self.frame)
        base = np.array([[0.18, s * gap + d, 0] for s in (1, -1) for d in (-0.12, 0, 0.12)])

        def raise_field(m):
            h = np.concatenate([np.full(3, up.get_value()), np.full(3, -down.get_value())])[:, None] * [0, 0, 0.36]
            m.put(base - h, base + h)

        field.add_updater(raise_field)
        b_up = pointer(R"\vec B", WHITE, lambda: np.array([0.3, gap, 0.68]), self.frame, 34)
        b_down = pointer(R"-\vec B", WHITE, lambda: np.array([0.3, -gap, 0.68]), self.frame, 34)
        self.upto(1, 5.2)
        self.add(field)
        self.play(up.animate.set_value(1), FadeIn(b_up), run_time=0.8)
        self.upto(1, 6.4)
        self.play(down.animate.set_value(1), FadeIn(b_down), run_time=0.8)
        self.upto(2, 0.4)
        for m in (*flows, field):
            m.clear_updaters()
        self.fade_flat(0.45)

    def row(self):
        """A few of the 1232 dipoles, with the bend exaggerated so that it can be seen."""
        n, bend, long = 9, 8 * DEG, 2.3
        rho = long / bend
        self.look(-20, 62, 9.0, [0, -0.7, -0.4])

        def at(a):
            return np.stack([rho * np.sin(a), rho * (np.cos(a) - 1), 0 * a], -1)

        angles = (np.arange(n) - (n - 1) / 2) * bend
        hulls = Group()
        for a in angles:
            hull = tube(0.42, 0.84 * long, BLUE, 0.3, 2).rotate(-a, OUT, about_point=ORIGIN).shift(at(a))
            hull[1].set_stroke(BLUE_A, 2.5, 0.9)
            hulls.add(hull)
        ends = 5.2 * bend
        track = polyline(at(np.linspace(-ends, ends, 120)), RED, 3)
        go = ValueTracker(-ends)
        dot = Ball(0.13, RED, 0.5).add_updater(lambda m: m.put(at(np.array(go.get_value()))))
        facts = VGroup(
            *(
                VGroup(formula(a, 80, YELLOW), caption(b, 46)).arrange(DOWN, buff=0.2)
                for a, b in (("1232", "dipoles"), (R"15 \text{ m}", "each"), (R"0.29^\circ", "of bending"))
            )
        )
        for f, x in zip(facts, (-4.4, 0, 4.4)):
            f.move_to([x, 2.75, 0]).fix_in_frame()
        self.play(LaggedStartMap(FadeIn, hulls, lag_ratio=0.12), FadeIn(facts[0], time_span=(0.6, 1.4)), run_time=1.8)
        self.upto(2, 3.0)
        self.play(ShowCreation(track), FadeIn(facts[1]), run_time=1.1)
        self.upto(2, 5.2)
        self.add(dot, hulls)
        self.play(go.animate.set_value(ends), FadeIn(facts[2], time_span=(0, 0.8)), run_time=self.left() + 0.4, rate_func=linear)
        self.done(1.3)
        dot.clear_updaters()
        self.fade_flat()

    def rule(self):
        self.say("b5")
        self.look(-14, 58, 8.2, [2.75, 0.25, 0])
        ring = Group(
            *(sector_block(2.35, 2.95, (i + 0.1) * TAU / 16, (i + 0.9) * TAU / 16, -0.22, 0.22, BLUE_E) for i in range(16))
        )
        spoke = Line(ORIGIN, 2.35 * rotate_vector(RIGHT, 200 * DEG)).set_stroke(YELLOW, 4)
        hub = Dot(radius=0.07).set_fill(YELLOW, 1)
        kw = {"B": B_COLOR, "p": P_COLOR, R"\rho": YELLOW}
        eqs = VGroup(
            formula(R"B\rho = {p \over q}", 76, **kw),
            formula(R"B\rho~[\mathrm{T\,m}] = 3.3356~p~[\mathrm{GeV}/c]", 44, **kw),
            formula(
                R"\rho = {3.3356 \times 6800 \over 8.1} \approx 2800~\mathrm{m}",
                48,
                **{R"\rho": YELLOW, "6800": P_COLOR, "8.1": B_COLOR},
            ),
        )
        eqs.arrange(DOWN, buff=0.5).move_to([3.9, 1.0, 0]).fix_in_frame()
        self.play(FadeIn(ring), run_time=0.9)
        self.upto(0, 2.0)
        self.play(FadeIn(eqs[0]), FadeIn(hub), ShowCreation(spoke), run_time=1.0)
        self.upto(1, 0.2)
        self.play(FadeIn(eqs[1]), run_time=0.8)
        self.upto(1, 2.6)
        self.play(FadeIn(eqs[2]), run_time=0.9)
        size = ValueTracker(1)  # radius of the ring, as a fraction of the LHC's
        b_num, r_num = (
            DecimalNumber(v, num_decimal_places=1, font_size=68).set_color(c).set_backstroke(BLACK, 8).fix_in_frame()
            for v, c in ((8.1, B_COLOR), (2.8, YELLOW))
        )
        units = VGroup(caption("tesla", 50), caption("km", 50))
        for unit, y in zip(units, (-1.75, -2.55)):
            unit.move_to([4.6, y, 0], LEFT)
        b_num.add_updater(lambda m: m.set_value(8.1 / size.get_value()).next_to(units[0], LEFT, buff=0.25))
        r_num.add_updater(lambda m: m.set_value(2.8 * size.get_value()).next_to(units[1], LEFT, buff=0.25))
        self.upto(1, 4.9)
        self.play(FadeIn(units), FadeIn(b_num), FadeIn(r_num), run_time=0.5)
        half = caption("twice the field, half the size", 44).move_to([4.2, -3.4, 0])
        self.play(
            size.animate.set_value(0.5),
            Group(ring, spoke).animate.scale(0.5, about_point=ORIGIN),
            FadeIn(half, time_span=(1.2, 2.0)),
            run_time=2.0,
        )
        self.done(1.6)
        self.fade_flat()

    def cold(self):
        self.say("z3")
        self.look(-24, 70, 7.6, [0.1, 0, 0.1])
        self.glide(17, turn=30, far=1.2)
        r, long, mid = 0.6, 12.0, -4.3
        t = self.clock()
        amps, heat, rough = ValueTracker(0), ValueTracker(0), ValueTracker(1)
        rng = np.random.default_rng(1)
        n = 630
        x0, a, q = rng.uniform(0, long, n), rng.uniform(0, TAU, n), 0.85 * r * np.sqrt(rng.uniform(0, 1, n))
        wob = rng.uniform(0, TAU, (3, n))

        def flow():
            """In copper the electrons are knocked about. In a superconductor they glide."""
            s = t.get_value()
            shake = 0.13 * rough.get_value() * (0.4 + heat.get_value())
            jig = [shake * np.sin((13 + 3 * i) * s + wob[i] + 2 * np.sin(5 * s + 3 * wob[i])) for i in range(3)]
            x = (x0 + 1.6 * s) % long - long / 2 + mid
            pts = np.stack([x + jig[0], q * np.cos(a) + jig[1], q * np.sin(a) + jig[2]], 1)
            size = np.linalg.norm(pts[:, 1:], axis=1)
            pts[:, 1:] *= np.minimum(1, 0.93 * r / np.maximum(size, 1e-6))[:, None]
            return pts

        current = Swarm(flow(), BLUE_B, 0.04, 0.12).add_updater(lambda m: m.put(flow()))
        glow = Halo(
            np.stack([np.linspace(-long / 2, long / 2, 60) + mid, np.zeros(60), np.zeros(60)], 1),
            color=ORANGE,
            radius=0.01,
            opacity=0.3,
        )
        glow.add_updater(lambda m: m.set_radius(1.5 * heat.get_value() + 0.001))
        cable = tube(r, long, ORANGE, 0.3, 2).shift(mid * RIGHT)
        amount = Integer(0, font_size=88).set_color(YELLOW).set_backstroke(BLACK, 8).fix_in_frame()
        amount.add_updater(lambda m: m.set_value(int(amps.get_value())).move_to([-3.6, 2.9, 0], RIGHT))
        unit = caption("amps", 54).move_to([-3.35, 2.83, 0], LEFT)
        self.add(current, glow, cable)
        self.play(FadeIn(cable), appear(current), FadeIn(amount), FadeIn(unit), run_time=0.8)
        self.play(amps.animate.set_value(11850), run_time=3.0)
        copper = caption("copper", 52, ORANGE).move_to([-2.9, -2.6, 0])
        self.upto(0, 4.9)
        self.play(FadeIn(copper), run_time=0.5)
        self.play(heat.animate.set_value(1), cable[0].animate.set_color(RED, 0.55), run_time=2.2)
        self.upto(1)
        better = caption("superconductor", 52, BLUE).move_to(copper)
        self.play(
            FadeOut(copper, time_span=(0, 0.4)),
            FadeIn(better, time_span=(0.4, 1)),
            heat.animate.set_value(0),
            rough.animate.set_value(0),
            cable[0].animate.set_color(BLUE_D, 0.3),
            cable[1].animate.set_stroke(BLUE),
            run_time=1.0,
        )
        bath = tube(1.35, long + 0.6, BLUE, 0.12, 2).shift(mid * RIGHT)
        helium = caption("liquid helium", 46, BLUE_B).move_to([-2.9, -3.3, 0])
        self.upto(1, 2.0)
        self.add(bath)
        self.play(FadeIn(bath), FadeIn(helium), run_time=0.8)
        axis = (
            NumberLine((0, 4, 1), width=5.4, include_numbers=False, stroke_color=GREY_A).rotate(PI / 2).move_to([3.7, -0.35, 0])
        )
        ticks = VGroup(*(Tex(str(k), font_size=38).next_to(axis.n2p(k), LEFT, buff=0.25) for k in range(5)))
        top = label("kelvin", 40, GREY_A).next_to(axis, UP, buff=0.25)
        scale = VGroup(axis, ticks, top).fix_in_frame()
        marks = VGroup()
        for v, words, col in ((1.9, ("LHC magnets", "1.9 K"), BLUE), (2.7, ("outer space", "2.7 K"), PURPLE_B)):
            text = VGroup(*(label(w, 40, col) for w in words)).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
            text.next_to(axis.n2p(v), RIGHT, buff=0.4).shift((0.42 if v > 2 else -0.42) * UP)
            marks.add(VGroup(Dot(axis.n2p(v), radius=0.12).set_fill(col, 1), text).fix_in_frame())
        self.upto(1, 3.9)
        self.play(FadeIn(scale), run_time=0.7)
        self.play(FadeIn(marks[0]), run_time=0.7)
        self.upto(None, -1.7)
        self.play(FadeIn(marks[1]), run_time=0.7)
        self.done(1.5)
        for m in (current, glow, amount):
            m.clear_updaters()
        self.fade_flat()

    def orbits(self):
        """Ten hours at the speed of light, on a map of the planets drawn to scale."""
        self.say("z3b")
        self.look(-14, 58, 9.6, [0.3, -0.35, 0.3])
        au = 4.9 / 30.1
        spots = [
            (1.0, 0.05, BLUE, -40),
            (5.2, 0.13, ORANGE, 70),
            (9.5, 0.12, YELLOW_E, 160),
            (19.2, 0.1, TEAL, 235),
            (30.1, 0.1, BLUE_D, -12),
        ]
        lanes = VGroup(*(Circle(radius=r * au).set_stroke(c, 1.5, 0.55) for r, _, c, _ in spots)).apply_depth_test()
        where = [r * au * rotate_vector(RIGHT, a * DEG) for r, _, _, a in spots]
        planets = Group(Ball(0.12, YELLOW, 0.7), *(Ball(s, c, 0.25).put(p) for (_, s, c, _), p in zip(spots, where)))
        names = VGroup(
            pointer(R"\text{Earth}", BLUE, lambda: where[0] + np.array([0.45, -0.55, 0]), self.frame, 38),
            pointer(R"\text{Neptune}", BLUE_D, lambda: where[4] + np.array([0.1, -0.6, 0]), self.frame, 38),
        )
        far = ValueTracker(0)
        side = 0.16 * normalize(np.cross(OUT, where[4] - where[0]))

        def flight(u):
            u = np.asarray(u)
            out = 1 - np.abs(1 - 2 * u)
            return where[0] + out[..., None] * (where[4] - where[0]) + np.sin(TAU * u)[..., None] * side

        proton = Ball(0.09, RED, 0.6).add_updater(lambda m: m.put(flight(far.get_value())))
        trail = VMobject().add_updater(
            lambda m: m.set_points_as_corners(flight(np.linspace(0, far.get_value() + 1e-4, 80))).set_stroke(RED, 3, 0.9)
        )
        unit = caption("billion km", 50).move_to([4.6, 3.1, 0], LEFT).shift(0.1 * LEFT)
        count = DecimalNumber(0, num_decimal_places=1, font_size=76).set_color(YELLOW).set_backstroke(BLACK, 8).fix_in_frame()
        count.add_updater(lambda m: m.set_value(10 * far.get_value()).next_to(unit, LEFT, buff=0.3))
        self.play(FadeIn(lanes), appear(planets), FadeIn(names), run_time=1.0)
        self.upto(0, 3.2)
        sums = formula(R"10~\mathrm{h} \times 300\,000~\mathrm{km/s} \approx 10^{10}~\mathrm{km}", 46).to_corner(DL, buff=0.5)
        self.add(trail, proton)
        self.play(FadeIn(unit), FadeIn(count), FadeIn(sums), run_time=0.6)
        self.play(far.animate.set_value(1), run_time=self.left(1) - 0.6, rate_func=linear)
        self.upto(1, -0.45)
        for m in (proton, trail, count):
            m.clear_updaters()
        self.fade_flat(0.45)

    def vacuum(self):
        self.look(-28, 74, 7.4, [0.2, 0, 0.0])
        self.glide(11, turn=-22, far=1.12)
        R, half, n = 1.5, 11.0, 1550
        rng = np.random.default_rng(12)
        q, a = 0.94 * R * np.sqrt(rng.uniform(0, 1, n)), rng.uniform(0, TAU, n)
        pos = np.stack([rng.uniform(-half, half, n), q * np.cos(a), q * np.sin(a)], 1)
        vel = rng.normal(0, 1.0, (n, 3))
        keep, state = ValueTracker(n), {"stick": False}

        def drift(m, dt):
            pos[:] += vel * dt
            vel[:, 0] *= np.where(np.abs(pos[:, 0]) > half, -np.sign(pos[:, 0] * vel[:, 0]), 1)
            size = np.linalg.norm(pos[:, 1:], axis=1)
            hit = size > 0.95 * R
            wall = pos[hit, 1:] / size[hit, None]
            pos[hit, 1:] = 0.95 * R * wall
            along = np.sum(vel[hit, 1:] * wall, 1, keepdims=True)
            vel[hit, 1:] -= (along + np.abs(along)) * wall
            if state["stick"]:
                vel[hit] = 0
            m.put(np.where((np.arange(n) < keep.get_value())[:, None], pos, AWAY))

        gas = Swarm(pos, WHITE, 0.045, 0.07).add_updater(drift)
        pipe = tube(R, 2 * half, GREY_B, 0.12, 12)
        self.add(gas, pipe)
        self.play(FadeIn(pipe), appear(gas), run_time=0.7)
        self.upto(1, 1.9)
        level = formula(R"10^{-13}~\text{atmospheres}", 64, YELLOW).move_to([0, 3.1, 0])
        self.play(keep.animate.set_value(50), FadeIn(level, time_span=(0.8, 1.5)), run_time=2.4)
        self.upto(2, 1.3)
        state["stick"] = True
        slow = np.linalg.norm(vel[:, 1:], axis=1, keepdims=True)
        vel[:, 1:] *= np.maximum(1, 1.1 / np.maximum(slow, 1e-3))
        ice = caption("frozen onto the walls", 50, BLUE).move_to([0, -3.2, 0])
        self.play(pipe[0].animate.set_color(BLUE, 0.2), pipe[1].animate.set_stroke(BLUE), FadeIn(ice), run_time=1.2)
        self.upto(None, -1.2)
        blob = rng.normal(0, 1, (420, 3)) * [0.6, 0.12, 0.12]
        x = ValueTracker(-half - 2)
        bunch = Swarm(blob + AWAY, RED, 0.045, 0.12).add_updater(lambda m: m.put(blob + [x.get_value(), 0, 0]))
        self.add(bunch, pipe)
        self.play(x.animate.set_value(half + 3), run_time=1.7, rate_func=linear)
        self.done(1.5)
        for m in (gas, bunch):
            m.clear_updaters()
        self.fade_flat()


class E28_Ramp(ExtScene):
    def construct(self):
        self.ramp()
        self.light()
        self.lep()

    def ramp(self):
        axes = Axes((0, 24, 5), (0, 8, 2), width=9.6, height=4.1, axis_config={"stroke_color": GREY_A})
        axes.move_to(1.05 * DOWN + 0.2 * RIGHT)
        axes.x_axis.add_numbers((5, 10, 15, 20), font_size=30)
        axes.y_axis.add_numbers((2, 4, 6), font_size=30)
        x_lab = label("minutes", 36).next_to(axes.x_axis, RIGHT, buff=0.2)
        y_lab = label("TeV", 36, P_COLOR).next_to(axes.y_axis, UP, buff=0.2)

        def energy(t):  # smooth ends, linear middle
            s = clip((t - 1) / 19.4, 0, 1)
            return 0.45 + 6.35 * (0.8 * s + 0.2 * smooth(s))

        full = axes.get_graph(energy, x_range=(0, 24, 0.1)).set_stroke(P_COLOR, 5)
        graph = full.copy()
        a = ValueTracker(0)
        graph.add_updater(lambda m: m.pointwise_become_partial(full, 0, a.get_value()))
        dot = GlowDot(color=WHITE, radius=0.35)
        dot.add_updater(lambda m: m.move_to(graph.get_end()))
        # The sum behind the curve, one factor at a time
        parts = VGroup(
            Tex(R"0.485~\mathrm{MeV}", font_size=54).set_color(P_COLOR),
            Tex(R"\times~11\,245~/\mathrm{s}", font_size=54).set_color(V_COLOR),
            Tex(R"\times~1200~\mathrm{s}", font_size=54),
            Tex(R"\approx~6.5~\mathrm{TeV}", font_size=54).set_color(P_COLOR),
        )
        parts.arrange(RIGHT, buff=0.3).move_to([0, 3.15, 0])
        notes = VGroup(
            *(label(w, 34, GREY_A).next_to(p, DOWN, buff=0.2) for w, p in zip(("per lap", "laps", "20 minutes"), parts))
        )
        notes[1].align_to(notes[0], DOWN)
        self.say("b6")
        self.play(ShowCreation(axes), FadeIn(x_lab), FadeIn(y_lab), run_time=0.9)
        self.add(graph)
        T = self.left() + 0.4
        base = self.time - self.line_start
        span = lambda s: (s - base, s - base + 0.7)
        self.play(
            FadeIn(dot, time_span=(0, 0.3)),
            a.animate(rate_func=linear, run_time=T).set_value(1),
            *(FadeIn(Group(p, w), time_span=span(s)) for p, w, s in zip(parts, notes, (2.6, 5.6, 8.0))),
            FadeIn(parts[3], time_span=span(8.8)),
            run_time=T,
        )
        self.done(2.1)
        self.fade_flat()

    def lamp(self, centre, R, t, color, strength):
        """A charge on a ring with the narrow cone of light it throws ahead of itself."""
        on = ValueTracker(0)
        v = np.linspace(0, TAU, 25)
        u = np.linspace(0, 1, 6)[:, None, None]
        spoke = lambda: rotate_vector(RIGHT, -t.get_value())

        def cone():
            p, ahead = centre + R * spoke(), rotate_vector(spoke(), -PI / 2)
            rim = 0.13 * (np.cos(v)[:, None] * spoke() + np.sin(v)[:, None] * OUT)
            return p + 3.3 * on.get_value() * u * (ahead + rim[None])

        ring = Circle(radius=R).move_to(centre).set_stroke(GREY_B, 3).apply_depth_test()
        ball = Ball(0.15, color, 0.45).add_updater(lambda m: m.put(centre + R * spoke()))
        beam = Glass(cone(), YELLOW, strength, (0, 0, 0)).add_updater(lambda m: m.mould(cone()))
        return ring, ball, beam, on

    def light(self):
        self.say("z4")
        self.look(0, 54, 8.6, [0, 0.1, 0.0])
        t = self.clock(1.3)
        (r1, p, dim, on1), (r2, e, bright, on2) = (
            self.lamp(np.array([x, -0.3, 0]), 2.0, t, c, s) for x, c, s in ((-3.5, RED, 0.05), (3.5, BLUE, 0.6))
        )
        names = VGroup(caption("proton", 48, RED).move_to([-3.5, -3.0, 0]), caption("electron", 48, BLUE).move_to([3.5, -3.0, 0]))
        self.add(p)
        self.play(FadeIn(r1), appear(p), FadeIn(names[0]), run_time=0.8)
        self.upto(0, 2.4)
        self.add(e)
        self.play(FadeIn(r2), appear(e), FadeIn(names[1]), run_time=0.8)
        self.upto(0, 6.0)
        self.add(dim, bright)
        self.play(on1.animate.set_value(1), on2.animate.set_value(1), run_time=1.6)
        self.upto(0, 8.9)
        loss = formula(R"U = {q^2\, \gamma^4 \over 3\, \varepsilon_0\, \rho}", 66, **{"U": YELLOW, R"\gamma": GREEN}).move_to(
            [-1.75, 2.95, 0]
        )
        note = caption("energy lost per lap", 40, YELLOW).move_to([-5.25, 2.95, 0])
        self.play(FadeIn(loss), FadeIn(note), run_time=0.9)
        self.upto(0, 12.0)
        ratio = formula(
            R"\left({m_p \over m_e}\right)^4 = 1836^4 \approx 10^{13}", 48, **{"m_p": RED, "m_e": BLUE, "10^{13}": YELLOW}
        ).move_to([4.15, 2.95, 0])
        self.play(FadeIn(ratio), run_time=0.9)
        self.upto(1, -0.45)
        for m in (p, e, dim, bright):
            m.clear_updaters()
        self.fade_flat(0.45)

    def lep(self):
        """An electron that loses 3.5 GeV on every lap, and gets it back from the cavities."""
        self.look(-8, 56, 8.0, [2.2, 0.1, 0])
        t = self.clock(1.9)
        ring, ball, beam, on = self.lamp(np.zeros(3), 2.4, t, BLUE, 0.55)
        cavity = Prism(0.7, 0.5, 0.5, color=YELLOW_E, shading=SOFT).move_to(2.4 * UP)
        # Where the electron is in its lap, counted from the cavity at the top
        lap = lambda: ((t.get_value() + PI / 2) / TAU) % 1
        name = caption("LEP", 60, BLUE).move_to([4.5, 2.8, 0])
        number = (
            DecimalNumber(104.5, num_decimal_places=1, font_size=76).set_color(P_COLOR).set_backstroke(BLACK, 8).fix_in_frame()
        )
        unit = caption("GeV", 50).move_to([5.2, 1.5, 0], LEFT)
        seen = ValueTracker(0)  # a number whose digits change cannot be faded in by FadeIn
        number.add_updater(lambda m: m.set_value(104.5 - 3.5 * lap()).next_to(unit, LEFT, buff=0.3).set_opacity(seen.get_value()))
        frame = Rectangle(4.0, 0.5).move_to([4.6, 0.5, 0]).set_stroke(GREY_A, 3).fix_in_frame()
        fill = Rectangle(4.0, 0.5).set_stroke(width=0).set_fill(P_COLOR, 0.8).fix_in_frame()
        fill.add_updater(
            lambda m: (
                m.set_width(4.0 * (1 - 0.0335 * lap()), stretch=True)
                .move_to(frame.get_left(), LEFT)
                .set_fill(opacity=0.8 * seen.get_value())
            )
        )
        loss = formula(R"3.5~\mathrm{GeV} \approx 3\%", 60, RED).move_to([4.5, -0.8, 0])
        each = caption("lost on every lap", 44).move_to([4.5, -1.6, 0])
        self.add(ball, beam)
        self.play(FadeIn(ring), FadeIn(cavity), appear(ball), on.animate.set_value(1), FadeIn(name), run_time=0.9)
        self.add(number, fill)
        self.play(FadeIn(unit), FadeIn(frame), seen.animate.set_value(1), run_time=0.6)
        self.upto(1, 5.6)
        self.play(FadeIn(loss), FadeIn(each), run_time=0.8)
        self.done(1.6)
        for m in (ball, beam, number, fill):
            m.clear_updaters()
        self.fade_flat()


class E29_Protect(ExtScene):
    def construct(self):
        self.train()
        self.quench()
        self.jaws()
        self.dump()
        self.graphite()

    def train(self):
        self.say("z5")
        self.look(-26, 72, 8.4, [0, 0, 0.55])

        def wagon(color):
            body = Prism(2.6, 1.0, 1.0, color=color, shading=SOFT).move_to([0, 0, 0.85])
            roof = Prism(2.5, 0.8, 0.1, color=GREY_C, shading=SOFT).move_to([0, 0, 1.4])
            panes = Group(
                *(
                    Prism(0.36, 0.03, 0.34, color=YELLOW_A, shading=(0, 0, 0)).move_to([dx, -0.52, 1.02])
                    for dx in (-0.9, -0.3, 0.3, 0.9)
                )
            )
            wheels = Group(
                *(
                    Disk3D(radius=0.19, color=GREY_B, shading=SOFT).rotate(PI / 2, RIGHT).move_to([dx, -0.48, 0.19])
                    for dx in (-0.85, -0.5, 0.5, 0.85)
                )
            )
            return Group(body, roof, panes, wheels)

        cars = Group(*(wagon(RED_E if i == 4 else BLUE_E).shift(2.8 * (i - 2) * RIGHT) for i in range(5)))
        rails = VGroup(*(Line([-14, y, 0], [14, y, 0]) for y in (-0.48, 0.48))).set_stroke(GREY_B, 3)
        ties = VGroup(*(Line([x, -0.75, 0], [x, 0.75, 0]) for x in np.arange(-14, 14.1, 0.7))).set_stroke(GREY_D, 3)
        cars.shift(19 * LEFT)
        self.add(ties, rails)
        facts = formula(R"400~\mathrm{t} \text{ at } 160~\mathrm{km/h} \approx 400~\mathrm{MJ}", 56, YELLOW).move_to([0, 3.1, 0])
        beam = formula(R"2500 \times 1.6 \cdot 10^{11} \times 6.8~\mathrm{TeV} \approx 400~\mathrm{MJ}", 52, RED).move_to(
            [0, -3.1, 0]
        )
        self.play(FadeIn(ties), FadeIn(rails), run_time=0.4)
        self.add(cars)
        T = self.left(1) - 1.1
        self.play(
            cars.animate.shift(19 * RIGHT),
            FadeIn(beam, time_span=(1.0, 1.8)),
            FadeIn(facts, time_span=(3.4, 4.2)),
            run_time=T,
            rate_func=rush_from,
        )
        self.upto(1, -0.45)
        self.fade_flat(0.45)

    def quench(self):
        """One stray proton warms one turn of the coil, and the warmth spreads."""
        theta = 50
        self.look(theta, 72, 6.6, across(theta, 1.9))
        self.glide(8, turn=30, far=1.35)
        size = 1.62 / 59.3  # the coil around one of the two pipes, enlarged
        solid = lambda q, color: extrude([[-0.85, *p] for p in size * np.concatenate([q, q[:1]])], 1.7, color)
        turns = Group(*(solid(q, BLUE_D) for q in coil_turns()))
        wedges = Group(*(solid(q, COPPER_D) for q in coil_wedges()))
        rng = np.random.default_rng(4)
        blob = rng.normal(0, 1, (300, 3)) * [0.5, 0.09, 0.09]
        beam = Swarm(blob, RED, 0.04, 0.12)

        def fly(m):
            """Each bunch fades in at the far end and leaves past the camera."""
            s = t.get_value() % 17
            m.put(blob + [s - 8.5, 0, 0]).show(min(s / 2, 1))

        pipe = tube(26.5 * size, 3.6, GREY_B, 0.1, 3)
        self.add(wedges, turns)
        self.play(FadeIn(wedges), FadeIn(turns), run_time=0.6)
        t = self.clock(6.5)
        beam.add_updater(fly)
        self.add(beam, pipe)
        self.play(FadeIn(pipe), run_time=0.5)
        cold = caption("superconducting", 50, BLUE).move_to([4.2, 1.5, 0])
        self.play(FadeIn(cold), run_time=0.6)
        hit = turns[2].get_center() + 0.6 * RIGHT
        dist = [get_norm(m.get_center() - hit) for m in turns]
        spread = ValueTracker(0)

        def warm(m):
            for turn, d in zip(m, dist):
                turn.set_color(interpolate_color(BLUE_D, RED, clip((spread.get_value() - d) / 0.5, 0, 1)))

        stray = Ball(0.07, YELLOW, 0.7)
        spark = Halo(hit[None], color=YELLOW, radius=0.01, opacity=0.7)
        small = caption("a few millijoules", 50, YELLOW).move_to([4.2, 0.4, 0])
        self.upto(1, 3.4)
        self.add(stray)
        self.play(
            UpdateFromAlphaFunc(stray, lambda m, a: m.put(interpolate(3.0 * LEFT, hit, a))),
            FadeIn(small),
            run_time=0.9,
            rate_func=linear,
        )
        self.remove(stray)
        self.add(spark)
        turns.add_updater(warm)
        gone = caption("no longer", 50, RED).move_to([4.2, -0.7, 0])
        self.play(
            UpdateFromAlphaFunc(spark, lambda m, a: m.set_radius(1.2 * there_and_back(a) + 0.001)),
            spread.animate(run_time=2.6).set_value(4.2),
            FadeIn(gone, time_span=(1.4, 2.2)),
            run_time=2.6,
        )
        self.upto(2, -0.45)
        for m in (turns, beam):
            m.clear_updaters()
        self.fade_flat(0.45)

    def jaws(self):
        self.look(-30, 80, 7.0)
        self.glide(7, tilt=-34, far=1.25)
        rng = np.random.default_rng(4)
        n, half = 2200, 7.5
        y, z = rng.normal(0, 0.13, n), rng.normal(0, 0.15, n)
        stray = rng.random(n) < 0.13
        z[stray] = rng.normal(0, 0.62, stray.sum())
        x0 = rng.uniform(0, 2 * half, n)
        t = self.clock(4.6)
        gap = ValueTracker(2.0)
        dead = np.zeros(n, bool)

        def fly(m):
            x = (x0 + t.get_value()) % (2 * half) - half
            dead[:] |= (np.abs(z) > gap.get_value()) & (np.abs(x) < 1.5)
            m.put(np.where(dead[:, None], AWAY, np.stack([x, y, z], 1)))

        beam = Swarm(np.stack([x0 - half, y, z], 1), RED, 0.038, 0.09).add_updater(fly)
        blocks = Group(*(Prism(3.0, 1.5, 1.3, color=GREY_D, shading=SOFT) for _ in range(2)))

        def close(m):
            for b, s in zip(m, (1, -1)):
                b.move_to([0, 0, s * (gap.get_value() + 0.65)])

        blocks.add_updater(close)
        self.add(blocks, beam)
        self.play(FadeIn(blocks), appear(beam), run_time=0.7)
        carbon = caption("carbon", 50, GREY_A).move_to([3.7, 2.9, 0])
        self.play(gap.animate.set_value(0.42), FadeIn(carbon), run_time=2.4)
        few = caption("a few mm", 50, YELLOW).move_to([-4.2, 1.7, 0])
        self.play(FadeIn(few), run_time=0.7)
        self.done(1.6)
        for m in (blocks, beam):
            m.clear_updaters()
        self.fade_flat()

    def dump(self):
        """Every bunch leaves the ring at the kicker the next time it gets there."""
        self.say("z6")
        c, R = np.array([-1.9, -0.4, 0]), 2.5
        self.look(-6, 56, 8.2, [0.6, 0.1, 0])
        self.glide(5, turn=28, far=1.2)
        top, lap = c + R * UP, TAU * R
        reach = 6.6
        ring = Circle(radius=R).move_to(c).set_stroke(GREY_B, 3).apply_depth_test()
        out = Line(top, top + reach * RIGHT).set_stroke(GREY_C, 2)
        kick = Group(*(Prism(0.8, 0.5, 0.12, color=YELLOW_D, shading=SOFT).move_to(top + s * 0.32 * OUT) for s in (1, -1)))
        target = Cylinder(radius=0.38, height=1.5, axis=RIGHT, color=GREY_D, shading=SOFT).move_to(top + (reach + 0.75) * RIGHT)
        cap = facing_disc(0.38, GREY_C, top + (reach - 0.0) * RIGHT)
        n = 90
        back = np.arange(n) / n * 0.93 * lap  # the last 7% of the lap is the gap in which the kicker comes on
        s, fired = ValueTracker(0), ValueTracker(1e9)

        def places():
            d = s.get_value() - back
            leave = lap * np.ceil((fired.get_value() - back) / lap)
            a = PI / 2 - d / R
            on_ring = c + R * np.stack([np.cos(a), np.sin(a), 0 * a], 1)
            gone = top + (d - leave)[:, None] * RIGHT
            return np.where((d < leave)[:, None], on_ring, np.where((d - leave < reach)[:, None], gone, AWAY))

        beam = Swarm(places(), RED, 0.065, 0.16).add_updater(lambda m: m.put(places()))
        k_lab = pointer(R"\text{kickers}", YELLOW, lambda: top + 1.15 * OUT, self.frame)
        d_lab = pointer(R"\text{dump}", GREY_A, lambda: top + (reach + 0.75) * RIGHT + 1.15 * OUT, self.frame)
        self.add(ring, out, kick, target, cap, beam)
        self.play(FadeIn(Group(ring, out, kick, target, cap)), appear(beam), FadeIn(k_lab), FadeIn(d_lab), run_time=0.7)
        speed = 7.5
        T = self.left(1) - 3.7
        laps = math.ceil(T * speed / lap)
        self.play(s.animate.set_value(laps * lap - 0.02), run_time=T, rate_func=linear)
        fired.set_value(laps * lap - 0.02)
        self.play(
            s.animate.set_value((laps + 1.5) * lap), *(k.animate.set_color(YELLOW) for k in kick), run_time=3.2, rate_func=linear
        )
        self.upto(1, -0.45)
        beam.clear_updaters()
        self.fade_flat(0.45)

    def graphite(self):
        theta = 52
        self.look(theta, 72, 7.0, across(theta, 1.4) + 0.5 * RIGHT)
        self.glide(6, turn=-30, far=1.35)
        R = 2.3
        body = Cylinder(radius=R, height=9, axis=RIGHT, color=GREY_E, shading=SOFT).shift(4.5 * LEFT)
        face = facing_disc(R, GREY_D, ORIGIN)
        go = ValueTracker(0)

        def curl(u):
            a, r = 0.55 * PI + 1.55 * TAU * u, 1.75 - 1.05 * u
            return np.stack([0 * u + 0.05, r * np.cos(a), r * np.sin(a)], -1)

        scar = VGroup(VMobject(), VMobject())

        def burn(m):
            pts = curl(np.linspace(0, max(go.get_value(), 0.004), 260))
            for line, col, w in zip(m, (ORANGE, YELLOW), (15, 5)):
                line.set_points_as_corners(pts).set_stroke(col, w)

        scar.add_updater(burn)
        spot = lambda: curl(np.array(go.get_value()))
        ray = VMobject().set_stroke(RED, 5, 0.8)
        ray.add_updater(lambda m: m.set_points_as_corners([spot(), spot() * [1, 0.4, 0.4] + 9 * RIGHT]))
        tip = Halo(np.zeros((1, 3)), color=WHITE, radius=0.55, opacity=0.8).add_updater(
            lambda m: m.set_points([spot() + 0.35 * RIGHT])
        )
        words = VGroup(
            caption("graphite", 52, GREY_A).move_to([4.7, 2.2, 0]), caption("under 0.1 ms", 52, YELLOW).move_to([4.7, 1.3, 0])
        )
        self.play(FadeIn(body), FadeIn(face), FadeIn(words[0]), run_time=0.7)
        self.add(scar, ray, tip)
        arrive = (FadeIn(m, time_span=(0, 0.3)) for m in (ray, tip))
        self.play(go.animate.set_value(1), *arrive, run_time=self.left() - 0.7, rate_func=linear)
        for m in (scar, ray, tip):
            m.clear_updaters()
        self.play(FadeOut(ray), FadeOut(tip), FadeIn(words[1]), run_time=0.6)
        self.done(1.7)
        self.fade_flat()
