#!/usr/bin/env python3
"""Detection Dial: the answer key for the room in src/rooms/dd.inc.

    python3 sims/dd_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_dd.py marks the cartridge against. It is not the game.

Ten thousand events crossed the network today, each with a suspicion
score. Three were an attack. You choose the score at which an event
becomes an alert somebody has to read. The events, the three attacks and
the three detectors are the Security Toys' Detection Dial, kept exactly:
its dice are run again here, and the checks compare the result with the
numbers its SPEC.md gives.
"""
import math, sys

TOTAL, MIN_PER_ALERT, SHIFT_MIN = 10000, 4, 480
# The detectors: a name of 5 characters, the benign scores' middle and spread,
# the three attacks' scores, and the seed of the toy's dice.
DETECTORS = (("BASIC", 35, 20, (78, 55, 30), 11),
             ("GOOD ", 30, 18, (88, 64, 37), 22),
             ("BEST ", 24, 14, (94, 76, 45), 33))
T_MIN, T_MAX = 5, 100               # the scores on screen: 96 of them, a column each
T0, DET0 = 60, 1                    # the room starts where the toy does
BAR_TOP, BAR_ROWS = 6, 40           # the histogram: rows 6 to 45
PIN_ROWS = range(0, 5)              # an attack's pin, over its score
BALL_Y = 47                         # the kit's cursor marks the threshold
SHADE_ROWS = (49, 50)               # a bar under everything that is alerted on
ROWS = (56, 62, 68, 74)             # the four lines of text
HOLD, EVERY = 12, 2                 # the stick held: after 12 frames, a step every 2


def mulberry32(a):
    """The toy's dice, to the bit."""
    def rnd():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & 0xFFFFFFFF)) & 0xFFFFFFFF) ^ t
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    return rnd


def histogram(det):
    """How many of the 9,997 benign events have each score, 0 to 100."""
    _, mu, sd, _, seed = DETECTORS[det]
    rnd, h = mulberry32(seed), [0] * 101
    for _ in range(TOTAL - 3):
        u, v = max(rnd(), 1e-9), rnd()
        z = math.sqrt(-2 * math.log(u)) * math.cos(2 * math.pi * v)
        h[math.floor(min(100, max(0, mu + z * sd)) + 0.5)] += 1
    return h


HIST = [histogram(d) for d in range(3)]


def benign(det, t):
    return sum(HIST[det][t:])


def caught(det, t):
    return sum(1 for s in DETECTORS[det][3] if s >= t)


def alerts(det, t):
    return benign(det, t) + caught(det, t)


def one_in(det, t):
    """One real alert in every this many. Halves go up."""
    c = caught(det, t)
    return (2 * alerts(det, t) + c) // (2 * c) if c else 0


def tenths(det, t):
    """Analysts needed to read the alerts, in tenths of an analyst. Halves go up."""
    return (alerts(det, t) + 6) // 12


def readable(det):
    """The lowest threshold whose alerts one analyst can read in a shift."""
    for t in range(1, 100):
        if alerts(det, t) * MIN_PER_ALERT <= SHIFT_MIN:
            return t
    return 99


def presets(det):
    """What fire steps through: catch everything, a readable queue, a quiet life."""
    s = DETECTORS[det][3]
    return (min(s), readable(det), max(s))


def heights(det):
    """The histogram's bars for scores 5 to 100: rows, on a square-root scale.
    The tallest of them is the full height. Scores under 5 are off the screen:
    the toy clamps at 0, and a tenth of the day's events pile up there."""
    top = math.sqrt(max(HIST[det][T_MIN:]))
    return [max(1, round(math.sqrt(h) / top * BAR_ROWS)) if h else 0 for h in HIST[det][T_MIN:]]


