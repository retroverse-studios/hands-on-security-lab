"""Check the cartridge's frame in the kit's cycle-exact 6507 (kit/tools/vcs.py).

    python3 tests/test_scaffold.py        (after make)

The menu, the way into Defence in Depth's help page, into the game, and
back with SELECT. The game itself is checked by tests/test_did.py.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "kit", "tools"))
from labtest import Lab, report     # noqa: E402
from make_font import G             # noqa: E402


def main():
    lab = Lab(os.path.join(ROOT, "build", "hands-on-security-lab.bin"),
              os.path.join(ROOT, "build", "hands-on-security-lab.sym"))
    r = []
    lab.frames(40)
    r.append((lab.text(0, G) == " HANDS-ON SECURITY LAB  ", f"the menu's title: {lab.text(0, G)!r}"))
    r.append((lab.text(24, G).startswith("> DEFENCE IN DEPTH"), f"one room on it: {lab.text(24, G).rstrip()!r}"))
    lab.press(fire=True)
    lab.frames(40)
    r.append((lab.z("room") == 1 and lab.text(0, G) == "    DEFENCE IN DEPTH    " and lab.text(64, G).startswith("FIRE UP TOP"),
              f"fire opens its help page: {lab.text(0, G).strip()!r} ... {lab.text(64, G).strip()!r}"))
    lab.press(fire=True)
    lab.frames(40)
    r.append((lab.z("room") == 2 and lab.text(64, G) == "FIRE:ATTACK  DOWN:DEFEND", f"fire again, the game: {lab.text(64, G).rstrip()!r}"))
    lab.press(select=True)
    lab.frames(40)
    r.append((lab.z("room") == 0 and lab.text(0, G) == " HANDS-ON SECURITY LAB  ", "SELECT goes back to the menu"))
    lab.press(fire=True)
    lab.frames(40)
    lab.press(select=True)
    lab.frames(40)
    r.append((lab.z("room") == 0, "and from the help page too"))
    lab.finish(r)
    report(r)


if __name__ == "__main__":
    main()
