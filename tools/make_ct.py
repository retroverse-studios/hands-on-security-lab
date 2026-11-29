#!/usr/bin/env python3
"""Write Crack Time's text and tables into the ROM from its model.

    python3 tools/make_ct.py build/gen/ct_text.inc build/gen/ct_tab.inc

ct_text.inc goes in the data slice: the room's lines of 24 characters.
ct_tab.inc goes in the room's slice: where each line is, the rounds for
each way of keeping a word, and the guesses to a column of the bar.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import ct_model as m

text, tab = sys.argv[1], sys.argv[2]
recs = m.records()
with open(text, "w") as f:
    f.write("; Crack Time's text, from sims/ct_model.py by tools/make_ct.py. Do not edit.\n")
    f.write("CtRec\n")
    for r in recs:
        f.write(f'        .byte "{r}"\n')
    f.write(f'CtStoreNm .byte "{"".join(m.STORE)}"\n')
with open(tab, "w") as f:
    f.write("; Crack Time's tables, from sims/ct_model.py by tools/make_ct.py. Do not edit.\n")
    for name in ("R_SITE", "R_HINT", "R_GUESS", "R_SPEED", "R_TIME", "R_KNOB", "R_NONE", "R_DONE", "R_WORST"):
        f.write(f"CT_{name} = {getattr(m, name)}\n")
    f.write("CtRecLo .byte " + ", ".join(f"<(CtRec+{24 * i})" for i in range(len(recs))) + "\n")
    f.write("CtRecHi .byte " + ", ".join(f">(CtRec+{24 * i})" for i in range(len(recs))) + "\n")
    f.write("CtRounds .byte " + ", ".join(str(max(1, x)) for x in m.ROUNDS) + "\n")
    steps = [0] + [m.bar_step(n) for n in range(1, m.MAXLEN + 1)]
    for part, shift in (("Lo", 0), ("Mid", 8), ("Hi", 16)):
        f.write(f"CtStep{part} .byte " + ", ".join(str((s >> shift) & 255) for s in steps) + "\n")
print(f"{len(recs)} lines of text")
