"""Check Crack Time in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_ct.py        (after make)

The room is driven with the joystick, as a player would. The model in
sims/ct_model.py is given the same pushes, and after every frame the
cartridge's word, store, knob and state must be the model's. While it
searches, the guess it is on must be the model's guess of that number,
what the site keeps must be the model's FNV-1a of the word, and it must
stop on the model's guess and no other. The speed and the seconds it shows
must be what it did. Whenever it has caught up with its drawing, its text
and its bar must be the model's.

Then the console's speed is measured for each store and each length of
guess, and must be within 10% of the model's, which the estimates on
screen are worked out from.
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
sys.path.insert(0, os.path.join(ROOT, "sims"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402
import ct_model as cm               # noqa: E402

ROM = os.path.join(ROOT, "build", "hands-on-security-lab.bin")
SYM = os.path.join(ROOT, "build", "hands-on-security-lab.sym")
ITEM = 1                            # Crack Time's place on the menu, from 0


def enter(lab):
    """From power on to Crack Time's help page."""
    lab.frames(40)
    for _ in range(ITEM):
        lab.press("D")
    lab.press(fire=True)
    lab.frames(40)


class Room:
    def __init__(self):
        self.lab = Lab(ROM, SYM)
        self.model = None
        self.r = []
        self.wrong = None           # the first frame something differed, and what
        self.held = ("", False, False)
        self.new_run()

    def new_run(self):
        self.cfr = self.show = self.secs = self.base = self.prev = 0
        self.site = "........"

    def z(self, name, i=0):
        return self.lab.z(name, i)

    def chars(self, name, n):
        return "".join(chr(self.z(name, i)) for i in range(n))

    def count(self):
        return int(self.chars("CCNT", 8))

    def fail(self, what):
        if self.wrong is None:
            self.wrong = f"frame {self.lab.n}: {what}"

    # ---- one frame, and the model kept beside it ---------------------------
    def frame(self, stick="", fire=False, reset=False):
        new = ("".join(c for c in stick if c not in self.held[0]), fire and not self.held[1], reset and not self.held[2])
        self.held = (stick, fire, reset)
        self.lab.frame(stick, fire, reset)
        m = self.model
        if m is None:
            return
        if new[1] or new[2] or new[0]:
            was = (m.state, m.used)
            m.press(new[0], new[1], new[2])
            if m.state == cm.READY and not m.used and (was[1] or was[0] != cm.READY):
                self.new_run()                      # the room was made fresh
            if m.state == cm.FOUND and m.store == 0:
                self.site = m.secret.ljust(8)
        if m.state == cm.RUN:                       # the room's clock: a tick for each frame of searching
            self.cfr += 1
            if self.cfr == 60:
                self.cfr = 0
                self.show, self.base = self.prev - self.base, self.prev
                self.secs += 1
        cs, n = self.z("CST"), self.count()
        if m.state == cm.PREP and cs == cm.RUN:
            m.state = cm.RUN
            self.site = f"{cm.kept(m.secret, m.store):08X}"
        if m.state == cm.RUN and cs == cm.FOUND:
            m.state = cm.FOUND
            self.found_at = self.lab.n
            if n != cm.index(m.secret):
                self.fail(f"found after {n} guesses, the model's {cm.index(m.secret)}")
        m.count = n
        self.prev = n
        self.compare(cs, n)

    def compare(self, cs, n):
        m = self.model
        word = self.chars("CWORD", 5)
        if (cs, word, self.z("CSTORE"), self.z("CKNOB"), self.z("CWLEN")) != (m.state, "".join(m.word), m.store, m.knob, m.length):
            self.fail(f"state {cs}, word {word}, store {self.z('CSTORE')}, knob {self.z('CKNOB')}, length {self.z('CWLEN')}; "
                      f"the model's {m.state}, {''.join(m.word)}, {m.store}, {m.knob}, {m.length}")
        guess = self.chars("CGUESS", 6)
        if cs in (cm.RUN, cm.PAUSED) or (cs == cm.FOUND and m.store):
            want = m.secret if cs == cm.FOUND else cm.nth(n + 1)
            if guess != want.ljust(6) or self.z("CGLEN") != len(want):
                self.fail(f"guess {n + 1} is {guess!r}, the model's {want!r}")
            tgt = sum(self.z("CTGT", i) << (8 * i) for i in range(4))
            if tgt != cm.kept(m.secret, m.store):
                self.fail(f"the site keeps {tgt:08X}, the model's {cm.kept(m.secret, m.store):08X}")
            if self.chars("CHEX", 8) != self.site:
                self.fail(f"shown as {self.chars('CHEX', 8)!r}, not {self.site!r}")
        if cs == cm.PREP and (guess != m.secret.ljust(6) or n):
            self.fail(f"the site is hashing {guess!r}, not {m.secret!r}")
        if cs in (cm.READY,) and n:
            self.fail(f"ready, with {n} guesses counted")
        if (int(self.chars("CSHOW", 4)), int(self.chars("CSEC", 4))) != (self.show, self.secs):
            self.fail(f"shows {self.chars('CSHOW', 4)} a second after {self.chars('CSEC', 4)} seconds; it did {self.show} after {self.secs}")
        bar = self.z("CBARX") + self.z("CBARQ")
        misses = n - (1 if cs == cm.FOUND and m.store else 0)
        want = min(cm.BAR, misses // cm.bar_step(m.length)) if n else 0
        if bar != want:
            self.fail(f"the bar is {bar} columns after {n} guesses, the model's {want}")
        if cs in (cm.PREP, cm.RUN) and self.z("cur") != 0xFF:
            self.fail("the cursor shows while it searches")

    def press(self, stick="", fire=False, reset=False):
        for _ in range(3):
            self.frame(stick, fire, reset)
        for _ in range(3):
            self.frame()

    def frames(self, n):
        for _ in range(n):
            self.frame()

    def ok(self, what):
        """Close a stretch of frames: one line of the report."""
        self.r.append((self.wrong is None, what + ": the model's, every frame" + (f". NOT: {self.wrong}" if self.wrong else "")))
        self.wrong = None

    # ---- the picture, when the room has caught up with its drawing ----------
    def settle(self):
        for _ in range(200):
            if not (self.z("CCLR") or self.z("CHELP") or self.z("CDIRTY") or self.z("CDIRTY", 1) or self.z("CBARQ") or self.z("CPOST")):
                return
            self.frame()
        self.fail("the drawing never caught up")

    def lines(self):
        m, n = self.model, self.model.count
        guess = "" if m.state == cm.READY else (m.secret if m.state == cm.FOUND else cm.nth(n + 1))
        return {0: "THE SITE KEEPS: " + self.site,
                8: cm.records()[cm.R_HINT],
                16: ("GUESS:  " + guess).ljust(24),
                24: f"TRIED:  {n:08d}".ljust(24),
                32: f"SPEED:  {self.show:04d} A SECOND   ",
                40: f"TIME:   {self.secs:04d} SECONDS    ",
                64: m.status(),
                72: m.knob_line()}

    def drawn(self, what):
        self.settle()
        bad = [f"row {row} reads {self.lab.text(row, G)!r}, the model's {want!r}"
               for row, want in self.lines().items() if self.lab.text(row, G) != want]
        lit = {(x, y) for (x, y) in self.lab.picture(rows=64) if 46 <= y < 64}
        want = {(x, y) for x in range(self.z("CBARX")) for y in cm.BAR_ROWS} | cm.POST
        if lit != want:
            bad.append(f"the bar's dots are {len(lit)}, the model's {len(want)}")
        self.r.append((not bad, what + ": the text and the bar are the model's" + (". NOT: " + "; ".join(bad[:3]) if bad else "")))

    def run_to_end(self, limit):
        start = self.lab.n
        while self.model.state in (cm.PREP, cm.RUN) and self.lab.n - start < limit:
            self.frame()
        return self.lab.n - start

    def set_word(self, word, store):
        """Turn the knobs until the room has this word and this store."""
        m = self.model
        word = word.ljust(5, cm.BLANK)
        for k in list(range(5)) + [5]:
            while m.knob < k:
                self.press("R")
            while m.knob > k:
                self.press("L")
            if k == 5:
                while m.store != store:
                    self.press("U")
            else:
                ring = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" + (cm.BLANK if k else "")
                up = (ring.index(word[k]) - ring.index(m.word[k])) % len(ring)
                for _ in range(min(up, len(ring) - up)):
                    self.press("U" if up <= len(ring) - up else "D")


def speeds(r):
    """The console's guesses a second, for each store and each length of
    guess. The search is put where it is wanted by writing its variables."""
    lab = Lab(ROM, SYM)
    enter(lab)
    lab.press(fire=True)
    lab.frames(60)
    lines = []
    for store in (1, 2):
        for n in range(3, 6):
            lab.press(reset=True)
            lab.frames(60)
            ram, sym = lab.m.ram, lab.sym
            ram[sym["CSTORE"] & 0x7F] = store
            ram[sym["CSTORE"] & 0x7F] = store
            lab.press(fire=True)                    # the site hashes CAT, and the search starts
            lab.frames(20)
            for i in range(6):
                ram[(sym["CGUESS"] & 0x7F) + i] = ord("M") if i < n else 32
            ram[sym["CGLEN"] & 0x7F] = n
            for i in range(4):
                ram[(sym["CTGT"] & 0x7F) + i] = 0   # a hash nothing matches
            span = 120 if store == 1 else 480
            lab.frames(30)
            a = int("".join(chr(lab.z("CCNT", i)) for i in range(8)))
            lab.frames(span)
            b = int("".join(chr(lab.z("CCNT", i)) for i in range(8)))
            got = (b - a) * 60 / span
            want = cm.RATE[store][n]
            lines.append(f"{got:g}")
            r.append((abs(got - want) <= 0.1 * want,
                      f"{cm.STORE[store].lower()}, guesses of {n} letters: {got:g} a second (the model's {want:g})"))
    lab.finish(r)
    return lines


def main():
    g = Room()
    lab, r = g.lab, g.r
    enter(lab)
    r.append((lab.z("room") == 3 and lab.text(0, G) == "       CRACK TIME       " and lab.text(64, G) == "FIRE: START THE ATTACK. ",
              f"the menu's second room opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(64, G).strip()!r}"))
    g.model = cm.Crack()
    lab.press(fire=True)
    g.frames(4)
    g.drawn("into the room, CAT hashed once")

    g.press(fire=True)
    took = g.run_to_end(1500)
    g.ok(f"the search for CAT: {g.model.count:,} guesses in {took / 60:.1f} seconds")
    r.append((g.model.state == cm.FOUND and g.model.count == 2074, "it stops on CAT, guess 2,074"))
    g.drawn("found")
    g.press(fire=True)
    g.drawn("fire again: a fresh room")

    g.press(fire=True)                               # pause, go on, RESET
    g.frames(150)
    g.press(fire=True)
    n = g.model.count
    g.drawn(f"paused after {n} guesses")
    g.frames(40)
    r.append((g.model.state == cm.PAUSED and g.model.count == n, "and it waits"))
    g.press(fire=True)
    g.frames(90)
    r.append((g.model.state == cm.RUN and g.model.count > n, f"fire, and it goes on: {g.model.count} guesses"))
    g.press(reset=True)
    g.ok("pausing, going on and RESET")
    g.drawn("RESET: a fresh room")

    g.set_word("AB", 1)                              # Z is followed by AA
    g.drawn("the word AB")
    g.press(fire=True)
    g.run_to_end(600)
    r.append((g.model.state == cm.FOUND and g.model.count == 28, f"AB is guess 28: found after {g.model.count}, past Z and AA"))
    g.drawn("AB found")

    g.set_word("C", 2)                               # hashed slowly
    g.drawn("the word C, hashed slowly")
    g.press(fire=True)
    took = g.run_to_end(900)
    r.append((g.model.state == cm.FOUND and g.model.count == 3, f"C hashed slowly: found after {g.model.count} guesses in {took} frames"))
    g.drawn("C found")

    g.set_word("HELLO", 0)                           # kept as plain text
    g.drawn("the word HELLO, kept as plain text")
    g.press(fire=True)
    g.frames(3)
    r.append((g.model.state == cm.FOUND and g.model.count == 0, "plain text: found at once, nothing guessed"))
    g.drawn("HELLO read straight out")
    g.ok("AB, C hashed slowly and HELLO as plain text")

    rnd = random.Random(1977)                        # the knobs, any way
    for i in range(160):
        k = rnd.random()
        if k < 0.06:
            g.press(fire=True)
            g.frames(rnd.randrange(1, 60))
        elif k < 0.09:
            g.press(reset=True)
        else:
            g.press(rnd.choice("LRUD"))
        if i % 40 == 39:
            while g.model.state in (cm.PREP, cm.RUN):
                g.press(fire=True)
            g.drawn(f"after {i + 1} random pushes ({''.join(g.model.word)}, {cm.STORE[g.model.store].lower()})")
    g.ok("160 random pushes")

    short = []                                       # every word of one letter, and of up to two: timed whole
    for store in (1, 2):
        for word in ("Z", "ZZ"):
            g.set_word(word, store)
            start = lab.n
            g.press(fire=True)
            g.run_to_end(4000)
            took = (g.found_at - start) / 60
            want = cm.SHORT[store][len(word)]
            short.append(f"{took:.2f}")
            r.append((g.model.state == cm.FOUND and abs(took - want) <= 0.1 * want + 0.1,
                      f"{cm.STORE[store].lower()}, every word up to {word}: {g.model.count} guesses in {took:.2f} seconds (the model's {want:g})"))
    g.ok("those four searches, to the end")
    got = short + speeds(r)
    lab.finish(r)
    for ok, text in cm.checks():
        r.append((ok, text))
    print("measured:", ", ".join(got))
    report(r)


if __name__ == "__main__":
    main()
