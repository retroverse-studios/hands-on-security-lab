#!/usr/bin/env python3
"""Rule Order: the answer key for the room in src/rooms/ro.inc.

    python3 sims/ro_model.py          the checks, and the room's numbers

The room is 6507 code on the cartridge. This is the same rules in Python,
which tests/test_ro.py marks the cartridge against. It is not the game.

Six firewall rules in a list and five kinds of traffic. The firewall reads
its rules from the top and stops at the first that matches, so a rule's
place decides what it does, and whether it does anything. The rules, the
traffic and the starting order are the Security Toys' Rule Order, kept
exactly: its SPEC.md, sections 3 and 4.
"""
import itertools, sys

ACCEPT, DROP, REJECT = 0, 1, 2
VERB = ("ACCEPT", "DROP  ", "REJECT")
# The rules: a name of 13 characters, what it does, and which traffic it matches.
RULES = (("PC4 TO PC1   ", ACCEPT, (2,)),             # let pc4 reach pc1
         ("PC2 TO PC1   ", DROP, (0,)),               # silently discard pc2
         ("PC3 TO PC1   ", REJECT, (1,)),             # refuse pc3, and say so
         ("ANY TO INSIDE", DROP, (0, 1, 2, 3)),       # nothing else gets into the inside network
         ("INSIDE TO ANY", ACCEPT, (4,)),             # the inside may reach out
         ("ANYTHING     ", ACCEPT, (0, 1, 2, 3, 4)))  # left over from a Friday afternoon
PC4, PC2, PC3, IN, OUT, ANY = range(6)
# The traffic: a name of 7 characters, and what should happen to it.
FLOWS = (("PC2>PC1", DROP), ("PC3>PC1", REJECT), ("PC4>PC1", ACCEPT), ("PC2>DNS", DROP), ("PC1>PC4", ACCEPT))
START = (PC4, PC2, ANY, PC3, IN, OUT)
ROWS = (0, 6, 12, 18, 24, 30, 38, 44, 50, 56, 62, 68, 74)   # the picture row of each line of text
L_HEAD, L_FLOW, L_SCORE = 6, 7, 12
HEAD = "TRAFFIC GETS    SHOULD  "
STEP, REST = 8, 45                  # frames the packet takes to pass a rule, and stays at the one that stops it
BALL_X, BALL_DY = 1, 2              # the packet: the kit's cursor, this far in and this far down a rule's line


def evaluate(order):
    """What each kind of traffic gets, and which rules were reached."""
    got, used = [], set()
    for f in range(len(FLOWS)):
        for r in order:
            if f in RULES[r][2]:
                got.append(RULES[r][1])
                used.add(r)
                break
    return got, used


def score(order):
    got, used = evaluate(order)
    return sum(g == want for g, (_, want) in zip(got, FLOWS)), len(RULES) - len(used)


class Rules:
    """The room, a frame at a time."""

    def __init__(self):
        self.fresh()

    def fresh(self):
        self.order = list(START)
        self.sel = 0
        self.carry = False
        self.tf = 0
        self.restart()

    def restart(self):
        """The packet goes back to the top of the list."""
        self.ti = 0
        self.arrive()

    def arrive(self):
        self.hit = self.tf in RULES[self.order[self.ti]][2]
        self.tt = REST if self.hit else STEP

    def frame(self, stick="", fire=False, reset=False):
        """One frame. stick and reset: new pushes this frame. fire: held down."""
        if reset:
            self.fresh()
        else:
            self.carry = fire
            d = -1 if "U" in stick else 1 if "D" in stick else 0
            if d and 0 <= self.sel + d < len(RULES):
                if self.carry:
                    o = self.order
                    o[self.sel], o[self.sel + d] = o[self.sel + d], o[self.sel]
                    self.restart()
                self.sel += d
        self.tt -= 1
        if self.tt == 0:
            if self.hit:
                self.tf = (self.tf + 1) % len(FLOWS)
                self.ti = 0
            else:
                self.ti += 1
            self.arrive()

    def lines(self):
        got, used = evaluate(self.order)
        out = []
        for i, r in enumerate(self.order):
            mark = ("*" if self.carry else ">") if i == self.sel else " "
            out.append(f" {mark}{i + 1 if r in used else '-'} {RULES[r][0]} {VERB[RULES[r][1]]}")
        out.append(HEAD)
        for f, (name, want) in enumerate(FLOWS):
            out.append(f"{name} {VERB[got[f]]}  {VERB[want]}{'<' if f == self.tf else ' '}{' ' if got[f] == want else 'X'}")
        right, unused = score(self.order)
        out.append(f"RIGHT: {right} OF 5  UNUSED: {unused}")
        assert all(len(x) == 24 for x in out), [x for x in out if len(x) != 24]
        return out


def checks():
    r = []
    name = lambda rules: ", ".join(RULES[x][0].strip() for x in sorted(rules))
    got, used = evaluate(START)
    r.append((score(START) == (3, 3) and set(range(6)) - used == {PC3, IN, OUT},
              f"the starting order: {score(START)[0]} of 5 right, and three rules never reached: {name(set(range(6)) - used)}"))
    solved = (PC4, PC2, PC3, IN, OUT, ANY)
    got, used = evaluate(solved)
    r.append((score(solved) == (5, 1) and set(range(6)) - used == {ANY},
              "the catch-all last: 5 of 5 right, and the catch-all itself never reached"))
    general = (IN, PC4, PC2, PC3, OUT, ANY)
    got, used = evaluate(general)
    r.append((score(general) == (3, 4), f"the general rule first: {score(general)[0]} of 5, four rules never reached"))
    first = (ANY, PC4, PC2, PC3, IN, OUT)
    r.append((score(first) == (2, 5), f"the catch-all first: {score(first)[0]} of 5, every other rule never reached"))
    every = [score(p) for p in itertools.permutations(range(6))]
    right = [s for s in every if s[0] == 5]
    r.append((len(right) == 60 and min(s[1] for s in every) == 1,
              f"of the 720 orders, {len(right)} get all five right, and no order at all reaches every rule"))
    m = Rules()
    m.frame("D"), m.frame("D")
    m.frame("D", fire=True), m.frame("D", fire=True), m.frame("D", fire=True)
    r.append((tuple(m.order) == solved and m.sel == 5, "carrying the catch-all from third to last solves it"))
    return r


if __name__ == "__main__":
    m = Rules()
    print("\n".join(m.lines()))
    bad = 0
    for ok, text in checks():
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  {text}")
    print("ALL PASS" if not bad else "SOMETHING FAILED")
    sys.exit(1 if bad else 0)
