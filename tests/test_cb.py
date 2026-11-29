"""Check the Cipher Bureau in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_cb.py        (after make)

The room is driven with the joystick, as a player would, and the model in
sims/cb_model.py is scrambled whenever the cartridge is. Each time the
cartridge has finished drawing, its alphabet must be the model's, its
count of every letter sent must be the model's, its twelve commonest
letters must be the model's in the model's order, and every dot of its
picture must be the model's: what was sent, the letters over the bars,
what each stood for, and the bars. The bars must be the same dots after
every scramble.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import cb_model as cm               # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-security-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-security-lab.sym")
ITEM = 4                            # the Cipher Bureau's place on the menu, from 0


def text_dots(lines):
    lit = set()
    for row, text in zip(cm.ROWS, lines):
        for c, ch in enumerate(text):
            for y, bits in enumerate(G[ch]):
                lit |= {(4 * c + x, row + y) for x, b in enumerate(bits) if b == "#"}
    return lit


class Room:
    def __init__(self):
        self.lab = Lab(ROM, SYM)
        self.model = None
        self.r = []
        self.bars = None            # the bars' dots the first time, to compare every later time with
        self.same = True

    def z(self, name, i=0):
        return self.lab.z(name, i)

    def busy(self):
        return self.z("KPH") or self.z("KSTAT") or self.z("KDL") or self.z("KBX") != 12

    def fire(self):
        """A press of fire. The cartridge takes it only if the last scramble's work is done."""
        if not self.z("KPH"):
            self.model.scramble()
        self.lab.press(fire=True)

    def drawn(self, what):
        for _ in range(600):
            if not self.busy():
                break
            self.lab.frame()
        m = self.model
        bad = []
        if [self.z("KKEY", i) for i in range(26)] != m.key:
            bad.append("the alphabet is not the model's")
        if [self.z("KCNT", i) & 0x7F for i in range(26)] != m.counts():
            bad.append("the counts of the letters sent are not the model's")
        if [self.z("KTOP", i) for i in range(12)] != m.top():
            bad.append("the twelve commonest are not the model's")
        if "".join(chr(self.z("KN", i)) for i in range(3)) != f"{m.n:03d}":
            bad.append("the count of scrambles is not the model's")
        want = m.lines()
        bad += [f"row {row} reads {self.lab.text(row, G)!r}, the model's {text!r}"
                for row, text in zip(cm.ROWS, want) if self.lab.text(row, G) != text]
        lit, should = self.lab.picture(), m.dots() | text_dots(want)
        if lit != should:
            bad.append(f"{len(lit ^ should)} dots differ from the model's, such as {sorted(lit ^ should)[:4]}")
        bars = {(x, y) for x, y in lit if 8 <= y <= cm.BAR_BASE}
        if self.bars is None:
            self.bars = bars
        self.same &= bars == self.bars
        if self.z("cur") != 0xFF:
            bad.append("the cursor shows")
        self.r.append((not bad, f"{what} ({want[0]!r}, {want[1].strip()!r}): every dot is the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))


def main():
    g = Room()
    lab, r = g.lab, g.r
    lab.frames(40)
    for _ in range(ITEM):
        lab.press("D")
    rooms = [lab.text(row, G).rstrip() for row in (24, 32, 40, 48)]
    r.append((rooms == ["> THE CIPHER BUREAU", "", "", ""], f"the menu's second page: {rooms}"))
    lab.press(fire=True)
    lab.frames(40)
    r.append((lab.z("room") == 6 and lab.text(0, G) == "   THE CIPHER BUREAU    " and lab.text(64, G) == "THE LETTERS, COUNTED.   ",
              f"its fifth room opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(64, G).strip()!r}"))
    lab.press(fire=True)                             # fire: into the room
    g.model = cm.Bureau()
    g.drawn("into the room, nothing scrambled")

    for i in range(4):
        g.fire()
        g.drawn(f"scramble {i + 1}")
    g.fire()                                         # a second press before the first is done counts for nothing
    lab.frames(2)
    g.fire()
    g.drawn("fire twice in a hurry: one scramble")
    lab.press(reset=True)
    g.model.fresh()
    g.drawn("RESET: the message itself again")
    g.fire()
    g.drawn("and the first scramble again")

    rnd = random.Random(1977)
    for i in range(24):
        g.fire()
        lab.frames(rnd.choice((0, 3, 10, 40, 90)))
        if i % 6 == 5:
            g.drawn(f"after {i + 1} more presses, any way")
    r.append((g.same and len(g.bars) == 6 * sum(sorted(cm.Bureau().counts(), reverse=True)[:12]),
              f"the bars were the same {len(g.bars)} dots every time"))

    lab.finish(r)
    for ok, text in cm.checks():
        r.append((ok, text))
    report(r)


if __name__ == "__main__":
    main()
