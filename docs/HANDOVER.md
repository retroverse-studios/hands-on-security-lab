# Handover: starting Hands-on Security Lab

Written 2026-11-29 at the end of the session that built Hands-on AI Lab and lifted the lab kit out of it. For whoever picks this up next, person or AI. Michael Borck sets the direction and decides.

## What exists

Three folders side by side:

| Folder | What | State |
|---|---|---|
| `atari-lab-kit` | The framework: the frame, the 96 by 80 picture, text, cursor, menu, multiply, a cycle-exact 6507, test tools. Its manual is `KIT.md` | On GitHub as `retroverse-studios/atari-lab-kit`, public |
| `ai-on-the-2600` | Hands-on AI Lab: four rooms, live at hands-on-ai.retroverse.studio | On GitHub as `retroverse-studios/hands-on-ai-lab` |
| `hands-on-security-lab` | **This one.** A scaffold: a menu with one room, Defence in Depth, which is a help page and nothing more | On GitHub as `retroverse-studios/hands-on-security-lab`, **private** for now |

In this folder:

- `make` builds `build/hands-on-security-lab.bin`, 128K, cartridge type 3E. `make test` passes.
- `kit/` is a copy of the lab kit. **Do not edit it here.**
- `docs/01-plan.md` is the plan, `docs/rooms/defence-in-depth.md` the game's design, `docs/decisions.md` what is settled.
- `play/` is the browser player. There is no landing page yet.

## Read, in this order

1. `kit/KIT.md`. All of it. It is the contract for a room, and its last section is a list of mistakes already made once.
2. `../atari-lab-kit/example/`: a whole cartridge in 300 lines, with its test. `src/rooms/bars.inc` is a room with a kernel of its own, which Defence in Depth needs.
3. `docs/rooms/defence-in-depth.md`, then the toy's own specification it points to.
4. One finished room in the AI lab, with its model and test, to see the pattern whole. The Chaos game is the shortest: `../ai-on-the-2600/src/rooms/chaos.inc`, `sims/chaos_model.py`, `tests/test_chaos.py`, `docs/rooms/chaos-game.md`.
5. The atari-2600 skill, if working as Claude: its checker runs ROMs without a window (`--cart 3E` for these), and its `gotchas.md` holds what was learned the hard way.

## How the AI lab's rooms were made, and why

Every room went through the same steps, and every bug found was found by them.

1. **A Python model first**, in `sims/`, in whole numbers the 6507 can do exactly. The model is tuned and its "wait, what?" moment is checked as numbers before any 6507 code exists.
2. **The 6507 code**, in units of work that each fit the time left in a frame. Each unit's longest time is measured with `make run`, never guessed.
3. **A test that drives the room with the joystick** in the kit's 6507 and compares its variables and picture with the model's, exactly, plus every frame 262 lines.
4. **A look at the screen** in a second emulator, because the 6507 model draws nothing.
5. **The room's spec** in `docs/rooms/`, with what was measured.

When the cartridge and the model disagree, the test says at which step, and the frame-by-frame runner prints the last 40 instructions before a crash. That is how each of the AI lab's bugs took minutes to find.

## First tasks, suggested

1. **The model**: `sims/did_model.py`. Walls, gaps, the attacker's path, the detection clock, the sealed-wall probing. Tune it until a well-spread board is contained about 85% of the time and a lined-up one never, as the toy is. Decide wrap or no wrap there.
2. **The picture**: a kernel of its own for three coloured walls with gaps, from 15 bytes of zero page, with the kit's text lines under it. This is the one hard piece of 6507 work. The 40-block playfield timing is solved in B3/S23's `fastkernel.inc` (path in the design page).
3. **Level 1**: the cursor, placing and removing controls, launching the attack, the attacker moving, caught or breached. With its test.
4. Levels 2 and 3.

## Things to know

- **The kit is shared.** Hands-on AI Lab is being worked on in another session at the same time. A change to the kit is made in `../atari-lab-kit`: pull, change one thing, `make test` there, commit, add a line to its `CHANGES.md`, then copy it in here with `python3 ../atari-lab-kit/tools/vendor.py .`. `make test` here fails if `kit/` was edited in place.
- **What this game will want from the kit and does not have**: sound; perhaps a way to position a sprite from a room's kernel. Add them to the kit, not here, so the AI lab gets them too. The fixed slice has about 400 bytes free.
- **A room has 86 bytes of memory** and a 2K slice. A game in three levels with 16 named controls is a lot of text: put strings in the data slice or a slice of their own, and reach them as the help pages are reached.
- **The menu holds four rooms** until the kit's menu has pages.
- **Michael's rules for these cartridges**: no ARM or other processor in the cartridge; any bank switching is fine; paddles, SaveKey and AtariVox are welcome later. He owns an UnoCart, a PlusCart and a Harmony and can test on a real console. The 3E format has not yet been tried on them: `kit/tests/3e/HARDWARE.md`.
- **Record as you go**, as the AI lab does: `docs/decisions.md` for what Michael decides, in his words; `docs/sources.md` for where each claim comes from and whether it was measured, read or remembered.
- **This repository is private on GitHub.** Ask Michael before making it public or putting up a site. The AI lab's repository and site were set up at his word.

## Not checked

- The judgements of which Security Toys fit a 2600 were made from their READMEs and specifications. None was played, and none of the 2600 versions has been tried.
- The kernel-of-its-own hook is tested with colour bars in the kit's example, in two emulators. It has not been used for a playfield picture with a sprite, which is what this game needs.
- No lab ROM has run on a real console.
