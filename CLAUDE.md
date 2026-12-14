# Hands-on Security Lab

An Atari 2600 cartridge of security ideas you can play with, built on the lab kit shared with Hands-on AI Lab. Michael Borck sets the direction and decides.

**Before changing anything, read** `README.md` for the layout, `docs/01-plan.md` for where things stand, and the spec in `docs/rooms/` of the room you are changing. A finished room to copy the pattern from: Crack Time for a room in the kit's picture, Defence in Depth for a room with a kernel of its own.

- `kit/` is a copy of `../atari-lab-kit`. Never edit it here. Change the kit in its own repository, test it there, and copy it in with `python3 ../atari-lab-kit/tools/vendor.py .`. Another session may be working on the kit at the same time: pull and look before changing it, one change at a time.
- `kit/KIT.md` is the manual for writing a room. Its last section lists mistakes already made once.
- Every room: a Python model in `sims/` first, then the 6507 code in measured units of work, then a test that compares the two exactly, then a spec in `docs/rooms/`.
- `make` builds, `make test` checks, `make run ARGS="..."` runs frame by frame with a profiler.
- Record decisions in `docs/decisions.md` in Michael's words, and where claims come from in `docs/sources.md`.
- This repository is public on GitHub (`retroverse-studios/hands-on-security-lab`), and `main` is the site: https://hands-on-security.retroverse.studio/ is `index.html`, served by GitHub Pages. Commit freely; ask before pushing, because a push publishes.
