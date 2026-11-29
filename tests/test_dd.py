"""Check Detection Dial in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_dd.py        (after make)

The room is driven with the joystick, as a player would. The model in
sims/dd_model.py is given the same pushes, and after every frame the
cartridge's detector, threshold, attacks caught and alerts must be the
model's. Whenever the cartridge has caught up with its drawing, every dot
of its picture must be the model's: the bars, the three pins, the shade
under what is alerted on, and four lines of numbers, which the console
divides out for itself.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import dd_model as dm               # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-security-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-security-lab.sym")
ITEM = 3                            # Detection Dial's place on the menu, from 0


def text_dots(lines):
    lit = set()
    for row, text in zip(dm.ROWS, lines):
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
        self.held = ("", False, False)

    def z(self, name, i=0):
        return self.lab.z(name, i)

    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        m.frame(stick, new[0], new[1], new[2])
        mine = (self.z("VDET"), self.z("VT"), self.z("VPRE"), self.z("VHELD"), self.z("VCAU"), self.z("VAL") + 256 * self.z("VAL", 1))
        theirs = (m.det, m.t, m.pre, m.held, dm.caught(m.det, m.t), dm.alerts(m.det, m.t))
        if mine != theirs and self.wrong is None:
            names = ("detector", "threshold", "preset", "held", "caught", "alerts")
            self.wrong = f"frame {self.lab.n}: " + "; ".join(f"{n} {a}, the model's {b}" for n, a, b in zip(names, mine, theirs) if a != b)

    def press(self, stick="", fire=False, reset=False):
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def frames(self, n, stick=""):
        for _ in range(n):
            self.frame(stick)

    def ok(self, what):
        self.r.append((self.wrong is None, what + ": the model's, every frame" + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None

    def drawn(self, what):
        for _ in range(400):
            if not (self.z("VCLR") or self.z("VDL") or self.z("VSTEP") or self.z("VPIN")
                    or self.z("VSH") != self.z("VT") or self.z("VDX") != 96):
                break
            self.frame()
        m = self.model
        want = m.lines()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
               for row, text in zip(dm.ROWS, want) if self.lab.text(row, G) != text]
        lit, should = self.lab.picture(), m.dots() | text_dots(want)
        if lit != should:
            bad.append(f"{len(lit ^ should)} dots differ from the model's, such as {sorted(lit ^ should)[:4]}")
        if self.z("cur") != 79 - dm.BALL_Y:
            bad.append(f"the cursor is on row {79 - self.z('cur')}")
        self.r.append((not bad, f"{what} ({want[0].strip()}): every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    lab.frames(40)
    for _ in range(ITEM):
        lab.press("D")
    lab.press(fire=True)
    lab.frames(40)
    r.append((lab.z("room") == 5 and lab.text(0, G) == "     DETECTION DIAL     " and lab.text(64, G) == "FIRE: THREE TO TRY.     ",
              f"the menu's fourth room opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(64, G).strip()!r}"))
    lab.frame(fire=True)                             # fire: into the room
    g.held = ("", True, False)
    r.append((lab.z("VST") == 1, "fire, and the room starts"))
    g.model = dm.Dial()
    g.frames(5)
    g.drawn("the good detector at score 60")

    g.press(fire=True)                               # the three thresholds fire gives
    g.drawn("fire: catch everything")
    r.append((g.model.lines()[:3] == ["ALERTS  3659  CAUGHT 3/3", "REAL: 1 IN  1220 ALERTS ", "ANALYSTS TO READ:  30.5 "],
              "3,659 alerts, one real one in 1,220, and 30.5 analysts to read them"))
    g.press(fire=True)
    g.drawn("fire: a queue one analyst can read")
    g.press(fire=True)
    g.drawn("fire: a quiet life")
    g.press("U")                                     # the best detector, and the basic one
    g.press(fire=True)
    g.drawn("the best detector, catching everything")
    r.append((g.model.lines()[2] == "ANALYSTS TO READ:   6.1 ", "still 6.1 analysts"))
    g.press("D")
    g.press("D")
    g.press(fire=True)
    g.drawn("the basic detector, a queue one analyst can read")
    r.append((g.model.lines()[1] == "REAL: NONE OF THEM      ", "and none of the three is in it"))
    g.ok("fire, and the three detectors")

    g.frames(60, "L")                                # the stick held: it repeats
    g.frames(2)
    g.drawn("the stick held left for a second")
    g.frames(260, "R")
    g.frames(2)
    r.append((g.model.t == dm.T_MAX, "held right, it stops at 100"))
    g.drawn("at 100")
    g.frames(260, "L")
    g.frames(2)
    r.append((g.model.t == dm.T_MIN, "held left, it stops at 5"))
    g.drawn("at 5")
    g.press(reset=True)
    g.drawn("RESET")
    g.ok("the stick held to both ends, RESET")

    rnd = random.Random(1977)
    for i in range(240):
        k = rnd.random()
        if k < 0.15:
            g.press(fire=True)
        elif k < 0.3:
            g.press(rnd.choice("UD"))
        elif k < 0.33:
            g.press(reset=True)
        else:
            g.frames(rnd.choice((1, 2, 3, 5, 13, 14, 20, 40)), rnd.choice("LR"))
            g.frames(rnd.randrange(1, 4))
        if i % 60 == 59:
            g.drawn(f"after {i + 1} random pushes")
    g.ok("240 random pushes")

    lab.finish(r)
    for ok, text in dm.checks():
        r.append((ok, text))
    report(r)


if __name__ == "__main__":
    main()
