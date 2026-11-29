# Handover: Hands-on Security Lab

Written 2026-11-29 at the end of the session that built Hands-on AI Lab and lifted the lab kit out of it, and brought up to date the same day when Defence in Depth's level 1 was built. For whoever picks this up next, person or AI. Michael Borck sets the direction and decides.

## What exists

Three folders side by side in `/Volumes/Crucial X9/Projects/retroverse/`:

| Folder | What | State |
|---|---|---|
| `atari-lab-kit` | The framework: the frame, the 96 by 80 picture, text, cursor, menu, multiply, a cycle-exact 6507, test tools. Its manual is `KIT.md` | On GitHub, public, as `retroverse-studios/atari-lab-kit` |
| `ai-on-the-2600` | Hands-on AI Lab: four rooms, live at hands-on-ai.retroverse.studio | On GitHub as `retroverse-studios/hands-on-ai-lab` |
| `hands-on-security-lab` | **This one.** A menu with five rooms: Defence in Depth, playable at its first level of three, Crack Time, Rule Order, Detection Dial and the Cipher Bureau | On GitHub, public since 2026-11-29, as `retroverse-studios/hands-on-security-lab`. Its site is https://hands-on-security.retroverse.studio/ |

In this folder:

- `make` builds `build/hands-on-security-lab.bin`, 128K, cartridge type 3E. `make test` passes, and takes about three minutes: the game's test runs 10,800 frames in a 6507 written in Python.
- **The game is 6507 code.** `src/rooms/did.inc` is what the kit calls, and the kernel. `src/rooms/did_rules.inc` is the rules, in a slice of their own.
- `sims/did_model.py` is the same rules in Python: the answer key `tests/test_did.py` marks the cartridge against. It is not the game. `tools/make_did.py` writes the controls, the text and the picture's tables into the ROM from it, so they are written down once.
- `docs/rooms/defence-in-depth.md` is the room's specification: what is built, what was measured, what is not checked, and the design of levels 2 and 3.
- **Crack Time** is `src/rooms/ct.inc`, with `sims/ct_model.py`, `tools/make_ct.py`, `tests/test_ct.py` and `docs/rooms/crack-time.md`. The console hashes every guess with FNV-1a. It is the pattern for a room in the kit's picture whose work is a long sum cut into passes.
- **Rule Order** is `src/rooms/ro.inc`, with `sims/ro_model.py`, `tools/make_ro.py`, `tests/test_ro.py` and `docs/rooms/rule-order.md`. It is all text, thirteen lines six rows apart, each built in the room's variables and drawn a half at a time. Its text is in its own slice: the kit's `DrawStr` reads a room's slice as well as it reads zero page.
- **Detection Dial** is `src/rooms/dd.inc`, with `sims/dd_model.py`, `tools/make_dd.py`, `tests/test_dd.py` and `docs/rooms/detection-dial.md`. The model runs the toy's own dice and gets its published numbers; the ROM holds what the room needs of them. The console divides for itself, a bit at a time.
- **The Cipher Bureau** is `src/rooms/cb.inc`, with `sims/cb_model.py`, `tools/make_cb.py`, `tests/test_cb.py` and `docs/rooms/cipher-bureau.md`. Exhibit 02 of the toy's six. Its work after a scramble is a little state machine of short units: shuffle, count, pick, clear.
- `kit/` is a copy of the lab kit. **Do not edit it here.** The game's picture needed no change to it; its sound needed one, made in the kit's repository.
- `docs/01-plan.md` is the plan and `docs/decisions.md` what is settled.
- `index.html` is the landing page, with its pictures in `assets/`. `play/` is the browser player and `downloads/` the ROM it plays: run `make release` after a build that should be published. GitHub Pages serves `main`, so a push publishes.
- The painting at the top of the page is made by `tools/make_scene.py`, which rewrites the `<svg class="scene">` in `index.html`. The screenshots in `assets/` are the cartridge's own: `docs/sources.md` says how they were taken.

## Michael has not yet

- **Played Crack Time, Rule Order, Detection Dial or the Cipher Bureau.** The first two were built on 2026-11-29 when he said "Let add more rooms", the last two when he dropped the rest. Each spec ends with the choices made in building it.
- **Said what he thinks of Defence in Depth.** He has started playing level 1 in the browser. Decision 7 in `docs/decisions.md` lists what was chosen while building it, for him to say yes or no to.
- **Heard the sound.** Decision 8. It was built the same day, after he asked whether it was worth adding.
- Said how a level should be chosen. He asked how to change the level: there is no way yet, because there is one level.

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

