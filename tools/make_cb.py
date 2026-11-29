#!/usr/bin/env python3
"""Write the Cipher Bureau's message and text into the ROM from its model.

    python3 tools/make_cb.py build/gen/cb_tab.inc
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import cb_model as m

with open(sys.argv[1], "w") as f:
    f.write("; The Cipher Bureau's tables, from sims/cb_model.py by tools/make_cb.py. Do not edit.\n")
    f.write(f"CB_LEN = {len(m.TEXT)}\nCB_SEED = {m.SEED}\nCB_BAR_BASE = {m.BAR_BASE}\nCB_BAR_MAX = {m.BAR_MAX}\n")
    f.write(f"CB_ROW_SENT = {m.ROWS[0]}\nCB_ROW_TOP = {m.ROWS[1]}\nCB_ROW_REAL = {m.ROWS[2]}\nCB_ROW_N = {m.ROWS[6]}\n")
    f.write("CbMask  .byte " + ", ".join(str(x) for x in m.MASK) + "\n")
    f.write("CbText\n")
    for i in range(0, len(m.TEXT), 32):
        f.write(f'        .byte "{m.TEXT[i:i + 32]}"\n')
    f.write("CbStat\n" + "".join(f'        .byte "{s}"\n' for s in m.STATIC))
    f.write("CbStatRow .byte " + ", ".join(str(r) for r in m.ROWS[3:] for _ in (0, 1)) + "\n")
print("the Cipher Bureau's tables")
