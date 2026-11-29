"""The reference model of Defence in Depth, level 1. docs/rooms/defence-in-depth.md
says it in words; the 6507 code in src/rooms/did.inc must do the same sums.

    python3 sims/did_model.py          a board in text, and the checks of the room's moment

This is the answer key the test compares the cartridge with. It never ships:
the game is the 6507 code. Whole numbers only, and the dice are the
cartridge's dice, byte for byte.

The board. Three walls, one above another. Each is 32 blocks wide between
two pillars, and has gaps 2 blocks wide: 5, 5 and 4 of them. A gap's place
is its left block, 0 to 30. The attacker is 4 colour clocks wide and a gap
is 8, so the attacker's place in a gap is 18 + 4 x block, in colour clocks
from the left of the screen.
"""
import itertools

SEED = 0x2600
N = (5, 5, 4)                   # gaps in each wall
FIRST = (0, 5, 10)              # where each wall's gaps start in the list of 14
PITCH = (6, 6, 8)               # blocks from one gap's slot to the next
Y = (11, 33, 55, 77)            # the attacker's top line in the sky, the two corridors, the vault
X_HOME = 78                     # where the attacker waits: block 15
D_MIN, D_SPAN = 16, 100         # the detection clock: 16 to 115 clocks of searching
FAIL = 23                       # a probed control fails if a roll of 0-255 is under this: 9%
LINED_UP = 16                   # a breach after less searching than this: the holes lined up

# The 16 controls: name, layer, cost in $k, what each adds to C, I and A.
CONTROLS = [
    ("PERIMETER FENCE", 0, 70, 1, 0, 2), ("CCTV", 0, 50, 1, 1, 0), ("BADGE ACCESS", 0, 60, 2, 1, 0),
    ("SECURITY GUARDS", 0, 110, 1, 1, 2), ("FIRE AND UPS", 0, 80, 0, 0, 3),
    ("TRAINING", 1, 40, 2, 1, 0), ("POLICIES", 1, 30, 1, 2, 0), ("VENDOR VETTING", 1, 45, 1, 1, 1),
    ("BACKGROUND CHKS", 1, 35, 2, 1, 0), ("IR PLAN, DRILLS", 1, 55, 0, 1, 2),
    ("MFA", 2, 65, 3, 1, 0), ("PATCHING", 2, 55, 1, 2, 1), ("EDR", 2, 90, 1, 2, 0),
    ("BACKUPS", 2, 60, 0, 1, 3), ("ENCRYPTION", 2, 75, 3, 1, 0), ("FIREWALL", 2, 70, 1, 1, 1),
]
CTL_FIRST = (0, 5, 10)          # each layer's controls in that list
CTL_N = (5, 5, 6)

LAYERS = ("PHYSICAL", "ADMIN", "TECHNICAL")
VERDICTS = ("CAUGHT! DELAY WON TIME", "CAUGHT PROBING THE WALL", "BREACH! A CONTROL FAILED",
            "BREACH! HOLES LINED UP", "BREACH! TOO LITTLE DELAY")
T_LAUNCH = "FIRE:ATTACK  DOWN:DEFEND"
T_ATTACK = "ATTACK! THE CLOCK RUNS"
T_CHOOSE = "< > CHOOSE   FIRE PLACES"
T_SCORE = "  CAUGHT  00 BREACHED 00"


def records():
    """Every line of text the room shows, 24 characters each, in the order
    the cartridge numbers them. tools/make_did.py writes them into the ROM."""
    ctl = [f"{c[0]:<16}C{c[3]} I{c[4]} A{c[5]}" for c in CONTROLS]
    probe = [f"PROBING {c[0]:<16}" for c in CONTROLS]
    gaps = [f"{n + ' GAP':<14}FIRE: PLUG" for n in LAYERS]
    out = ctl + probe + gaps + [T_LAUNCH, T_ATTACK] + list(VERDICTS) + [T_CHOOSE, T_SCORE]
    return [f"{t:<24}" for t in out]


R_PROBE, R_OPEN, R_LAUNCH, R_ATTACK, R_VERDICT, R_CHOOSE, R_SCORE = 16, 32, 35, 36, 37, 42, 43

