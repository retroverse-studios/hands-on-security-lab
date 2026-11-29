# Sources

Where each claim in this folder comes from, and how it was read.

## 1. Measured

| Claim | Where it comes from |
|---|---|
| The cartridge builds to 131,072 bytes. The menu, the way into Defence in Depth's help page and its game, SELECT back from both, every frame 262 lines | `tests/test_scaffold.py`, run 2026-11-29 |
| Defence in Depth, level 1: the cartridge's variables are the model's after every frame, over about 10,800 frames; its walls, gauges, text and playfield are the model's at 17 points; all five verdicts turn up; every frame is 262 lines | `tests/test_did.py`, run 2026-11-29 in the kit's 6507 |
| The sound registers are the model's after every frame; the menu is quiet after SELECT in the middle of a note | The same test. What is sent to the sound chip, not how it sounds: nobody has listened |
| How often each kind of board is contained: the table in `rooms/defence-in-depth.md` | `python3 sims/did_model.py`, 400 attacks a board, 2,000 for the fully plugged one |
| The longest each unit of work takes: the table in the same page | `make run` with a script of pushes, and a second script that plugs all 14 gaps, 2026-11-29 |
| The picture: walls, gaps, stripes, cursor, attacker, clock, gauges, text. The attacker waits at clocks 78 to 81; the cursor sat at 92 to 99 over a gap at block 19 | Screenshots from the atari-2600 checker's emulator (6502.ts, `--cart 3E`), looked at by Claude, 2026-11-29. Not Stella, not Gopher2600, not a console, not a person playing |
| What the lab kit does and how fast | The kit's own tests and Hands-on AI Lab's, in those folders. `kit/KIT.md` and `../ai-on-the-2600/docs/sources.md` |

## 2. Read

| Claim | How it was read |
|---|---|
| The mirrored playfield: left and right halves written in one line, the right PF2 on cycle 48 | `../game-of-life/games/01-b3s23/src/kernel.inc` and the atari-2600 skill's `gotchas.md`, "Learned on B3/S23". By the same author |
| Defence in Depth's rules: the three levels, the 16 controls with their costs and C, I, A values, 14 gaps, the attacker's path, the detection time of 1.0 to 3.8 seconds, the 9% chance a probed control fails, the funding odds, level 3's threats and costs | [`defence-in-depth/SPECIFICATION.md`](https://github.com/michael-borck/security-toys/blob/main/defence-in-depth/SPECIFICATION.md) in the security-toys repository, read 2026-11-29. The toy itself was not played |
| What the other Security Toys teach | That repository's `README.md`, and the first section of `crack-time/SPEC.md` and `rule-order/SPEC.md`, read the same day |
| The landing page's numbers: how often each board is contained | `sims/did_model.py`, `checks()`, run 2026-11-29. 400 attacks a board, 2,000 for every gap plugged, of which 1,998 were contained |
| The landing page's screenshots in `assets/` | Taken 2026-11-29 from `downloads/hands-on-security-lab.bin` with the atari-2600 skill's `check.mjs` (the 6502.ts engine, as the browser player), a script of stick pushes, and `kit/tools/look.py` to lay each pair of frames over each other. One game: eleven gaps plugged, an attack, caught at frame 1239. `breach.png` is fire on a fresh board |
| That the browser player runs the ROM | `kit/tools/check_page.py`, run 2026-11-29 here: the menu shows in headless Chrome |
| FNV-1a: its starting value `811C9DC5`, its prime `01000193`, and its answers for the empty string, `a` and `foobar` (`811C9DC5`, `E40C292C`, `BF9CF968`) | Remembered, from Fowler, Noll and Vo's published description and test vectors. Not looked up on 2026-11-29. `sims/ct_model.py` checks the three answers, and the cartridge's hash of CAT is the model's |
| Crack Time's speeds and its worst cases | Measured 2026-11-29 in the kit's 6507 by `tests/test_ct.py`, which prints them |
| Rule Order's rules, traffic, starting order and the four orders with their scores | [`rule-order/SPEC.md`](https://github.com/michael-borck/security-toys/blob/main/rule-order/SPEC.md), sections 3 and 4, read 2026-11-29. `sims/ro_model.py` reproduces all four. That 60 of the 720 orders get all five right is the model's own count |
| Detection Dial's events: the three detectors, their bell curves and seeds, the attacks' scores, 4 minutes an alert, 480 a shift | [`detection-dial/SPEC.md`](https://github.com/michael-borck/security-toys/blob/main/detection-dial/SPEC.md) and the toy's `index.html`, read 2026-11-29. `sims/dd_model.py` runs its mulberry32 dice and gets every number in the specification's table |
| That 26 letters can be swapped about in 403 septillion ways | 26! = 403,291,461,126,605,635,584,000,000, worked out in `sims/cb_model.py` |
| That swapping letters leaves letter counts as they were, and E and T commonest in English | The Cipher Bureau's exhibit 02 and its specification, read 2026-11-29. The room's message was chosen and its counts are the model's own |

## 3. Guesses

- Every "fit" in `01-plan.md`. No 2600 version of any toy has been tried.
- That the mirrored playfield's write on cycle 48 shows the same on a real console as in the emulator. B3/S23's gotcha notes say it was confirmed in Gopher2600 for that game; it has not been for this kernel.
- That 30 clocks a second and 0.5 to 3.8 seconds feel right. Worked out from the toy's 150 pixels a second on its 800-pixel stage, and its 1.0 to 3.8 seconds. Nobody has played it.
- That levels 2 and 3 fit. Level 1 uses 82 of the room's 86 bytes of memory.
- That a real published hash can run on a 6507 in a time worth watching.
