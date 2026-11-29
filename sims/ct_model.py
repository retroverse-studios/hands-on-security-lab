#!/usr/bin/env python3
"""Crack Time: the answer key for the room in src/rooms/ct.inc.

    python3 sims/ct_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_ct.py marks the cartridge against. It is not the game.

The room: you choose a word of one to five letters, and how the site keeps
it: as plain text, hashed once, or hashed 32 times over. Then the console
itself is the attacker. It tries A, B, ... Z, AA, AB, ... hashing every
guess and comparing it with what the site kept, until one matches.

The hash is FNV-1a, 32 bits (Fowler, Noll and Vo): a real published hash,
and not one for passwords. The slow way of keeping a word is the same hash
run over the word 32 times in a row.
"""
import sys

BASIS, PRIME = 0x811C9DC5, 0x01000193
ROUNDS = (0, 1, 32)                     # store 0 plain text, 1 hashed, 2 hashed slowly
STORE = ("TEXT", "HASH", "SLOW")
MAXLEN = 5
BLANK = "-"
BAR = 96                                # the bar is the picture's width
BAR_ROWS = (52, 53, 54, 55)
POST = {(95, y) for y in range(50, 58)}  # a post at the bar's far end: the worst case
READY, PREP, RUN, FOUND, PAUSED = 1, 2, 3, 4, 5
WORD0 = "CAT--"

# The console's speed, measured in the cartridge by tests/test_ct.py, which
# fails if these are 10% out. SHORT: seconds to try every word of one letter,
# and of up to two. RATE: guesses a second, for guesses of three letters and more.
SHORT = {1: (0, 0.1, 2.1), 2: (0, 1.0, 47.3)}
RATE = {1: {3: 231, 4: 171, 5: 119}, 2: {3: 9.0, 4: 7.25, 5: 5.25}}


def fnv1a(data, h=BASIS):
    for c in data:
        h = ((h ^ c) * PRIME) & 0xFFFFFFFF
    return h


def kept(word, store):
    """What the site keeps for a word: its hash, the word run through `rounds` times."""
    h = BASIS
    for _ in range(ROUNDS[store]):
        h = fnv1a(word.encode(), h)
    return h


def nth(n):
    """The n-th guess, from 1: A, B, ... Z, AA, AB, ..."""
    length, first = 1, 1
    while n >= first + 26 ** length:
        first += 26 ** length
        length += 1
    k, s = n - first, ""
    for _ in range(length):
        s = chr(65 + k % 26) + s
        k //= 26
    return s


def index(word):
    """Which guess a word is: the opposite of nth."""
    k = 0
    for c in word:
        k = k * 26 + ord(c) - 65
    return k + sum(26 ** i for i in range(1, len(word))) + 1


def worst(length):
    """Guesses to try every word up to this length."""
    return sum(26 ** i for i in range(1, length + 1))


