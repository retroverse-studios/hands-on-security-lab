# Hands-on Security Lab: the plan

**Status, 2026-11-29:** Defence in Depth's level 1 is built and passes its test. Its levels 2 and 3 are next. No other room is started.

## What it is

A second lab cartridge for the Atari 2600, sibling to Hands-on AI Lab. Each room is one idea about security that you can play with, taken from Michael Borck's Security Toys (the [security-toys](https://github.com/michael-borck/security-toys) repository, securitytoys.borck.education): web pages that each break one misconception lecture slides fail to break.

No processor in the cartridge. The console's 6507 does every sum. It is built on the lab kit (`kit/`, from `../atari-lab-kit`), which Hands-on AI Lab shares.

## House rules

From Security Toys and AI Toys, and held by every room in both labs:

1. **One idea per room.** If it needs a tutorial, it is too big.
2. **Playable in 90 seconds** from cold, by someone who read no instructions.
3. **A named "wait, what?" moment**: the instant the misconception breaks, written in the room's spec. If the build does not produce it, the room is not finished.
4. **A spec per room** in `docs/rooms/`, enough to rebuild it, with the numbers it must reproduce.
5. **A Python model per room** in `sims/`, in whole numbers the 6507 can match, and a test that compares the cartridge with it exactly.

## The rooms

| Toy | What it breaks | On the 2600 | Fit |
|---|---|---|---|
| **Defence in Depth** | "we bought a firewall, we're fine" | A game in three levels. `rooms/defence-in-depth.md` | Very good. **First** |
| **Crack Time** | "complexity is what matters" | The console really does brute-force a hashed password while you watch. Four letters fall in seconds; each letter more multiplies the wait, and the count of guesses a second is on screen. Then change how the password was stored and the same search slows a thousandfold. The toy's lesson, felt as waiting | Very good |
| **The Cipher Bureau** | "hashing is encryption" | Encrypt a word with a key and turn it back. Hash it and there is no way back; change one letter and the whole fingerprint changes. A real published hash on a 6507 would be a good line for the box. Whether one runs in a second or a minute is not known: to be measured | Good |
| **Rule Order** | "a ruleset is a set" | Six firewall rules as a list. Reorder them with the stick; packets come down as dots and stop at the first rule that matches. Dead rules go dim | Good |
| **Detection Dial** | base-rate neglect | Two histograms and a threshold. Hands-on AI Lab plans the same room as Threshold dial; write it once, in whichever lab gets there first | Good |
| **Query Builder** | injection as magic | The query assembling as you pick input. It is all text, and 24 characters a line is narrow for SQL | Possible |
| **EXIF Drop** | "a photo is a picture" | | No. It needs photographs |
| **Address spoofing** | | | Not looked at |

These judgements were made from each toy's README and specification, not from playing them, and none of the 2600 versions has been tried.

## What the kit does not give yet

Each of these limits this cartridge as it limits the AI lab. `kit/KIT.md` has the list. The ones that matter first here:

- **Colour.** The kit's picture is one colour. Defence in Depth has a kernel of its own for its walls, which the kit allows (`KIT.md`, "A kernel of your own"). It needed nothing changed in the kit.
- **Sound.** The kit makes none and leaves the registers to the room. Defence in Depth has its own.
- **A menu with pages.** Four rooms at most.

Changes to the kit are made in `../atari-lab-kit`, not in `kit/`: `KIT.md`, "Changing the kit".

## Order of work

1. **Defence in Depth, level 1.** Done: `rooms/defence-in-depth.md`. Michael has not yet played it.
2. Levels 2 and 3. Level 2 first: a budget, costs on the controls' lines, a way to seek funding.
3. A landing page and a place to play it. Done 2026-11-29 at Michael's word: https://retroverse-studios.github.io/hands-on-security-lab/. It has no address under retroverse.studio yet, and no card on the studio's site.
4. Crack Time, then the Cipher Bureau, then Rule Order.