# The picture: the kernel's 128 lines, top to bottom. The playfield is 40
# blocks across, mirrored about the middle.
L_CLOCK, L_SKY, L_WALL, L_FLOOR, L_MARK, L_GAUGE, L_LETTER = 2, 7, (20, 42, 64), 84, 87, 88, 109
WALL_LINES, CLOCK_LINES = 10, 4
AH, CH = 6, 2                   # the attacker's height in lines, and the cursor's
CUR_Y = (8, 17, 39, 61)         # the cursor's top line: over the attacker, over each wall
G_C, G_I, G_A = 0x0C, 0x80, 0x0C    # a gauge, as playfield bits: PF1 left, PF2, PF1 right
# The clock's bar by its length, 0 to 15 steps of 8 clocks: PF2 then PF1, and its colour.
CLK2 = [0xFF << (8 - min(n, 8)) & 0xFF for n in range(16)]
CLK1 = [(1 << max(0, n - 8)) - 1 for n in range(16)]
CLKCOL = [0x46] * 4 + [0x1C] * 4 + [0xC8] * 8
# The letters, 5 rows each, top row first: C in PF1 left, I in PF2, A in PF1 right.
GLY_C = [0x0E, 0x10, 0x10, 0x10, 0x0E]
GLY_I = [0xC0, 0x80, 0x80, 0x80, 0xC0]
GLY_A = [0x0C, 0x12, 0x1E, 0x12, 0x12]


def pf_row(pf0, pf1l, pf2l, pf2r, pf1r):
    """40 blocks from the playfield registers of a mirrored line."""
    left = [bool(pf0 & (0x10 << k)) for k in range(4)] + [bool(pf1l & (0x80 >> k)) for k in range(8)] \
        + [bool(pf2l & (1 << k)) for k in range(8)]
    right = [bool(pf2r & (0x80 >> k)) for k in range(8)] + [bool(pf1r & (1 << k)) for k in range(8)] \
        + [bool(pf0 & (0x80 >> k)) for k in range(4)]
    return left + right


# Sound. Channel 1 plays an effect: notes of 8 frames, each dying away, as
# (AUDC, [AUDF, ...]). Channel 0 is the attack: footsteps while it searches,
# faster and higher with every wall it is through; a falling note as it
# drops through a gap; a knock when it pokes at a plug.
NOTE = 8
EFFECTS = (("PLACE", 12, [14]), ("REMOVE", 12, [26]), ("LAUNCH", 12, [31, 31]), ("FAIL", 8, [6, 18]),
           ("CAUGHT", 4, [19, 14, 9]), ("BREACH", 6, [2, 3, 4, 5, 7, 7]))
SFX_C, SFX_F, SFX = [0], [0xFF], {}        # the notes in one list, each effect ended by $FF; place 0 is silence
for _name, _c, _notes in EFFECTS:
    SFX[_name] = len(SFX_F)
    SFX_C += [_c] * len(_notes) + [0]
    SFX_F += _notes + [0xFF]
STEP_MASK = (15, 7, 3)          # a footstep every 16, 8, 4 frames by level
STEP_F = (24, 19, 14)           # and its pitch: AUDC 12
STEP_C, STEP_V, STEP_ON = 12, 6, 2
DROP_C, DROP_V, DROP_F0 = 4, 5, 4
KNOCK_C, KNOCK_F, KNOCK_V = 8, 12, 8

# The room's states, and the attack's.
EDIT, CHOOSE, ATTACK, OVER = 1, 2, 3, 4
THINK, MOVE, DROP, POKE, CAUGHT, BREACH = 0, 1, 2, 3, 4, 5


