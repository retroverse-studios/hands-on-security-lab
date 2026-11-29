# Hands-on Security Lab

Security ideas you can play with, on an Atari 2600. A sibling of [Hands-on AI Lab](https://hands-on-ai.retroverse.studio/), built on the same lab kit. No processor in the cartridge: the console's own 6507 does every sum.

**Status, 2026-11-29: a scaffold.** A menu with one room, Defence in Depth, which so far is a help page. It builds and passes its test. The game is still to be written.

## Read these

1. `docs/HANDOVER.md`: where things stand and where to start.
2. `docs/00-original-concept.md`: the idea, in Michael's words.
3. `docs/01-plan.md`: the plan. Which of Michael's [Security Toys](https://securitytoys.borck.education/) become rooms.
4. `docs/rooms/defence-in-depth.md`: the first room's design. A game in three levels: place the controls, then on a budget, then owning the risk.
5. `kit/KIT.md`: the lab kit's manual. What a room is and how it is tested.
6. `docs/decisions.md`: what is settled and what is open.

## Build

Needs dasm and Python 3 with Pillow.

```
make            # build/hands-on-security-lab.bin, exactly 131,072 bytes, cartridge type 3E
make test       # the checks
make run ARGS="--frames 300 fire@60 fire@120"    # frame by frame, with a profiler
```

## Layout

| Path | What |
|---|---|
| `kit/` | The lab kit: the frame, the picture, text, cursor, menu, a cycle-exact 6507, test tools. A copy of `../atari-lab-kit`. Not edited here |
| `src/main.asm` | The cartridge: its slices, its rooms and their variables |
| `src/rooms/` | One file per room |
| `sims/` | The rooms' Python models, the answer keys. Empty so far |
| `tests/` | The checks |
| `play/` | The browser player |
| `docs/` | The plan, the rooms' designs, the decisions |

## How this is made

Michael Borck sets the direction and decides. The code, the tools that check it and the documents are written with Claude, an AI model made by Anthropic, working in Claude Code, and are checked by the scripts kept beside them.

Source code and ROMs: MIT licence (`LICENSE`). Documents: CC BY-NC-SA 4.0 (`LICENSE-DOCS`). The browser player is Stellerator by Christian Speckner (`play/LICENSE-stellerator.md`). Atari is a trademark of its owner, which has no connection with this project.