## Next tasks, suggested

1. **Michael plays the five rooms**, and the choices listed in decision 7 and at the end of each new spec are settled.
2. **Level 2**, the budget. In the model first: a cost for each control, $400k to spend, seeking funding. The controls' lines of text already come from the model, so the cost goes on them there. The room has 4 bytes of memory left: put a gap's place and its control in one byte to get 14 back.
3. **Level 3**, cut down, last.
4. A look in Stella or Gopher2600, and on a console. The kit's own tests run Gopher2600: `kit/tests/3e/gopher_run.py`.

## Things to know

- **The kit is shared.** Hands-on AI Lab is being worked on in another session at the same time. A change to the kit is made in `../atari-lab-kit`: pull, change one thing, `make test` there, commit, add a line to its `CHANGES.md`, then copy it in here with `python3 ../atari-lab-kit/tools/vendor.py .`. `make test` here fails if `kit/` was edited in place.
- **Sound** is the room's own: `DidSound` in `src/rooms/did.inc` writes the sound registers every frame. The kit only makes a new room quiet. The fixed slice has 358 bytes free.
- **The data slice is nearly full**: 107 bytes free. Help pages must be in it, because the kit's `HelpStep` reads only that slice, and a page is 175 bytes. Every room's own text is now in its own slice. Defence in Depth's text is the last big thing in the data slice; moving it would free about 1,000 bytes, but it is drawn through `DataStr` and its slice is full.
- **The menu has two pages** since the fifth room: Defence in Depth, Crack Time, Rule Order and Detection Dial, then the Cipher Bureau.
- **Crack Time's speeds are measured, and move.** A pass either fits before the picture or does not, so a few cycles added to the room's work can change guesses a second by a fifth. `tests/test_ct.py` fails when they drift 10% from `SHORT` and `RATE` in the model; put the measured numbers there, which it prints, and the estimates on screen follow.
- **A room has 86 bytes of memory** and a 2K slice. Defence in Depth's text is in the data slice, drawn through `DataStr` in `src/cart_fixed.inc`, and its rules are in a second slice, called through `DidFar` there. Both are patterns the next room can use.
- **A room with a kernel of its own cannot show a help page in the same room**: the kit's picture is not drawn. So Defence in Depth is two rooms, and its help page sets `nextroom`.
- **Putting a missile in place** is the room's own `DidPos`, a copy of the routine the kit uses for its cursor. If a second room needs it, it belongs in the kit.
- **The kit's menu has pages** since kit d04bb16, so more than four rooms fit.
- **Michael's rules for these cartridges**: no ARM or other processor in the cartridge; any bank switching is fine; paddles, SaveKey and AtariVox are welcome later. He owns an UnoCart, a PlusCart and a Harmony and can test on a real console. The 3E format has not yet been tried on them: `kit/tests/3e/HARDWARE.md`.
- **Record as you go**, as the AI lab does: `docs/decisions.md` for what Michael decides, in his words; `docs/sources.md` for where each claim comes from and whether it was measured, read or remembered.
- **This repository is public, and a push to `main` changes the site.** Michael asked for both on 2026-11-29: decision 9. Ask before pushing. The address is the `CNAME` file; Michael added its DNS record on 2026-11-29.
- **The landing page is over the top on purpose and every claim on it is true.** The painting is grander than the cartridge; the words under it say what is built and what is not. Keep both halves of that when the page changes.

## Not checked

- Nobody has played Defence in Depth. It has been driven by scripts, and looked at as screenshots.
- No lab ROM has run on a real console, and this one has not run in Stella or Gopher2600. The picture was seen in one emulator, the atari-2600 checker's.
- The judgements of which other Security Toys fit a 2600 were made from their READMEs and specifications. None was played.
- The browser player runs the ROM: `kit/tools/check_page.py` powers it on in headless Chrome and finds the menu. Nobody has played a game through in it, or listened to it.
- The landing page was looked at as screenshots from headless Chrome, at 1440 and 390 pixels wide. Its moving parts were not watched moving, and it was not opened in Safari or Firefox.