class Did:
    def __init__(self, rng=SEED):
        self.rng = rng
        self.won = self.lost = 0
        self.sfx = self.sage = self.ticks = 0
        self.new_board()

    # ---- the dice: the cartridge's sixteen-bit shift, as its bytes go ----
    def rand(self):
        hi, lo = self.rng >> 8, self.rng & 0xFF
        c = hi & 1                          # lda hi / lsr
        a = (lo >> 1) | (c << 7)            # lda lo / ror
        c = lo & 1
        hi ^= a                             # eor hi / sta hi
        a = hi
        a, c = (a >> 1) | (c << 7), a & 1   # ror
        lo ^= a                             # eor lo / sta lo
        hi ^= lo                            # eor hi / sta hi
        self.rng = hi << 8 | lo
        return hi

    # ---- the board -------------------------------------------------------
    def new_board(self):
        """Fresh gaps, nothing plugged, the cursor on the attacker."""
        self.gap = []
        for w in range(3):
            off = self.rand() & 3
            if N[w] == 5 and off == 3:
                off = 1
            for i in range(N[w]):
                self.gap.append(i * PITCH[w] + off + (self.rand() & 3))
        self.plug = [0] * 14                # 0 open, else the control's number + 1; +128 failed
        self.cw, self.cg = 0, 0
        self.state = EDIT
        self.home()

    def home(self):
        """The attacker back in the sky, failed controls mended."""
        self.plug = [p & 0x7F for p in self.plug]
        self.ax, self.ay = X_HOME, Y[0]
        self.level = 0
        self.phase = THINK
        self.clock = 0

    def is_open(self, w, i):
        p = self.plug[FIRST[w] + i]
        return p == 0 or p >= 0x80

    def walls(self, true=True):
        """The 12 playfield bytes: each wall's PF1 left, PF2 left, PF2 right,
        PF1 right, with the playfield mirrored. true: plugged gaps filled.
        Otherwise every gap is shown open: the two are drawn on alternate
        lines, so a plugged gap is striped."""
        out = []
        for w in range(3):
            b4 = [0xFF] * 4
            for i in range(N[w]):
                if true and not self.is_open(w, i):
                    continue
                for b in (self.gap[FIRST[w] + i], self.gap[FIRST[w] + i] + 1):
                    b4[b >> 3] &= ~((0x80 >> (b & 7)) if (b >> 3) % 2 == 0 else (1 << (b & 7))) & 0xFF
            out += b4
        return out

    def blocks(self, w, true=True):
        """Wall w as the 40 blocks across the screen, True where there is wall."""
        return pf_row(0xF0, *self.walls(true)[w * 4:w * 4 + 4])

    def playfield(self):
        """The kernel's 128 lines of playfield, 40 blocks each."""
        blank = [False] * 40
        rows = [blank] * 128
        n = (self.clock + 7) >> 3
        for y in range(L_CLOCK, L_CLOCK + CLOCK_LINES):
            rows[y] = pf_row(0, CLK1[n], CLK2[n], CLK2[n], CLK1[n])
        for y in range(L_WALL[0], L_FLOOR):
            rows[y] = pf_row(0xF0, 0, 0, 0, 0)                  # the pillars
        for w in range(3):
            for k in range(WALL_LINES):                         # a plugged gap is striped
                rows[L_WALL[w] + k] = self.blocks(w, k % 2 == 0)
        rows[L_FLOOR] = rows[L_FLOOR + 1] = [True] * 40
        rows[L_MARK] = pf_row(0, G_C, G_I, G_I, G_A)            # where full is
        c, i, a = self.cia()
        for k in range(18):                                     # 9 steps of 2 lines, from the bottom
            y = 17 - k
            rows[L_GAUGE + k] = pf_row(0, G_C * (y < 2 * c), G_I * (y < 2 * i), G_I * (y < 2 * i), G_A * (y < 2 * a))
        for k in range(15):
            r = k // 3
            rows[L_LETTER + k] = pf_row(0, GLY_C[r], GLY_I[r], GLY_I[r], GLY_A[r])
        return rows

    def missiles(self):
        """(lines, left edge) of the attacker, and of the cursor when it shows."""
        att = (list(range(self.ay, self.ay + AH)), self.ax)
        cx = X_HOME - 2 if self.cw == 0 else 16 + 4 * self.gap[FIRST[self.cw - 1] + self.cg]
        cur = (list(range(CUR_Y[self.cw], CUR_Y[self.cw] + CH)), cx)
        return att, (cur if self.state in (EDIT, CHOOSE) else None)

    def cia(self):
        """The three gauges, 0 to 9."""
        t = [0, 0, 0]
        for p in self.plug:
            if p & 0x7F:
                for k in range(3):
                    t[k] += CONTROLS[(p & 0x7F) - 1][3 + k]
        return [min(9, v) for v in t]

    # ---- the cursor and the controls ---------------------------------------
    def nearest(self, w, block, want=None):
        """The gap of wall w nearest to a block; the lowest of equals.
        want: None any gap, True open ones, False plugged ones."""
        best, bd = None, 999
        for i in range(N[w]):
            if want is not None and self.is_open(w, i) != want:
                continue
            d = abs(self.gap[FIRST[w] + i] - block)
            if d < bd:
                best, bd = i, d
        return best

    def cur_block(self):
        return 15 if self.cw == 0 else self.gap[FIRST[self.cw - 1] + self.cg]

    def free(self, c):
        return all((p & 0x7F) != c + 1 for p in self.plug)

    def step_choice(self, d):
        """The next control of the cursor's layer, by d, that is in no gap."""
        layer = self.cw - 1
        k = self.csel - CTL_FIRST[layer]
        while True:
            k = (k + d) % CTL_N[layer]
            if self.free(CTL_FIRST[layer] + k):
                self.csel = CTL_FIRST[layer] + k
                return

    def press(self, stick="", fire=False, reset=False):
        """One new push of the stick or a button. Fire first, then RESET,
        then up, down, left, right: one a frame."""
        if self.state == EDIT:
            if fire:
                if self.cw == 0:
                    self.launch()
                else:
                    g = FIRST[self.cw - 1] + self.cg
                    if self.plug[g]:
                        self.plug[g] = 0
                        self.effect("REMOVE")
                    else:
                        self.csel = CTL_FIRST[self.cw - 1] + CTL_N[self.cw - 1] - 1
                        self.step_choice(1)         # the layer's first free control
                        self.state = CHOOSE
            elif reset:
                self.new_board()
            elif "U" in stick:
                if self.cw > 0:
                    b = self.cur_block()
                    self.cw -= 1
                    self.cg = self.nearest(self.cw - 1, b) if self.cw else 0
            elif "D" in stick:
                if self.cw < 3:
                    b = self.cur_block()
                    self.cw += 1
                    self.cg = self.nearest(self.cw - 1, b)
            elif "L" in stick:
                if self.cw and self.cg > 0:
                    self.cg -= 1
            elif "R" in stick:
                if self.cw and self.cg < N[self.cw - 1] - 1:
                    self.cg += 1
        elif self.state == CHOOSE:
            if fire:
                self.plug[FIRST[self.cw - 1] + self.cg] = self.csel + 1
                self.state = EDIT
                self.effect("PLACE")
            elif "U" in stick or "D" in stick:
                self.state = EDIT
            elif "L" in stick:
                self.step_choice(-1)
            elif "R" in stick:
                self.step_choice(1)
        elif self.state == OVER:
            if fire:
                self.home()
                self.state = EDIT
            elif reset:
                self.new_board()

    # ---- the attack ----------------------------------------------------------
    def launch(self):
        self.home()
        self.state = ATTACK
        while True:                         # a roll of 0 to 99
            r = self.rand() & 127
            if r < D_SPAN:
                break
        self.clock = self.d0 = D_MIN + r
        self.probing = self.poke = self.failed = False
        self.ticks = 0
        self.effect("LAUNCH")

    def think(self):
        if self.level == 3:
            self.phase, self.state = BREACH, OVER
            self.lost = min(99, self.lost + 1)
            self.effect("BREACH")
            return
        w = self.level
        ab = (self.ax - 18) >> 2
        opens = [i for i in range(N[w]) if self.is_open(w, i)]
        self.fast = False
        if opens:
            self.poke = False
            if w == 0:                      # in at any open gap: they cannot see the board
                r = self.rand() & 7
                while r >= len(opens):
                    r -= len(opens)
                g = opens[r]
                self.fast = True
            elif w == 1:                    # then the least searching to the vault
                g, bd = None, 999
                for i in opens:
                    d = abs(self.gap[FIRST[1] + i] - ab)
                    n = self.nearest(2, self.gap[FIRST[1] + i], True)
                    if n is not None:
                        d += abs(self.gap[FIRST[2] + n] - self.gap[FIRST[1] + i])
                    if d < bd:
                        g, bd = i, d
            else:
                g = self.nearest(2, ab, True)
        else:                               # a sealed wall: probe the plugs along it
            self.poke = True
            if not self.probing:
                g = self.nearest(w, ab)
                self.probing = True
            else:
                g = self.tgt + (1 if self.rand() & 1 else -1)
                if g < 0:
                    g = 1
                if g >= N[w]:
                    g = N[w] - 2
        self.tgt = g
        self.tx = 18 + 4 * self.gap[FIRST[w] + g]
        self.phase = MOVE

    def tick(self):
        """One of the detection clock's ticks. True if that was the last."""
        self.clock -= 1
        if self.clock == 0:
            self.phase, self.state = CAUGHT, OVER
            self.won = min(99, self.won + 1)
            self.effect("CAUGHT")
            return True
        return False

    def step(self):
        """One step of the attack: every second frame."""
        if self.state != ATTACK:
            return
        if self.phase == THINK:
            self.think()
        elif self.phase == MOVE:
            if self.ax == self.tx:
                self.phase, self.pk = (POKE if self.poke else DROP), 0
            elif self.fast:
                self.ax += 4 if self.tx > self.ax else -4
            else:
                self.ax += 1 if self.tx > self.ax else -1
                self.tick()
        elif self.phase == DROP:
            self.ay += 2
            if self.ay == Y[self.level + 1]:
                self.level += 1
                self.probing = False
                self.phase = THINK
        elif self.phase == POKE:
            self.ay += 2 if self.pk < 4 else -2
            self.pk += 1
            if not self.tick() and self.pk == 8:
                if self.rand() < FAIL:
                    self.plug[FIRST[self.level] + self.tgt] |= 0x80
                    self.failed = True
                    self.effect("FAIL")
                self.phase = THINK

    def frame(self):
        """One frame of an attack: a step every second one."""
        self.ticks = (self.ticks + 1) & 0xFF
        if self.ticks % 2 == 0:
            self.step()

    # ---- sound ---------------------------------------------------------------
    def effect(self, name):
        self.sfx, self.sage = SFX[name], 0

    def sound(self):
        """A frame's sound, after its push or its step: (AUDC, AUDF, AUDV)
        for channel 0 and for channel 1. A volume of 0 is silence."""
        ch1 = (0, 0, 0)
        if self.sfx:
            ch1 = (SFX_C[self.sfx], SFX_F[self.sfx], 14 - 2 * self.sage)
            self.sage += 1
            if self.sage == NOTE:
                self.sage = 0
                self.sfx += 1
                if SFX_F[self.sfx] == 0xFF:
                    self.sfx = 0
        ch0 = (0, 0, 0)
        if self.state == ATTACK:
            if self.phase == MOVE and not self.fast and (self.ticks & STEP_MASK[self.level]) < STEP_ON:
                ch0 = (STEP_C, STEP_F[self.level], STEP_V)
            elif self.phase == DROP:
                ch0 = (DROP_C, DROP_F0 + self.ay - Y[self.level], DROP_V)
            elif self.phase == POKE and 3 <= self.pk < 6:
                ch0 = (KNOCK_C, KNOCK_F, KNOCK_V)
        return ch0, ch1

    def verdict(self):
        """Which line the cartridge shows when the attack is over, 0 to 4."""
        if self.phase == CAUGHT:
            return 1 if self.poke else 0
        if self.failed:
            return 2
        return 3 if self.d0 - self.clock < LINED_UP else 4

    def lines(self):
        """The status line and the line under it, as the cartridge writes them."""
        rec = records()
        if self.state == CHOOSE:
            return rec[self.csel], rec[R_CHOOSE]
        score = f"  CAUGHT  {self.won:02d} BREACHED {self.lost:02d}"
        if self.state == ATTACK:
            if self.poke:
                return rec[R_PROBE + (self.plug[FIRST[self.level] + self.tgt] & 0x7F) - 1], score
            return rec[R_ATTACK], score
        if self.state == OVER:
            return rec[R_VERDICT + self.verdict()], score
        if self.cw == 0:
            return rec[R_LAUNCH], score
        p = self.plug[FIRST[self.cw - 1] + self.cg]
        return (rec[p - 1] if p else rec[R_OPEN + self.cw - 1]), score

    def run(self):
        """A whole attack. -> True if contained."""
        n = 0
        while self.state == ATTACK:
            self.step()
            n += 1
        self.steps = n
        return self.phase == CAUGHT

    def show(self):
        out = []
        for w in range(3):
            t, b = self.blocks(w, True), self.blocks(w, False)
            out.append("".join("#" if b[k] else ("=" if t[k] else " ") for k in range(40)))
        return "\n".join(out)


