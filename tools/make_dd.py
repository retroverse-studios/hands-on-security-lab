#!/usr/bin/env python3
"""Write Detection Dial's tables into the ROM from its model.

    python3 tools/make_dd.py build/gen/dd_tab.inc

The day's events are made by the toy's own dice, run in sims/dd_model.py.
What goes in the ROM is what the room needs of them: for each detector and
each score from 5 to 100, how many benign events score that or more, and
how tall that score's bar is.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import dd_model as m

def rows(f, name, values):
    f.write(f"{name}\n")
    for i in range(0, len(values), 16):
        f.write("        .byte " + ", ".join(str(v) for v in values[i:i + 16]) + "\n")

with open(sys.argv[1], "w") as f:
    f.write("; Detection Dial's tables, from sims/dd_model.py by tools/make_dd.py. Do not edit.\n")
    f.write(f"DD_T_MIN = {m.T_MIN}\nDD_T_MAX = {m.T_MAX}\nDD_T0 = {m.T0}\nDD_DET0 = {m.DET0}\n")
    f.write(f"DD_BAR_BASE = {m.BAR_TOP + m.BAR_ROWS - 1}\nDD_BALL_Y = {m.BALL_Y}\nDD_SHADE_Y = {m.SHADE_ROWS[0]}\n")
    f.write(f"DD_HOLD = {m.HOLD}\n")
    assert m.EVERY == 2 and m.HOLD % 2 == 0 and len(m.SHADE_ROWS) == 2
    for d in range(3):
        ge = [m.benign(d, t) for t in range(m.T_MIN, m.T_MAX + 1)]
        rows(f, f"DdGeLo{d}", [g & 255 for g in ge])
        # The high bytes only ever fall as the score rises, so they are kept as the 40
        # places where they fall: the high byte at a score is how many of these lie beyond it.
        brk = [next((i for i, g in enumerate(ge) if (g >> 8) < k), len(ge)) for k in range(1, 41)]
        assert all((g >> 8) == sum(1 for b in brk if b > i) for i, g in enumerate(ge))
        rows(f, f"DdGeHi{d}", brk)
        rows(f, f"DdBar{d}", m.heights(d))
    for name in ("GeLo", "GeHi", "Bar"):
        f.write(f"Dd{name}L .byte <Dd{name}0, <Dd{name}1, <Dd{name}2\n")
        f.write(f"Dd{name}H .byte >Dd{name}0, >Dd{name}1, >Dd{name}2\n")
    f.write("DdScore .byte " + ", ".join(str(s) for d in m.DETECTORS for s in d[3]) + "\n")
    f.write("DdPre   .byte " + ", ".join(str(t) for d in range(3) for t in m.presets(d)) + "\n")
    f.write('DdName  .byte "' + "".join(d[0] for d in m.DETECTORS) + '"\n')
    f.write("DdRow   .byte " + ", ".join(str(r) for r in m.ROWS) + "\n")
    # a pin: seven dots, and the first again to make eight
    pin = [(0, y) for y in m.PIN_ROWS] + [(-1, 0), (1, 0), (0, 0)]
    f.write("DdPinDX .byte " + ", ".join(str(x & 255) for x, _ in pin) + "\n")
    f.write("DdPinY  .byte " + ", ".join(str(y) for _, y in pin) + "\n")
    f.write('DdTx    .byte "ALERTS        CAUGHT 0/3"\n')
    f.write('        .byte "REAL: 1 IN       ALERTS "\n')
    f.write('        .byte "ANALYSTS TO READ:    .  "\n')
    f.write('        .byte "SCORE     DETECTOR      "\n')
    f.write('        .byte "REAL: NONE OF THEM      "\n')
print("Detection Dial's tables")
