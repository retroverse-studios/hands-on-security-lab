# Decision log

The live record of what is settled and what is not. Add to it. Do not rewrite history in it.

"Accepted" means Michael chose it. "Proposed" means the docs assume it and he has not yet said yes. "Open" means nobody has chosen.

## 1. A second cartridge, Hands-on Security Lab, with Defence in Depth as its first room

**Status:** Accepted, 2026-11-29. Michael: "I meant Hands-on Security in Atari as its own cartridge and Defence in Depth as the first room."

A sibling of Hands-on AI Lab in its own folder, worked on in its own session.

## 2. Built on the lab kit, shared with Hands-on AI Lab

**Status:** Accepted, 2026-11-29. Michael: "can we lift the framework out, I start Defence in Depth in a different session, and we continue adding rooms here."

The framework is `../atari-lab-kit`. This cartridge keeps a copy in `kit/`. A change to the kit is made in the kit's repository, tested there, and copied in.

## 3. No processor in the cartridge

**Status:** Accepted for these cartridges, 2026-11-29, in Hands-on AI Lab's decision 8, and carried over: "so long as not using ARM, let's give this the best experience." Any bank switching and any amount of RAM. Paddles, SaveKey and AtariVox are allowed.

## 4. Defence in Depth in three levels, with straight walls in place of rings

**Status:** Proposed, 2026-11-29. Michael asked for "a defence-in-depth game (simplified if needed, there were three levels, basic, budget, budget_risk)". He was shown the straight-walls idea, the colour picture and the three levels and chose to go ahead with the cartridge. He has not been asked about the details in `rooms/defence-in-depth.md`.

## 5. The AI Toys house rules

**Status:** Proposed, 2026-11-29. Accepted for Hands-on AI Lab as its decision 17: one idea per room, playable in 90 seconds, a named "wait, what?" moment, a spec per room. Assumed here, since Security Toys has the same rules.

## 6. A 6502 game, simplified as needed, behind a menu, with Defence in Depth the showcase

**Status:** Accepted, 2026-11-29. Michael, on being told the next step was a Python model: "I thought this was being ported to run on the Atari 2600. So we simplify as needed, does that make sense. Not python, but 6502 game. Some menu systems to select the various Security related stuff and go. With the Defence in Depth being the showcase of the cartridge."

So: the game is 6507 code on the cartridge. Where the toy does not fit the console, it is cut down, not dropped. The cartridge is a menu of security rooms, and Defence in Depth is the one it is shown by.

The Python in `sims/` stays, as the answer key the cartridge's test is marked against. It is not the game and is not on the cartridge. Michael has not been asked about that in so many words: it is how this lab and the AI lab are made (`../CLAUDE.md`), and how every fault in level 1 was found.

## 7. Defence in Depth, level 1: what was chosen while building it

**Status:** Proposed, 2026-11-29. Built this way and working. Michael has not seen it. Each can be changed; `rooms/defence-in-depth.md` has the reasons.

- The corridors stop at two pillars. They do not wrap round.
- A plugged gap is striped: wall on every other line.
- A control is chosen with fire, then left and right, then fire.
- Fire on the attacker launches the attack, and the cursor starts there. RESET gives new walls. Michael's first question on playing it was "How do I add a defence": the text lines now say `DOWN:DEFEND` and `FIRE: PLUG`.
- The dice are seeded: the first board is the same for everybody.
- No Watch mode.
- At a sealed wall the attacker probes the plug next door, not any plug of the wall.
- The attacker moves 30 clocks a second, and the detection clock allows 0.5 to 3.8 seconds of searching.
- The controls' names are cut to 15 characters: `FIRE AND UPS`, `TRAINING`, `POLICIES`, `BACKGROUND CHKS`, `IR PLAN, DRILLS`.
- Defence in Depth is two rooms to the kit, the help page and the game, and two slices of ROM.

## 8. Sound

**Status:** Proposed, 2026-11-29. Michael asked: "Is it worth adding sound? a low ping simulating an attack, a high ping if successful, music building if attack underway and getting closer to goal or something?" It was built to that for him to hear: `rooms/defence-in-depth.md`, "Sound". He has not heard it.

"A high ping if successful" was read as the defender's success: three rising pings when the attacker is caught, and a low falling buzz for a breach. If he meant the attacker's success, the two swap.

The kit was changed for it, by the kit's own rules: it now sets both volumes to 0 when a room starts (kit f2d37a9, its `CHANGES.md`). Hands-on AI Lab gets that when it next copies the kit in, and has nothing to change.

## 9. Public, with a landing page that looks better than the game

**Status:** Accepted, 2026-11-29. Michael, his typing tidied: "Please make it public and add an over the top landing page, make it look better than it is, because it is on an Atari, and yet nothing is flash on an Atari."

Done the same day. The repository is public, and GitHub Pages serves `main` at https://hands-on-security.retroverse.studio/.

How the page was built, for him to say yes or no to:

- **The top is box art.** A fortress of three walls in the cartridge's colours, a vault, a beam, a sunset, all drawn in SVG by `tools/make_scene.py`. The attacker is a blazing cube. A line in the corner says "Artist's impression" and shows the attacker at its real size.
- **Everything under it is the cartridge.** A television showing six real screenshots, the numbers from the room's specification as bars, the player, the rooms.
- **Every claim is true, the loud ones too.** The page says level 1 of 3, one room of six, and that nobody has run it on a real console.
- **Its address is hands-on-security.retroverse.studio.** Michael added the DNS record the same day, and the `CNAME` file here names it.
- **No card on retroverse.studio yet.** That is the studio site's repository.

## 10. Two more rooms: Crack Time and Rule Order

**Status:** Accepted that there be more rooms, 2026-11-29. Michael: "Let add more rooms". Which two, and how each was cut down, are Proposed: he has not seen them.

Crack Time and Rule Order were built, the two the plan rated highest after Defence in Depth that need nothing new from the kit. The Cipher Bureau was left for later: it wants a published hash that is right for the job, and how long one takes on a 6507 has not been measured.

- **Crack Time: the console is the attacker.** The toy's three attacker machines became the one in front of you, at about 230 guesses a second. Words are one to five capital letters. The hash is FNV-1a, a real published one. Keeping a word slowly is that hash 32 times over. `rooms/crack-time.md` lists what was left out.
- **Rule Order: text and one dot.** The toy's six rules, five kinds of traffic and starting order, exactly. A rule nothing reaches has a dash for its number. Fire held carries a rule. `rooms/rule-order.md`.
- Neither has sound.

## 11. Drop EXIF Drop and Address Spoofing, and probably Query Builder

**Status:** Accepted, 2026-11-29. Michael: "Drop EXIF and Address Spoofing, probably drop query builder".

That left Detection Dial and the Cipher Bureau, and both were built the same day. With them the cartridge has every toy it is meant to have: five rooms.

- **Detection Dial: the toy's numbers, exactly.** The model runs the toy's own dice. The attacks have no names, and the verdict sentence is left out. `rooms/detection-dial.md`.
- **The Cipher Bureau: exhibit 02 of six.** The one the toy's own specification names as its moment. It breaks "a huge keyspace is security", not the toy's headline "hashing is encryption". `rooms/cipher-bureau.md`.
- Neither has sound.

## Not yet decided

- Decision 7's list, and decision 4's levels 2 and 3.
- How a level is chosen. The kit's menu holds four rooms.
- Whether Query Builder is dropped for good. Michael: "probably".
- A card for it on retroverse.studio. Decision 9.