# ---- the room's moment, as numbers ------------------------------------------
def contained(make, runs=400):
    """Of `runs` attacks on boards made by make(game), the share contained.
    One game, so each attack has fresh dice, as attacks in the cartridge do."""
    g = Did()
    won = 0
    for _ in range(runs):
        make(g)
        g.launch()
        won += g.run()
    return won / runs


def lined_up(g):
    """One gap left open in each wall, one under another."""
    g.gap = [0, 6, 14, 20, 26, 1, 7, 14, 21, 27, 2, 14, 20, 28]
    g.plug = [1, 2, 0, 3, 4, 6, 7, 0, 8, 9, 11, 0, 12, 13]


def spread(g):
    """One gap left open in each wall, as far apart as the walls allow."""
    g.gap = [0, 6, 14, 20, 26, 1, 7, 14, 21, 27, 2, 14, 20, 28]
    g.plug = [0, 1, 2, 3, 4, 6, 7, 8, 9, 0, 0, 11, 12, 13]      # open: far left, far right, far left


def zigzag(g):
    """A budget's worth: eight controls, six gaps left open, two a wall, none near the next."""
    g.gap = [0, 6, 14, 20, 26, 1, 7, 14, 21, 27, 2, 14, 20, 28]
    g.plug = [0, 0, 1, 2, 3, 6, 7, 8, 0, 0, 0, 0, 11, 12]


