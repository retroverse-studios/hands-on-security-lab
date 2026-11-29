"""Write Defence in Depth's text and tables as dasm source, from the model.

    python3 tools/make_did.py TEXT.inc TABLES.inc PICTURE.inc

The model in sims/did_model.py is the one place the controls, their names
and what they add to C, I and A are written down. TEXT.inc goes in the data
slice: every line the room shows, 24 characters each. TABLES.inc goes in
the slice with the rules, PICTURE.inc in the one with the kernel.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sims"))
import did_model as dm  # noqa: E402


def main():
    text, tables, picture = sys.argv[1:4]
    rec = dm.records()
    assert all(len(r) == 24 and all(32 <= ord(c) <= 95 for c in r) for r in rec), "a line is not 24 characters of the font"
    with open(text, "w") as f:
        f.write("; Written by tools/make_did.py from sims/did_model.py. Do not edit.\n")
        for k in ("R_PROBE", "R_OPEN", "R_LAUNCH", "R_ATTACK", "R_VERDICT", "R_CHOOSE", "R_SCORE"):
            f.write(f"{k:<10} = {getattr(dm, k)}\n")
        f.write("DidTRec\n")
        for i, r in enumerate(rec):
            f.write(f'        .byte "{r}"    ; {i}\n')
    with open(tables, "w") as f:
        f.write("; Written by tools/make_did.py from sims/did_model.py. Do not edit.\n")
        f.write("; What each control adds to C, to I and to A.\n")
        for k, name in enumerate(("DidAddC", "DidAddI", "DidAddA")):
            f.write(f"{name} .byte " + ", ".join(str(c[3 + k]) for c in dm.CONTROLS) + "\n")
        for k in ("SEED", "X_HOME", "D_MIN", "D_SPAN", "FAIL", "LINED_UP"):
            f.write(f"DM_{k:<9} = {getattr(dm, k)}\n")
        f.write("DidY    .byte " + ", ".join(str(v) for v in dm.Y) + "\n")
        f.write("DidN    .byte " + ", ".join(str(v) for v in dm.N) + "\n")
        f.write("DidFirst .byte " + ", ".join(str(v) for v in dm.FIRST) + "\n")
        f.write("DidLastGap .byte " + ", ".join(str(a + b - 1) for a, b in zip(dm.FIRST, dm.N)) + "\n")
        f.write("DidPitch .byte " + ", ".join(str(v) for v in dm.PITCH) + "\n")
        f.write("DidCtlFirst .byte " + ", ".join(str(v) for v in dm.CTL_FIRST) + "\n")
        f.write("DidCtlLast .byte " + ", ".join(str(a + b - 1) for a, b in zip(dm.CTL_FIRST, dm.CTL_N)) + "\n")
    def table(f, name, values):
        f.write(f"{name:<9} .byte " + ", ".join(f"${v:02X}" for v in values) + "\n")

    with open(picture, "w") as f:
        f.write("; Written by tools/make_did.py from sims/did_model.py. Do not edit.\n")
        for k in ("L_SKY", "L_FLOOR", "L_MARK", "L_GAUGE", "L_LETTER", "AH", "CH"):
            f.write(f"DM_{k:<9} = {getattr(dm, k)}\n")
        for w in range(3):
            f.write(f"DM_L_WALL{w + 1} = {dm.L_WALL[w]}\n")
        f.write(f"DM_G_C = {dm.G_C}\nDM_G_I = {dm.G_I}\nDM_G_A = {dm.G_A}\n")
        f.write("; The detection clock's bar by its length, 0 to 15 steps: lit from the\n; middle outwards, so it shrinks from both ends. Green, yellow, red.\n")
        table(f, "DidClk2", dm.CLK2)
        table(f, "DidClk1", dm.CLK1)
        table(f, "DidClkCol", dm.CLKCOL)
        f.write("; The letters, bottom line first, 3 lines a row.\n")
        for name, g in (("DidGlyC", dm.GLY_C), ("DidGlyI", dm.GLY_I), ("DidGlyA", dm.GLY_A)):
            table(f, name, [v for v in reversed(g) for _ in range(3)])
        f.write("; Sound. The effects' notes in one list, each effect ended by $FF.\n")
        for name, at in dm.SFX.items():
            f.write(f"SFX_{name:<7} = {at}\n")
        table(f, "DidSfxC", dm.SFX_C)
        table(f, "DidSfxF", dm.SFX_F)
        f.write("; The attack's footsteps by level, the drop and the knock.\n")
        table(f, "DidStepMask", dm.STEP_MASK)
        table(f, "DidStepF", dm.STEP_F)
        table(f, "DidLevelY", dm.Y)
        for k in ("NOTE", "STEP_C", "STEP_V", "STEP_ON", "DROP_C", "DROP_V", "DROP_F0", "KNOCK_C", "KNOCK_F", "KNOCK_V"):
            f.write(f"DM_{k:<9} = {getattr(dm, k)}\n")
        f.write("; The cursor's last line: over the attacker, over each wall.\n")
        table(f, "DidCurY", [y + dm.CH - 1 for y in dm.CUR_Y])


if __name__ == "__main__":
    main()
