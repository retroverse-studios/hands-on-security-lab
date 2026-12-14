# Hands-on Security Lab

Security ideas you can play with, on an Atari 2600. A sibling of [Hands-on AI Lab](https://hands-on-ai.retroverse.studio/), built on the same lab kit. No processor in the cartridge: the console's own 6507 does every sum.

**Play it in a browser: [hands-on-security.retroverse.studio](https://hands-on-security.retroverse.studio/)**

**The manual:** [`MANUAL.md`](MANUAL.md) says what security is, what each room shows and where its idea came from.

**Status, 2026-11-29: five rooms.** Each passes its test. The cartridge has been played in Stella, in the browser and on a real Atari 2600 from a Harmony cartridge.

- **Defence in Depth**: three walls with gaps, 16 controls to plug them with, an attacker, a detection clock, and sound. Level 1 of three.
- **Crack Time**: choose a word and how the site keeps it, and the console itself tries every word until it finds yours.
- **Rule Order**: six firewall rules in a list. Carry one up or down and see which traffic gets through, and which rules nothing reaches.
- **Detection Dial**: ten thousand events, three of them an attack. Choose the score that makes an alert, and see how many people it takes to read them.
- **The Cipher Bureau**: swap every letter for another, 403 septillion ways, and watch the letter counts give it away anyway.

## Read these

1. `docs/HANDOVER.md`: where things stand and where to start.
2. `docs/00-original-concept.md`: the idea, in Michael's words.
3. `docs/01-plan.md`: the plan. Which of Michael's [Security Toys](https://securitytoys.borck.education/) become rooms.
4. `docs/rooms/`: a specification for each room. `defence-in-depth.md` is a game in three levels, the first built. The other four are whole.
5. `kit/KIT.md`: the lab kit's manual. What a room is and how it is tested.
6. `docs/decisions.md`: what is settled and what is open.

## Build

Needs dasm and Python 3 with Pillow.

```
make            # build/hands-on-security-lab.bin, exactly 131,072 bytes, cartridge type 3E
make test       # the checks
make run ARGS="--frames 300 fire@60 fire@120"    # frame by frame, with a profiler
make release    # copy the ROM to downloads/ for the browser player
```

To play your own build in a browser: `make release`, then `python3 -m http.server` in this folder, and open `http://localhost:8000/`. `python3 kit/tools/check_page.py` checks in headless Chrome that the player runs the ROM, and it passes. Or open the ROM in Stella, and set the cartridge type to 3E if Stella does not find it by itself. The cartridge has been played in Stella.

## Layout

| Path | What |
|---|---|
| `kit/` | The lab kit: the frame, the picture, text, cursor, menu, a cycle-exact 6507, test tools. A copy of `../atari-lab-kit`. Not edited here |
| `src/main.asm` | The cartridge: its slices, its rooms and their variables |
| `src/rooms/` | One file per room |
| `sims/` | The rooms' Python models: the answer keys the tests mark the cartridge against. Not the game |
| `tools/` | `make_did.py`, `make_ct.py`, `make_ro.py`, `make_dd.py` and `make_cb.py` write each room's text and tables into the ROM from its model. `make_scene.py` draws the painting at the top of the landing page |
| `tests/` | The checks |
| `index.html`, `assets/` | The landing page and its pictures. The screenshots in `assets/` are the cartridge's own |
| `play/`, `downloads/` | The browser player, and the ROM it plays. `make release` copies a new build there |
| `docs/` | The plan, the rooms' designs, the decisions |

## How this is made

Michael Borck sets the direction and decides. The code, the tools that check it and the documents are written with generative AI, and are checked by the scripts kept beside them. [`AI-USE.md`](AI-USE.md) has the full account.

Source code and ROMs: MIT licence (`LICENSE`). Documents and the landing page: CC BY-NC-SA 4.0 (`LICENSE-DOCS`). The browser player is Stellerator by Christian Speckner (`play/LICENSE-stellerator.md`). Atari is a trademark of its owner, which has no connection with this project.
