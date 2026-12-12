# How AI was used to make Hands-on Security Lab

Some people in the Atari 2600 scene would rather not play or support cartridges made with AI. This page is here so they can decide with the facts in front of them.

## What generative AI models did

- Wrote the code: the 6507 assembly for the menu and the five rooms in [`src/`](src/), Defence in Depth's sound, and the generators in [`tools/`](tools/) that write each room's text and tables into the ROM.
- Wrote the tools that check it: a Python model of each room in [`sims/`](sims/) and the tests in [`tests/`](tests/).
- Wrote the documents: the README, the plan, room specifications, decisions and sources in [`docs/`](docs/).
- Made the landing page, including the painting at its top. The painting is a drawing made by a script, `tools/make_scene.py`. The screenshots under it are the cartridge's own.
- Turned five of my [Security Toys](https://securitytoys.borck.education/) into rooms, working from the toys' specifications.
- Looked at the screenshots. [`docs/sources.md`](docs/sources.md) records that the picture was looked at by a model, in one emulator.

The lab kit in [`kit/`](kit/) is a copy of [atari-lab-kit](https://github.com/retroverse-studios/atari-lab-kit), which I also made with generative AI models.

## What I did

I set the direction and decide what goes in. The idea is mine, and [`docs/00-original-concept.md`](docs/00-original-concept.md) has it in my words. One of my rules is that there is no extra processor in the cartridge.

This page makes no claim that I have read or reviewed the code. I am a long-time watcher of the 2600 scene, not a 2600 expert.

## What AI did not make

- The tools the cartridge is built and run with: the [dasm](https://dasm-assembler.github.io/) assembler, and the browser player, [Stellerator](https://github.com/6502ts/6502.ts) by Christian Speckner (`play/LICENSE-stellerator.md`).
- The FNV-1a hash that Crack Time runs, which is Fowler, Noll and Vo's.
- The security ideas themselves: defence in depth, password cracking, firewall rule order, alert thresholds and the substitution cipher are all older than this cartridge.

## How the work is checked

- `make test` runs each room's Python model, then runs the cartridge in the kit's cycle-exact model of the 6507 and compares the two: the room's variables after every frame, and its text and picture.
- The tests also check that the ROM is 131,072 bytes and that every frame is 262 TV lines.
- Defence in Depth's sound registers are compared with the model's after every frame. That checks what is sent to the sound chip. Nobody has listened to it.
- `kit/tools/check_page.py` checks in headless Chrome that the browser player runs the ROM.
- The rooms have been seen in emulators and not yet on a console. Stella has not been tried on this cartridge.
- The models that wrote the code also wrote these checks.
- [`docs/sources.md`](docs/sources.md) says where each claim came from, and which are guesses. Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/hands-on-security-lab/issues).

## The project history

All 10 commits so far carry a co-author line that names the model which helped. Treat the whole of Hands-on Security Lab as made with AI help.
