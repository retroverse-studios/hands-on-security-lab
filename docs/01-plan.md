# Hands-on Security Lab: the plan

**Status, 2026-11-29:** five rooms are built and pass their tests: Defence in Depth at its first level, Crack Time, Rule Order, Detection Dial and the Cipher Bureau. That is every toy Michael wants on the cartridge. Defence in Depth's levels 2 and 3 are designed and not built.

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
| **Crack Time** | "complexity is what matters" | The console is the attacker. It hashes every guess, A, B, ... AA, AB, ... and compares it with what the site kept. CAT falls in 8 seconds. Keep it hashed 32 times over and three letters go from 78 seconds to 33 minutes at worst. `rooms/crack-time.md` | **Built** |
| **The Cipher Bureau** | "a huge keyspace is security" | Exhibit 02 only. Every letter swapped for another, 403 septillion ways. Fire scrambles it again, the console counts the letters sent, and the bars never move. `rooms/cipher-bureau.md` | **Built** |
| **Rule Order** | "a ruleset is a set" | Six firewall rules as a list, five kinds of traffic. Hold fire and carry a rule up or down. A packet goes down the list and stops at the first rule that matches. A rule nothing reaches has a dash for its number. `rooms/rule-order.md` | **Built** |
| **Detection Dial** | base-rate neglect | The day's events as bars, three attacks as pins, and a threshold on the stick. The console divides out one real alert in so many, and the analysts needed. The toy's numbers exactly. `rooms/detection-dial.md` | **Built**. Hands-on AI Lab plans the same idea as Threshold dial |
| **Query Builder** | injection as magic | | Dropped, probably: Michael, 2026-11-29. 24 characters a line is narrow for SQL |
| **EXIF Drop** | "a photo is a picture" | | Dropped: Michael, 2026-11-29. It needs photographs |
| **Address spoofing** | | | Dropped: Michael, 2026-11-29 |

These judgements were made from each toy's README and specification, not from playing them, and none of the 2600 versions has been tried.

## What the kit does not give yet

Each of these limits this cartridge as it limits the AI lab. `kit/KIT.md` has the list. The ones that matter first here:

- **Colour.** The kit's picture is one colour. Defence in Depth has a kernel of its own for its walls, which the kit allows (`KIT.md`, "A kernel of your own"). It needed nothing changed in the kit.
- **Sound.** The kit makes none and leaves the registers to the room. Defence in Depth has its own.
- **Room for text.** Help pages have to be in the kit's one data slice. Moving Crack Time's text to its own slice made room for two more pages; 107 bytes are left, not enough for a third.

Changes to the kit are made in `../atari-lab-kit`, not in `kit/`: `KIT.md`, "Changing the kit".

## Order of work

1. **Defence in Depth, level 1.** Done: `rooms/defence-in-depth.md`. Michael has not yet played it.
2. Levels 2 and 3. Level 2 first: a budget, costs on the controls' lines, a way to seek funding.
3. A landing page and a place to play it. Done 2026-11-29 at Michael's word: https://hands-on-security.retroverse.studio/. It has no card on the studio's site yet.
4. **Crack Time and Rule Order.** Done 2026-11-29: `rooms/crack-time.md`, `rooms/rule-order.md`. Michael has not yet played them.
5. **Detection Dial and the Cipher Bureau.** Done 2026-11-29: `rooms/detection-dial.md`, `rooms/cipher-bureau.md`.
6. Defence in Depth's level 2, then level 3.
