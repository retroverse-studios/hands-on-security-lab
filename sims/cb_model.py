#!/usr/bin/env python3
"""The Cipher Bureau: the answer key for the room in src/rooms/cb.inc.

    python3 sims/cb_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_cb.py marks the cartridge against. It is not the game.

A message, and a cipher that swaps every letter of the alphabet for
another: 26! keys, about 403 septillion. Fire scrambles the alphabet
again. The console counts the letters of what was sent and draws the
twelve commonest as bars. The bars never change, because swapping letters
does not change how often each turns up. This is exhibit 02 of the
Security Toys' Cipher Bureau, the one its SPEC.md names as the moment.
"""
import math, sys

# The message. Its twelve commonest letters all have different counts, and the
# twelfth has more than the thirteenth, so the order of the bars is never in doubt.
TEXT = ("MEET AT THE OLD BRIDGE AT NINE TONIGHT AND COME ALONE. TELL NO ONE. "
        "THE COMMONEST LETTER IS STILL THE COMMONEST. "
        "THE SAME LETTERS TURN UP JUST AS OFTEN AS BEFORE. THE MESSAGE GIVES ITSELF AWAY.")
SEED = 0x2600
MASK = [0] + [(1 << i.bit_length()) - 1 for i in range(1, 26)]   # the bits of the dice kept, for each place
BARS, BAR_BASE, BAR_MAX = 12, 39, 32    # twelve bars, 6 dots wide and 8 apart, standing on row 39
ROWS = (0, 42, 49, 56, 62, 68, 74)
STATIC = ("ROW 1: WHAT WAS SENT    ", "ROW 2: WHAT IT MEANT    ", "KEYS: 403 SEPTILLION    ", "FIRE SCRAMBLES IT:  000 ")


class Bureau:
    def __init__(self):
        self.fresh()

    def fresh(self):
        self.key = list(range(26))          # key[plain letter] = the letter sent
        self.rng = SEED
        self.n = 0

    def rand(self):
        """The cartridge's dice: a sixteen-bit shift, 7 left, 9 right, 8 left."""
        hi, lo = self.rng >> 8, self.rng & 0xFF
        c = hi & 1
        a = (lo >> 1) | (c << 7)
        c = lo & 1
        hi ^= a
        a = (hi >> 1) | (c << 7)
        lo ^= a
        hi ^= lo
        self.rng = hi << 8 | lo
        return hi

    def scramble(self):
        """Shuffle the alphabet: for each place from the last, swap it with one at or
        before it. The dice are thrown again when they give a place beyond it."""
        self.n = (self.n + 1) % 1000
        for i in range(25, 0, -1):
            while True:
                j = self.rand() & MASK[i]
                if j <= i:
                    break
            self.key[i], self.key[j] = self.key[j], self.key[i]

    def sent(self):
        return "".join(chr(65 + self.key[ord(c) - 65]) if c.isalpha() else c for c in TEXT)

    def counts(self):
        s = self.sent()
        return [s.count(chr(65 + i)) for i in range(26)]

    def top(self):
        """The twelve commonest letters of what was sent, commonest first."""
        n = self.counts()
        return sorted(range(26), key=lambda c: (-n[c], c))[:BARS]

    def lines(self):
        top = self.top()
        back = {c: p for p, c in enumerate(self.key)}
        return [self.sent()[:24],
                "".join(chr(65 + c) + " " for c in top),
                "".join(chr(65 + back[c]) + " " for c in top),
                STATIC[0], STATIC[1], STATIC[2], f"FIRE SCRAMBLES IT:  {self.n:03d} "]

    def dots(self):
        n = self.counts()
        return {(8 * i + 1 + x, BAR_BASE - y) for i, c in enumerate(self.top()) for x in range(6) for y in range(min(BAR_MAX, n[c]))}


def checks():
    r = []
    m = Bureau()
    plain = sorted(m.counts(), reverse=True)
    r.append((len(TEXT) <= 255 and all(plain[i] > plain[i + 1] for i in range(BARS)) and plain[0] <= BAR_MAX,
              f"the message: {len(TEXT)} characters, its twelve commonest letters counted {plain[:BARS]}, no two alike"))
    r.append((m.lines()[1] == m.lines()[2] == "E T S O N A L M I H R G ", f"before any scramble both rows read {m.lines()[1].strip()!r}"))
    truth, shape, seen = m.lines()[2], sorted(m.counts()), set()
    same = True
    for _ in range(200):
        m.scramble()
        seen.add(tuple(m.key))
        same &= m.lines()[2] == truth and sorted(m.counts()) == shape and sorted(m.key) == list(range(26))
    r.append((same and len(seen) == 200, "200 scrambles, 200 different alphabets: the bars and the row under them never change"))
    r.append((m.lines()[1] != truth, f"what was sent does: after 200, {m.lines()[0]!r} and {m.lines()[1].strip()!r}"))
    r.append((round(math.factorial(26) / 1e24) == 403, "26 letters can be swapped about in 403 septillion ways"))
    assert all(len(x) == 24 for x in m.lines())
    return r


if __name__ == "__main__":
    m = Bureau()
    for _ in range(2):
        print("\n".join(m.lines()[:3]))
        m.scramble()
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