def bar_step(length):
    """Guesses for each column of the bar: the whole bar is the worst case."""
    return -(-worst(length) // BAR)


def seconds(length, store):
    """The worst case in seconds, at the console's measured speed."""
    if length <= 2:
        return SHORT[store][length]
    return SHORT[store][2] + sum(26 ** i / RATE[store][i] for i in range(3, length + 1))


def human(s):
    for size, name in ((86400, "DAY"), (3600, "HOUR"), (60, "MINUTE"), (1, "SECOND")):
        if s >= 2 * size or size == 1:
            n = max(1, round(s / size))
            return f"{n} {name}{'S' if n != 1 else ''}"


# ---- the text ---------------------------------------------------------------
def records():
    """The room's lines of 24 characters, kept in the data slice."""
    r = ["THE SITE KEEPS: ........",
         "FIRE STARTS AND STOPS   ",
         "GUESS:  TRIED:          ",     # two labels of eight, to save a line
         "SPEED:       A SECOND   ",
         "TIME:        SECONDS    ",
         "WORD:       KEPT AS     ",
         "NO CRACKING NEEDED      ",
         "YOUR WORD IS CRACKED    "]
    for store in (1, 2):
        for n in range(1, MAXLEN + 1):
            r.append(f"AT WORST: {human(seconds(n, store))}".ljust(24))
    assert all(len(x) == 24 for x in r), [x for x in r if len(x) != 24]
    return r


R_SITE, R_HINT, R_GUESS, R_SPEED, R_TIME, R_KNOB, R_NONE, R_DONE, R_WORST = range(9)


class Crack:
    """The room's knobs and its search, a push at a time."""

    def __init__(self):
        self.word = list(WORD0)
        self.store = 1
        self.knob = 0
        self.fresh()

    def fresh(self):
        self.state = READY
        self.count = 0
        self.used = False

    @property
    def length(self):
        s = "".join(self.word)
        return s.index(BLANK) if BLANK in s else MAXLEN

    @property
    def secret(self):
        return "".join(self.word)[:self.length]

    def press(self, stick="", fire=False, reset=False):
        """One new push. Fire first, then RESET, then the stick."""
        if fire:
            if self.state in (READY, PAUSED):
                self.used = True
                if self.store == 0:
                    self.state = FOUND
                else:
                    self.state = RUN if self.state == PAUSED else PREP
            elif self.state == RUN:
                self.state = PAUSED
            elif self.state == FOUND:
                self.fresh()
        elif reset:
            self.fresh()
        elif self.state in (READY, PAUSED, FOUND) and stick:
            if "L" in stick:
                self.knob = max(0, self.knob - 1)
            elif "R" in stick:
                self.knob = min(MAXLEN, self.knob + 1)
            elif "U" in stick or "D" in stick:
                d = 1 if "U" in stick else -1
                if self.knob == MAXLEN:
                    self.store = (self.store + d) % 3
                else:
                    ring = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" + (BLANK if self.knob else "")
                    self.word[self.knob] = ring[(ring.index(self.word[self.knob]) + d) % len(ring)]
                self.fresh()

    def status(self):
        if self.state == FOUND:
            return records()[R_NONE if self.store == 0 else R_DONE]
        if self.store == 0:
            return records()[R_NONE]
        return records()[R_WORST + (self.store - 1) * MAXLEN + self.length - 1]

    def knob_line(self):
        return f"WORD: {''.join(self.word)} KEPT AS {STORE[self.store]}"


# ---- checks -----------------------------------------------------------------
def checks():
    r = []
    r.append((fnv1a(b"") == 0x811C9DC5 and fnv1a(b"a") == 0xE40C292C and fnv1a(b"foobar") == 0xBF9CF968,
              "FNV-1a gives its published answers for '', 'a' and 'foobar'"))
    r.append((all(index(nth(n)) == n for n in list(range(1, 2000)) + [18278, 18279, 475254, 475255, 12356630]),
              "the guesses in order, and back: A, B, ... Z, AA ... ZZZZZ is guess 12,356,630"))
    r.append(([nth(n) for n in (1, 26, 27, 702, 703)] == ["A", "Z", "AA", "ZZ", "AAA"], "Z is followed by AA, ZZ by AAA"))
    r.append((index("CAT") == 2074, f"CAT is guess {index('CAT'):,}"))
    r.append((kept("CAT", 1) != kept("CAT", 2) and kept("CAT", 2) == fnv1a(b"CAT" * 32),
              f"CAT is kept as {kept('CAT', 1):08X} hashed once and {kept('CAT', 2):08X} hashed slowly"))
    seen = {}
    clash = None
    for n in range(1, worst(3) + 1):                # no two words of up to three letters share a hash
        h = kept(nth(n), 1)
        if h in seen:
            clash = (seen[h], nth(n))
            break
        seen[h] = nth(n)
    r.append((clash is None, "no two words of up to three letters hash alike" + (f"; NOT: {clash}" if clash else "")))
    a, b = seconds(3, 1), seconds(3, 2)
    r.append((b > 15 * a, f"three letters at worst: {human(a).lower()} hashed once, {human(b).lower()} hashed slowly"))
    r.append((seconds(5, 1) > 20 * seconds(4, 1), "each letter more multiplies the wait by about 26"))
    return r


def show():
    print("the worst case, on the console:")
    print("  letters   guesses      hashed once      hashed slowly")
    for n in range(1, MAXLEN + 1):
        print(f"  {n}  {worst(n):>12,}   {human(seconds(n, 1)):>14}   {human(seconds(n, 2)):>14}")


if __name__ == "__main__":
    show()
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
