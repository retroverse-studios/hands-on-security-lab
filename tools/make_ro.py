#!/usr/bin/env python3
"""Write Rule Order's tables into the ROM from its model.

    python3 tools/make_ro.py build/gen/ro_tab.inc

The rules, the traffic, their names and the starting order are written
down once, in sims/ro_model.py.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import ro_model as m

b = lambda xs: ", ".join(str(x) for x in xs)
with open(sys.argv[1], "w") as f:
    f.write("; Rule Order's tables, from sims/ro_model.py by tools/make_ro.py. Do not edit.\n")
    f.write(f"RO_STEP = {m.STEP}\nRO_REST = {m.REST}\nRO_BALL_X = {m.BALL_X}\nRO_BALL_DY = {m.BALL_DY}\n")
    f.write(f"RO_L_HEAD = {m.L_HEAD}\nRO_L_FLOW = {m.L_FLOW}\nRO_L_SCORE = {m.L_SCORE}\n")
    f.write(f"RoRow   .byte {b(m.ROWS)}\n")
    f.write(f"RoStart .byte {b(m.START)}\n")
    f.write(f"RoMatch .byte {b(sum(1 << x for x in r[2]) for r in m.RULES)}\n")
    f.write(f"RoVerb  .byte {b(r[1] for r in m.RULES)}\n")
    f.write(f"RoShould .byte {b(w for _, w in m.FLOWS)}\n")
    f.write(f"RoNameAt .byte {b(13 * i for i in range(len(m.RULES)))}\n")
    f.write("RoName\n" + "".join(f'        .byte "{r[0]}"\n' for r in m.RULES))
    f.write(f"RoFlowAt .byte {b(7 * i for i in range(len(m.FLOWS)))}\n")
    f.write("RoFlow\n" + "".join(f'        .byte "{n}"\n' for n, _ in m.FLOWS))
    f.write(f'RoVerbTx .byte "{"".join(m.VERB)}"\n')
    f.write(f'RoHead  .byte "{m.HEAD}"\n')
    f.write('RoScore .byte "RIGHT: 0 OF 5  UNUSED: 0"\n')
print("Rule Order's tables")
