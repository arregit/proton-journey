"""Voiceover script. Each line is split at "|" into beats that scenes.py can sync to."""

NARRATION = {
    # Hook
    "h1": "Under the countryside near Geneva, there's a ring twenty-seven kilometers around. | And inside it, protons are running laps. Eleven thousand of them, every second.",
    "h2": "Suppose you raced one of those protons against a beam of light. | After one full second, the light has covered about three hundred thousand kilometers. | And the proton? It's behind by about three meters.",
    "h3": "So here's the question. Suppose I hand you a single proton, sitting still. How would you get it going that fast?",
    "h4": "What I love about this question is that, to answer it, you only ever get to use one equation. | A charged particle feels a push from an electric field, E. | And, if it's already moving, it feels a sideways push from a magnetic field, B. | That's the whole toolbox. The rest is using it cleverly.",
    # Push
    "p1": "Start with the electric field. Take two metal plates, and put a voltage across them. | A proton dropped into the gap gets pushed from one side to the other, and it comes out with more energy than it had.",
    "p2": "How much more? Just its charge, times the voltage. | Cross a gap of one volt, and you gain one electron volt.",
    "p3": "The protons in the Large Hadron Collider carry almost seven trillion electron volts. | So, just build a battery with seven trillion volts, right?",
    "p4": "The trouble is that long before that, somewhere in the tens of millions of volts, whatever is holding the two sides apart gives up, | and you get lightning.",
    "p5": "So here's a better idea. Take a modest voltage, and reuse it. Bend the path into a loop, and send the proton through the same gap again and again.",
    "p6": "But with a constant voltage, this can't work. Whatever energy the proton gains crossing the gap, the field outside the gap takes back on the way around. | It's like a staircase. You can't walk in a circle, and be going downhill the whole way.",
    "p7": "The way out is timing. Change the voltage, while the particle is somewhere else.",
    # Linac
    "l1": "Here's one way to do that. Line up a row of hollow metal tubes, and connect them, alternately, to the two sides of an oscillating voltage. | Inside a tube, there's no electric field at all, so the proton just coasts. The only pushes happen in the gaps.",
    "l2": "So watch the rhythm. The proton crosses a gap while the field points forward. Then it hides inside a tube, while the field flips. And by the time it comes out, the field is pointing forward again.",
    "l3": "Notice that the tubes have to get longer. The proton is speeding up, but the beat stays the same, | so in each half cycle, it covers more ground.",
    "l4": "Modern machines mostly swap the tubes for metal cavities, filled with radio waves. But it's the same idea. You're surfing a wave.",
    # Speed limit
    "s1": "Now, there's a catch. At first, adding energy makes the proton faster. | But as it closes in on the speed of light, the curve flattens out. The energy can keep climbing forever. The speed can't.",
    "s2": "A proton entering the LHC is already at ninety nine point nine nine nine eight percent of the speed of light. | The machine then multiplies its energy by fifteen, and the proton gains a measly two parts in a million of extra speed.",
    "s3": "So by the end, what you're really adding isn't speed. It's energy, and momentum.",
    # Bend
    "b1": "Next, we need that loop. And this is where the magnetic field comes in. | Its force is always perpendicular to the velocity. So it never speeds the proton up, or slows it down. It only turns it.",
    "b2": "A force that's always sideways, with a constant strength, makes a circle. | Set it equal to the force that circular motion demands, | cancel the velocity, and you're left with a remarkably simple rule. Momentum equals charge, times field, times radius.",
    "b3": "Now, look at what that means. Every push adds momentum. So if the field stays fixed, the circle has to grow, and the proton spirals outward. | That's a cyclotron.",
    "b4": "But for our proton, that would take a single magnet more than five kilometers wide. | So, turn it around. Keep the radius fixed, and raise the magnetic field, exactly in step with the momentum. | That's a synchrotron.",
    "b5": "At the LHC, the magnets top out around eight tesla. | Put in the numbers, and out comes a bending radius of two point eight kilometers. The strength of your magnets sets the size of your machine.",
    "b6": "And each lap only adds about half a million electron volts. But at eleven thousand laps a second, you reach the top in twenty minutes.",
    # Phase stability
    "t1": "So on paper, we're done. Push, bend, repeat. | Except, I've been talking about one perfect proton. A real beam comes in bunches of a hundred billion, and no two are quite alike. | After millions of laps, shouldn't every tiny error pile up?",
    "t2": "Let's look at the timing. Here's the voltage in the cavity, as time goes by. | The ideal proton arrives right here, on every lap, and gets exactly the push it needs.",
    "t3": "Now take one with slightly too much energy. It's already moving at essentially the speed of light, so it doesn't get around any faster. | What it does do is swing a little wider through the magnets, take a longer path, and show up late. | And on this side of the wave, late means a smaller push.",
    "t4": "A proton with too little energy does the opposite. It cuts the corner, shows up early, and gets a bigger push. | So the errors don't pile up. They correct themselves.",
    "t5": "Let's watch that happen to a whole cloud of protons. Horizontally, how late each one is. Vertically, how much extra energy it has. | Every dot follows the same two rules, lap after lap.",
    "t6": "The ones near the middle swirl around the ideal particle, without ever drifting away. The ones too far out get lost. | And that's why a beam comes in bunches. The wave itself does the herding.",
    # Focusing
    "f1": "So that takes care of errors along the beam. But what about sideways? A proton that's off by even a tiny angle would hit the wall long before finishing a lap. | We need a lens.",
    "f2": "The natural choice is a magnet with four poles. At the center, the field is zero. Further out, it gets stronger. So the further a proton strays, the harder it gets pushed back.",
    "f3": "But there's a cruel twist. Maxwell's equations insist that if this magnet squeezes the beam horizontally, | it has to stretch it vertically. Focus one direction, and you always defocus the other.",
    "f4": "It looks hopeless. Pair a focusing lens with an equally strong defocusing one, and surely the two cancel. | But they don't. Follow this proton. By the time it reaches the second lens, it's closer to the axis, where the push is weaker. So the squeeze wins.",
    "f5": "Now swap the order. The first lens throws the proton outward, | right to where the focusing is strongest. And the squeeze wins again.",
    "f6": "So just alternate them, all the way around the ring. | The beam breathes in and out, but it stays together, horizontally and vertically, at the same time.",
    # Whole machine
    "c1": "And now, you can read the whole machine. It starts with a bottle of hydrogen, and a linear accelerator. | Then, a chain of bigger and bigger rings, each one handing its beam to the next. | All the way up to the LHC. And in every ring, cavities push, magnets bend, and lenses focus.",
    "c2": "One last trick. Smash your beam into something at rest, and most of the energy is wasted, just carrying the debris forward. | Collide two beams head on, and all of it is available. For the LHC, that's a factor of more than a hundred.",
    "c3": "And in that instant, energy can turn into mass. Particles appear that weren't there before. | That's how, in twenty twelve, we found the Higgs boson.",
    # Outro
    "o1": "If there's one thing to take away, I think it's this. The hard part was never pushing a particle. It was keeping hundreds of trillions of them, each slightly off, together for hundreds of millions of laps. | And the answer wasn't to demand perfection. It was to arrange the forces, so that the mistakes fix themselves.",
}


def beats(key: str) -> list[str]:
    return [b.strip() for b in NARRATION[key].split("|")]