def sealed_one(g):
    """The first wall sealed, and a straight drop behind it."""
    g.gap = [0, 6, 14, 20, 26, 1, 7, 14, 21, 27, 2, 14, 20, 28]
    g.plug = [1, 2, 3, 4, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0]


def sealed_all(g):
    g.gap = [0, 6, 14, 20, 26, 1, 7, 14, 21, 27, 2, 14, 20, 28]
    g.plug = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]


def fresh(g):
    """A new board with nothing plugged: what a player meets first."""
    g.new_board()


def checks():
    """The moment, as (ok, text) for the test."""
    r = []
    a = contained(lined_up)
    r.append((a == 0, f"one gap a wall, one under another: contained {a:.0%} of 400 attacks (never)"))
    a = contained(fresh)
    r.append((a < 0.25, f"400 fresh boards, nothing plugged: contained {a:.0%} (seldom)"))
    a = contained(zigzag)
    r.append((0.75 <= a <= 0.95, f"eight controls, six gaps left well apart: contained {a:.0%} (about 85%)"))
    a = contained(spread)
    r.append((a == 1, f"one gap a wall, as far apart as they go: contained {a:.0%}"))
    a = contained(sealed_one)
    r.append((0.6 <= a <= 0.9, f"one wall sealed, a straight drop behind it: contained {a:.0%} (a sealed wall is not no risk)"))
    a = contained(sealed_all, 2000)
    r.append((0.9 <= a < 1, f"every gap plugged: contained {a:.1%} of 2,000 (nearly, and not always)"))
    return r


if __name__ == "__main__":
    g = Did()
    print("the first board (# wall, = a plugged gap):")
    g.plug[1], g.plug[7] = 2, 8
    print(g.show())
    print("gaps:", g.gap, " the gauges:", g.cia())
    for ok, text in checks():
        print(("  ok    " if ok else "  FAIL  ") + text)
