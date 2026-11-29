"""Check Rule Order in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_ro.py        (after make)

The room is driven with the joystick, as a player would. The model in
sims/ro_model.py is given the same pushes, and after every frame the
cartridge's variables must be the model's: the order of the rules, the
marker, what each kind of traffic gets, which rules were reached, and the
packet's place and clock. Whenever the cartridge has caught up with its
drawing, every dot of its picture must be the model's thirteen lines of
text, and the packet must be on the line the model says.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import ro_model as rm               # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-security-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-security-lab.sym")
ITEM = 2                            # Rule Order's place on the menu, from 0


def dots(lines):
    """The dots of lines of text, as the kit draws them: a character is 3 wide, 4 apart."""
    lit = set()
    for row, text in zip(rm.ROWS, lines):
        for c, ch in enumerate(text):
            for y, bits in enumerate(G[ch]):
                lit |= {(4 * c + x, row + y) for x, b in enumerate(bits) if b == "#"}
    return lit


class Room:
    def __init__(self):
        self.lab = Lab(ROM, SYM)
        self.model = None
        self.r = []
        self.wrong = None
        self.held = ("", False)

    def z(self, name, i=0):
        return self.lab.z(name, i)

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), reset and not self.held[1])
        self.held = (stick, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        m.frame(new[0], fire, new[1])
        got, used = rm.evaluate(m.order)
        right, unused = rm.score(m.order)
        mine = ([self.z("RORD", i) for i in range(6)], self.z("RSEL"), self.z("RCARRY") == 0x80,
                self.z("RTF"), self.z("RTI"), self.z("RTT"), self.z("RHIT") != 0,
                [self.z("RGOT", i) for i in range(5)], {i for i in range(6) if self.z("RUSED") >> i & 1},
                self.z("RRIGHT"), self.z("RUNUSED"))
        theirs = (m.order, m.sel, m.carry, m.tf, m.ti, m.tt, m.hit, got, used, right, unused)
        if mine != theirs and self.wrong is None:
            names = ("order", "marker", "carried", "traffic", "place", "clock", "stopped", "gets", "reached", "right", "unused")
            diff = [f"{n} {a}, the model's {b}" for n, a, b in zip(names, mine, theirs) if a != b]
            self.wrong = f"frame {self.lab.n}: " + "; ".join(diff)

    def press(self, stick="", fire=False, reset=False):
        """A push of the stick for 3 frames, then 3 let go. Fire, if held, stays held."""
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame("", fire)

    def frames(self, n, fire=False):
        for _ in range(n):
            self.frame("", fire)

    def ok(self, what):
        self.r.append((self.wrong is None, what + ": the model's, every frame" + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None

    def drawn(self, what):
        for _ in range(200):
            if not (self.z("RCLR") or self.z("RDL") or self.z("RDL", 1) or self.z("RSTEP")):
                break
            self.frame()
        want = self.model.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(rm.ROWS, want) if self.lab.text(row, G) != text]
        lit = self.lab.picture()
        if lit != dots(want):
            bad.append(f"{len(lit ^ dots(want))} dots differ from the model's text, such as {sorted(lit ^ dots(want))[:4]}")
        if self.z("cur") != 79 - (rm.ROWS[self.model.ti] + rm.BALL_DY):
            bad.append(f"the packet is on row {79 - self.z('cur')}, the model's {rm.ROWS[self.model.ti] + rm.BALL_DY}")
        self.r.append((not bad, what + ": every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    lab.frames(40)
    for _ in range(ITEM):
        lab.press("D")
    lab.press(fire=True)
    lab.frames(40)
    r.append((lab.z("room") == 4 and lab.text(0, G) == "       RULE ORDER       " and lab.text(64, G) == "DOWN: MOVE THAT RULE.   ",
              f"the menu's third room opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(64, G).strip()!r}"))
    lab.frame(fire=True)                             # fire: into the room
    r.append((lab.z("RST") == 1, "fire, and the room starts"))
    g.model = rm.Rules()
    g.frames(2, fire=True)
    g.frames(3)
    g.drawn("the starting order (3 of 5, three rules never reached)")
    r.append((lab.text(74, G) == "RIGHT: 3 OF 5  UNUSED: 3", f"its last line: {lab.text(74, G)!r}"))

    g.frames(600)                                    # the packets, each kind of traffic in turn
    g.ok("600 frames of packets going down the list")
    g.drawn("after them")

    g.press("D")                                     # carry the catch-all from third place to last
    g.press("D")
    for _ in range(3):
        g.press("D", fire=True)
    g.drawn("the catch-all carried to the bottom, fire still held")
    g.frames(4)
    g.drawn("and let go")
    r.append((tuple(g.model.order) == (rm.PC4, rm.PC2, rm.PC3, rm.IN, rm.OUT, rm.ANY) and lab.text(74, G) == "RIGHT: 5 OF 5  UNUSED: 1",
              f"solved, and the catch-all is never reached: {lab.text(74, G)!r}, {lab.text(30, G)!r}"))

    for _ in range(5):                               # and to the top: everything else dies
        g.press("U", fire=True)
    g.frames(4)
    g.drawn("the catch-all carried to the top")
    r.append((lab.text(74, G) == "RIGHT: 2 OF 5  UNUSED: 5", f"catch-all first: {lab.text(74, G)!r}"))
    g.press("U")                                     # the ends: nothing moves past them
    g.press("U", fire=True)
    g.frames(4)
    for _ in range(7):
        g.press("D")
    g.drawn("the marker walked off both ends")
    g.press(reset=True)
    g.frames(4)
    g.drawn("RESET: the starting order")
    g.ok("carrying rules, the ends, RESET")

    rnd = random.Random(1977)
    fire = False
    for i in range(400):
        k = rnd.random()
        if k < 0.25:
            fire = not fire
        if k > 0.99:
            g.press(reset=True, fire=fire)
        else:
            g.press(rnd.choice("UD"), fire=fire)
        if rnd.random() < 0.2:
            g.frames(rnd.randrange(1, 30), fire=fire)
        if i % 80 == 79:
            fire = False
            g.frames(2)
            right, unused = rm.score(g.model.order)
            g.drawn(f"after {i + 1} random pushes ({right} of 5 right, {unused} unused)")
    g.ok("400 random pushes")

    lab.finish(r)
    for ok, text in rm.checks():
        r.append((ok, text))
    report(r)


if __name__ == "__main__":
    main()
