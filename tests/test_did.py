"""Check Defence in Depth in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_did.py        (after make)

The game is driven with the joystick, as a player would. The model in
sims/did_model.py is given the same pushes, and after every frame the
cartridge's variables must be the model's: the gaps, the controls, the
cursor, the attacker, the detection clock and the dice. Whenever the
cartridge has caught up with its drawing, its walls, gauges and text must
be the model's too, and so must the picture: the 6507 model draws
nothing, so the playfield is worked out from every write to the TIA and
the cycle it lands on, which also checks the kernel's timing.

Covered: a fresh board and an attack on it; choosing, placing and taking
out controls; a board left well spread; a wall sealed and probed, over
25 attacks; all five verdicts; every gap plugged; RESET; 3,600 frames of
random pushes; the sound registers in every frame, and quiet after SELECT. Then the room's
moment as numbers, from the model. Every frame 262 lines, no read or
write out of bounds, the stack clear of the variables.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import vcs                          # noqa: E402
import did_model as dm              # noqa: E402

REG = vcs.TIA_REG
WALL_COL = (0xB6, 0x86, 0x66)


class Game:
    def __init__(self):
        self.lab = Lab(os.path.join(ROOT, "build", "hands-on-security-lab.bin"),
                       os.path.join(ROOT, "build", "hands-on-security-lab.sym"))
        self.model = None
        self.r = []
        self.held = ("", False, False)
        self.wrong = None               # the first frame the variables differed, and how
        self.xk = None                  # where a missile lands for a strobe: found once, then held to
        self.attacks = []
        self.places, self.misplaced = set(), []
        self.heard, self.unheard = set(), None

    def z(self, name, i=0):
        return self.lab.z(name, i)

    # ---- one frame, and the model kept beside it ---------------------------
    def frame(self, stick="", fire=False, reset=False):
        was = self.z("DST") if self.model else None
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        if self.model is None:
            return
        if was == dm.ATTACK:
            self.model.frame()
        elif any(new):
            self.model.press(*new)
        self.hear()                         # the model's sound first: it moves its effect on a frame
        self.compare()

    def press(self, stick="", fire=False, reset=False):
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def run(self, n):
        for _ in range(n):
            self.frame()

    def state(self):
        """The cartridge's variables, as the model names them."""
        z = self.z
        cw = z("DCW")
        s = {"state": z("DST"), "gap": [z("DGAP", i) for i in range(14)], "plug": [z("DPLUG", i) for i in range(14)],
             "cw": cw, "ax": z("DAX"), "ay": z("DAY"), "phase": z("DPH"), "level": z("DLV"), "clock": z("DCLK"),
             "rng": z("DRNG", 1) << 8 | z("DRNG"), "won": z("DWON"), "lost": z("DLOST"),
             "sfx": z("DSI"), "sage": z("DSA")}
        if cw:
            s["cg"] = z("DCG") - dm.FIRST[cw - 1]
        if s["state"] == dm.CHOOSE:
            s["csel"] = z("DCS")
        if s["state"] in (dm.ATTACK, dm.OVER):
            f = z("DFL")
            s["poke"], s["probing"], s["failed"] = bool(f & 1), bool(f & 2), bool(f & 4)
            s["d0"] = z("DD0")
            s["ticks"] = z("DTICK")
            if s["phase"] in (dm.MOVE, dm.DROP, dm.POKE):
                s["tgt"] = z("DTG") - dm.FIRST[s["level"]]
                s["tx"] = z("DTX")
                s["fast"] = bool(f & 8)
        return s

    def compare(self):
        if self.wrong:
            return
        got = self.state()
        bad = {k: (v, getattr(self.model, k)) for k, v in got.items() if getattr(self.model, k) != v}
        if bad:
            self.wrong = f"frame {self.lab.n}: " + ", ".join(f"{k} is {a}, the model's {b}" for k, (a, b) in bad.items())

    def hear(self):
        """This frame's sound against the model's. A volume of 0 is silence,
        whatever the other two registers hold."""
        t = self.lab.m.tia
        for n, want in enumerate(self.model.sound()):
            got = tuple(t[REG[f"AUD{k}{n}"]] for k in "CFV")
            if (got[2] or want[2]) and got != want:
                self.unheard = self.unheard or f"frame {self.lab.n}: channel {n} is {got}, the model's {want}"
            if got[2]:
                self.heard.add((n,) + got[:2])

    def same(self, what):
        self.r.append((self.wrong is None, f"{what}: every variable the model's, every frame"
                       + (f". NOT: {self.wrong}" if self.wrong else "")))

    # ---- what is drawn -------------------------------------------------------
    def settle(self):
        """Run until the cartridge has drawn all it has to."""
        for _ in range(40):
            if self.z("DDIRTY") == 0:
                return
            self.frame()

    def kernel(self):
        """One frame with every TIA write logged. -> the playfield as 128 rows
        of 40 blocks, the lines each missile is on, where each missile is,
        the playfield's colour in each line, and the cycles PF1 and PF2 are
        written on in the walls' lines."""
        m = self.lab.m
        m.writes, m.logging = [], True
        self.frame()
        m.logging = False
        first = next(line for line, c, reg, v, pc in m.writes if reg == REG["CTRLPF"] and v == 0x11) + 1
        val = {REG[k]: 0 for k in ("PF0", "PF1", "PF2", "ENAM0", "ENAM1", "COLUPF")}
        byline = {}
        strobe, hm, pos = {}, {}, {}
        for line, c, reg, v, pc in m.writes:
            if reg in val:
                byline.setdefault(line - first, []).append((3 * c, reg, v))
            for n in (0, 1):
                if reg == REG[f"HMM{n}"]:
                    hm[n] = (v >> 4) - (16 if v & 0x80 else 0)
                if reg == REG[f"RESM{n}"]:
                    strobe[n] = c
        for n in strobe:
            pos[n] = 3 * strobe[n] - hm[n]
        rows, on, colour, when = [], ([], []), [], {"PF1": set(), "PF2": set()}
        for y in range(128):
            ev = sorted(byline.get(y, []))
            row = []
            for k in range(40):
                while ev and ev[0][0] < 68 + 4 * k:         # a write shows in the blocks that start after it lands
                    _, reg, v = ev.pop(0)
                    val[reg] = v
                if k == 0:
                    colour.append(val[REG["COLUPF"]])
                    for n in (0, 1):
                        if val[REG[f"ENAM{n}"]] & 2:
                            on[n].append(y)
                p0, p1, p2 = val[REG["PF0"]], val[REG["PF1"]], val[REG["PF2"]]
                row.append(dm.pf_row(p0, p1, p2, p2, p1)[k])
            for _, reg, v in ev:
                val[reg] = v
            rows.append(row)
            if any(w <= y < w + dm.WALL_LINES for w in dm.L_WALL):
                for clk, reg, v in byline.get(y, []):
                    for name in when:
                        if reg == REG[name]:
                            when[name].add(clk // 3)
        return rows, on, pos, colour, when

    def drawn(self, what):
        """The walls, the gauges, the text and the picture against the model."""
        for _ in range(12):                 # a frame with nothing left to draw at its end
            self.settle()
            rows, on, pos, colour, when = self.kernel()
            if self.z("DDIRTY") == 0:
                break
        mo = self.model
        z = self.z
        walls = [z("DWT", i) for i in range(12)], [z("DWB", i) for i in range(12)]
        ok = walls == (mo.walls(True), mo.walls(False))
        detail = [] if ok else ["the walls' bytes differ"]
        if [z("DCIA", i) for i in range(3)] != [2 * v for v in mo.cia()]:
            detail.append(f"the gauges are {[z('DCIA', i) for i in range(3)]}, the model's doubled {[2 * v for v in mo.cia()]}")
        text = self.lab.text(64, G), self.lab.text(72, G)
        if text != mo.lines():
            detail.append(f"the text is {text}, the model's {mo.lines()}")
        want = mo.playfield()
        bad = [y for y in range(128) if rows[y] != want[y]]
        if bad:
            detail.append(f"the playfield differs in lines {bad[:8]}")
        att, cur = mo.missiles()
        if on[0] != att[0]:
            detail.append(f"the attacker is on lines {on[0]}, the model's {att[0]}")
        if on[1] and (cur is None or on[1] != cur[0]):
            detail.append(f"the cursor is on lines {on[1]}, the model's {cur and cur[0]}")
        if self.xk is None:
            self.xk = att[1] - pos[0]       # the home place is measured in a second emulator: 78
        if pos[0] + self.xk != att[1]:
            detail.append(f"the attacker is at {pos[0] + self.xk}, the model's {att[1]}")
        if cur and pos[1] + self.xk != cur[1]:
            detail.append(f"the cursor is at {pos[1] + self.xk}, the model's {cur[1]}")
        if [colour[w] for w in dm.L_WALL] != list(WALL_COL):
            detail.append("a wall is the wrong colour")
        if not (when["PF2"] <= {15, 25, 48} and when["PF1"] <= {9, 19, 54}):
            detail.append(f"a wall's playfield is written at the wrong cycle: PF1 {sorted(when['PF1'])}, PF2 {sorted(when['PF2'])}")
        self.r.append((not detail, f"{what}: walls, gauges, text and the picture are the model's"
                       + (". NOT: " + "; ".join(detail) if detail else "")))

    def attack(self):
        """From the launch to the end, with the attacker's missile checked
        against DAX in every frame. -> the model's verdict."""
        m = self.lab.m
        frames = 0
        while self.z("DST") == dm.ATTACK and frames < 1000:
            m.writes, m.logging = [], True
            self.frame()
            m.logging = False
            frames += 1
            c = [c for line, c, reg, v, pc in m.writes if reg == REG["RESM0"]][-1]
            h = [v for line, c, reg, v, pc in m.writes if reg == REG["HMM0"] and v][-1:] or [0]
            x = 3 * c - ((h[0] >> 4) - (16 if h[0] & 0x80 else 0)) + self.xk
            self.places.add(x)
            if x != self.z("DAX"):
                self.misplaced.append((self.lab.n, x, self.z("DAX")))
        self.attacks.append(self.model.verdict())
        return self.model.verdict()

    # ---- the stick, by what is wanted ---------------------------------------------
    def goto(self, w, i=None):
        """The cursor to wall w (0: the attacker), gap i."""
        while self.z("DCW") < w:
            self.press("D")
        while self.z("DCW") > w:
            self.press("U")
        if w and i is not None:
            while self.z("DCG") < dm.FIRST[w - 1] + i:
                self.press("R")
            while self.z("DCG") > dm.FIRST[w - 1] + i:
                self.press("L")

    def plug(self, w, i, turns=0):
        self.goto(w, i)
        if not self.z("DPLUG", dm.FIRST[w - 1] + i):
            self.press(fire=True)
            for _ in range(turns):
                self.press("R")
            self.press(fire=True)

    def unplug(self, w, i):
        self.goto(w, i)
        if self.z("DPLUG", dm.FIRST[w - 1] + i):
            self.press(fire=True)

    def launch(self):
        self.goto(0)
        self.press(fire=True)
        v = self.attack()
        self.settle()
        return v


def main():
    g = Game()
    lab, r = g.lab, g.r
    lab.frames(40)
    lab.press(fire=True)
    lab.frames(40)
    r.append((lab.z("room") == 1 and lab.text(0, G) == "    DEFENCE IN DEPTH    ",
              f"the menu opens the help page: {lab.text(0, G).strip()!r} ... {lab.text(64, G).strip()!r}"))
    lab.press(fire=True)
    for _ in range(40):
        lab.frame()
    r.append((lab.z("room") == 2 and lab.z("DST") == dm.EDIT, "fire again: the game"))
    g.model = dm.Did()
    g.compare()
    g.same("a fresh board")
    g.drawn("the first board, the cursor on the attacker")
    print("the first board:\n" + g.model.show())

    # ---- an attack on it, nothing plugged
    g.places, g.misplaced = set(), []
    g.press(fire=True)
    v = g.attack()
    g.same("an attack on the open board")
    g.drawn(f"after it ({dm.VERDICTS[v]})")
    g.press(fire=True)                      # back to the board
    g.drawn("back to the same board")

    # ---- choosing, placing, taking out
    g.goto(1, 1)
    g.drawn("the cursor on an open gap of wall 1")
    g.press(fire=True)
    g.drawn("choosing: the first control on offer")
    g.press("R"); g.press("R"); g.press("L")
    g.drawn("the next one")
    g.press(fire=True)
    g.drawn("placed")
    g.press(fire=True)
    g.drawn("and taken out")
    g.press(fire=True); g.press("L"); g.press("U")
    g.drawn("offered, and refused")

    # ---- a board left well spread: wall 1 open on the left, wall 2 on the right, wall 3 on the left
    for w, gaps in ((1, (1, 2, 3, 4)), (2, (0, 1, 2)), (3, (2, 3))):
        for k, i in enumerate(gaps):
            g.plug(w, i, k % 3)
    g.same("nine controls placed with the stick")
    g.drawn("a board left well spread")
    print("left well spread:\n" + g.model.show())
    for k in range(3):
        v = g.launch()
        if k == 0:
            g.drawn(f"after an attack on it ({dm.VERDICTS[v]})")
        g.press(fire=True)
    g.same("three attacks on it")

    # ---- one gap nearer: sometimes caught, sometimes not
    g.unplug(2, 2)
    for k in range(6):
        g.launch()
        g.press(fire=True)
    g.same("six attacks with one more gap open")

    # ---- a sealed wall: every gap of wall 1 plugged, and the way behind it open
    for w, n in ((2, 5), (3, 4)):
        for i in range(n):
            g.unplug(w, i)
    g.plug(1, 0)
    g.drawn("wall 1 sealed")
    print("wall 1 sealed:\n" + g.model.show())
    g.goto(0)
    g.press(fire=True)
    for _ in range(60):                     # into the first probes
        g.frame()
    g.drawn("in the middle of an attack")
    g.attack()
    g.settle()
    g.drawn("when it is over")
    g.press(fire=True)
    for k in range(24):
        g.launch()
        g.press(fire=True)
    g.same("twenty-five attacks on a sealed wall")
    seen = sorted(set(g.attacks))
    r.append((seen == [0, 1, 2, 3, 4], f"all five verdicts seen in {len(g.attacks)} attacks: "
              + ", ".join(f"{g.attacks.count(v)} {dm.VERDICTS[v]}" for v in seen)))
    r.append((not g.misplaced and len(g.places) > 40 and g.places <= set(range(18, 139)),
              f"the attacker's missile was put at {len(g.places)} places from {min(g.places)} to {max(g.places)}, each where DAX said"
              + (f". NOT: {g.misplaced[:3]}" if g.misplaced else "")))

    # ---- every gap plugged: the most there is to add up and to draw
    for w, n in ((1, 5), (2, 5), (3, 4)):
        for i in range(n):
            g.plug(w, i, i % 2)
    g.same("all fourteen gaps plugged")
    g.drawn("every gap plugged")
    for k in range(3):
        g.launch()
        g.press(fire=True)
    g.same("three attacks on it")

    # ---- RESET: new walls
    g.press(reset=True)
    g.same("RESET")
    g.drawn("a new board")

    # ---- random pushes
    q = random.Random(2600)
    for n in range(600):
        k = q.random()
        if k < 0.30:
            g.press(fire=True)
        elif k < 0.33:
            g.press(reset=True)
        else:
            g.press(q.choice("UDLR"))
    g.same(f"3,600 frames of random pushes ({g.model.won} contained, {g.model.lost} breaches by then)")
    g.drawn("after them")

    # ---- sound, and none of it left behind
    kinds = {n: len({c for ch, c, f in g.heard if ch == n}) for n in (0, 1)}
    r.append((g.unheard is None and kinds == {0: 3, 1: 4},
              f"the sound is the model's in every frame: {len(g.heard)} different notes, {kinds[0]} kinds of tone for the attack and {kinds[1]} for the effects"
              + (f". NOT: {g.unheard}" if g.unheard else "")))
    while g.z("DST") == dm.ATTACK:          # wherever the random pushes left it: a new board
        g.frame()
    if g.z("DST") == dm.CHOOSE:
        g.press("U")
    g.press(reset=True)
    for i in range(5):                      # wall 1 sealed, so the attack is a long and noisy one
        g.plug(1, i)
    g.goto(0)
    g.press(fire=True)
    loud = False
    for _ in range(200):                    # SELECT in the middle of a note
        g.frame()
        if lab.m.tia[REG["AUDV0"]]:
            loud = True
            break
    g.model = None
    lab.press(select=True)
    lab.frames(30)
    r.append((loud and lab.z("room") == 0 and not lab.m.tia[REG["AUDV0"]] and not lab.m.tia[REG["AUDV1"]],
              "SELECT in the middle of a footstep: the menu, and quiet"))

    r += dm.checks()                        # the moment, from the model
    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