class Dial:
    """The room, a frame at a time."""

    def __init__(self):
        self.fresh()

    def fresh(self):
        self.det, self.t = DET0, T0
        self.pre = 0
        self.held = 0

    def frame(self, stick="", new="", fire=False, reset=False):
        """One frame. stick: what is held. new: pushed this frame. fire, reset: pressed this frame."""
        if reset:
            self.fresh()
            return
        if fire:
            self.t = presets(self.det)[self.pre]
            self.pre = (self.pre + 1) % 3
        elif "U" in new:
            self.det = (self.det + 1) % 3
        elif "D" in new:
            self.det = (self.det - 1) % 3
        d = -1 if "L" in stick else 1 if "R" in stick else 0
        if not d:
            self.held = 0
            return
        self.held += 1
        if self.held == 1 or (self.held > HOLD and (self.held - HOLD) % EVERY == 0):
            self.t = min(T_MAX, max(T_MIN, self.t + d))
        if self.held > 200:
            self.held -= 100            # a byte on the console: keep it in step

    def lines(self):
        d, t = self.det, self.t
        c = caught(d, t)
        ten = tenths(d, t)
        return [f"ALERTS {alerts(d, t):5d}  CAUGHT {c}/3",
                f"REAL: 1 IN {one_in(d, t):5d} ALERTS " if c else "REAL: NONE OF THEM      ",
                f"ANALYSTS TO READ: {ten // 10:3d}.{ten % 10} ",
                f"SCORE {t:3d} DETECTOR {DETECTORS[d][0]}"]

    def dots(self):
        """The picture above the text: the bars, the pins, and the shade under what is alerted on."""
        lit = set()
        for x, h in enumerate(heights(self.det)):
            lit |= {(x, BAR_TOP + BAR_ROWS - 1 - y) for y in range(h)}
        for s in DETECTORS[self.det][3]:
            x = s - T_MIN
            lit |= {(x, y) for y in PIN_ROWS} | {(x - 1, 0), (x + 1, 0)}
        lit |= {(x, y) for x in range(self.t - T_MIN, 96) for y in SHADE_ROWS}
        return lit


def checks():
    r = []
    want = {0: (158, 1572, 6062, 81), 1: (7, 292, 3659, 71), 2: (1, 3, 733, 57)}
    for d, (name, _, _, scores, _) in enumerate(DETECTORS):
        got = tuple(alerts(d, s) for s in scores) + (readable(d),)
        r.append((got == want[d] and sum(HIST[d]) == TOTAL - 3,
                  f"{name.strip()}: {got[0]:,}, {got[1]:,} and {got[2]:,} alerts to catch one, two and three attacks; "
                  f"one analyst's queue at score {got[3]}: the toy's own numbers"))
    r.append((caught(1, 37) == 3 and tenths(1, 37) == 305 and one_in(1, 37) == 1220,
              f"good, catching all three: 1 real alert in {one_in(1, 37):,}, {tenths(1, 37) / 10} analysts"))
    r.append((caught(1, readable(1)) == 1 and tenths(1, readable(1)) <= 10,
              f"good, a queue one analyst can read: {caught(1, readable(1))} of 3 caught"))
    r.append((caught(2, 45) == 3 and tenths(2, 45) == 61, f"the best detector, catching all three: still {tenths(2, 45) / 10} analysts"))
    r.append((all(max(heights(d)) == BAR_ROWS for d in range(3)) and all(max(alerts(d, t) for t in range(T_MIN, 101)) < 10000 for d in range(3)),
              "the bars fit 40 rows and the numbers fit five digits"))
    m = Dial()
    m.frame(fire=True)
    r.append((m.t == 37 and m.lines()[0] == "ALERTS  3659  CAUGHT 3/3", f"the first press of fire: {m.lines()[0]!r}"))
    assert all(len(x) == 24 for x in m.lines())
    return r


if __name__ == "__main__":
    for d, (name, *_r) in enumerate(DETECTORS):
        print(f"{name}  catch everything at {presets(d)[0]}: {alerts(d, presets(d)[0]):5d} alerts, {tenths(d, presets(d)[0]) / 10:5.1f} analysts"
              f"   readable at {presets(d)[1]}: {caught(d, presets(d)[1])} of 3 caught")
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
