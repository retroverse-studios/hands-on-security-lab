# Crack Time: room specification

**Status, 2026-11-29:** built, and passes its test. The toy it comes from is specified in [`crack-time/SPEC.md`](https://github.com/michael-borck/security-toys/blob/main/crack-time/SPEC.md) of the security-toys repository. The model is `sims/ct_model.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**How long a password lasts is mostly not the user's decision.** The user chooses the word. The site chooses how it is kept. The attacker chooses the machine. The site's choice moves the answer further than the user's can.

In the toy the attacker's machine is a knob. Here it is the console in front of you. The Atari 2600 really does the search: it hashes every guess and compares it with what the site kept.

## The "wait, what?" moment

> Press fire. The console tries A, B, C and on through every word, and finds CAT in 8 seconds. Now change KEPT AS from HASH to SLOW and press fire again. Same word, same console. The count crawls, the speed has fallen from 230 a second to 9, and the line at the bottom says the worst case went from 78 seconds to 33 minutes. You changed nothing about the password.

A second beat, for whoever adds a letter:

> One more letter and 78 seconds becomes 46 minutes. One more and it is 28 hours. Length helps. But the site's one setting did as much as the letter did, and the user never sees that setting.

The worst case on the console, from the model, at speeds measured in the cartridge:

| Letters | Words to try | Hashed once | Hashed slowly |
|---|---|---|---|
| 1 | 26 | 1 second | 1 second |
| 2 | 702 | 2 seconds | 47 seconds |
| 3 | 18,278 | 78 seconds | 33 minutes |
| 4 | 475,254 | 46 minutes | 18 hours |
| 5 | 12,356,630 | 28 hours | 27 days |

Kept as plain text there is nothing to crack, and the room says so.

## The screen

The kit's picture, in one colour.

| Row | What |
|---|---|
| 0 | `THE SITE KEEPS: 494E7327`: the hash as eight hex digits, once the site has made it. Dots before. The word itself when it is kept as plain text |
| 8 | `FIRE STARTS AND STOPS` |
| 16 | `GUESS:  AUR`: the guess being hashed |
| 24 | `TRIED:  00001208`: guesses finished |
| 32 | `SPEED:  0232 A SECOND`: guesses finished in the last whole second |
| 40 | `TIME:   0004 SECONDS` of searching |
| 50 to 57 | A bar that grows to the right. Its whole width is the worst case for a word of this length, marked by a post at the far end |
| 64 | `AT WORST: 78 SECONDS` for this word's length and this way of keeping it. `YOUR WORD IS CRACKED` when it is. `NO CRACKING NEEDED` for plain text |
| 72 | `WORD: CAT-- KEPT AS HASH`: the knobs, with the cursor under the one chosen |

The guess and the count are redrawn in turn every 8 frames while it searches, so they jump rather than roll. Drawing them takes time from the search.

## Controls

| Control | What it does |
|---|---|
| Left, right | Choose a knob: one of the five letters, or how the word is kept |
| Up, down | Change it. A letter goes A to Z; after the first letter there is also `-`, for none. The word is the letters before the first `-`. KEPT AS goes TEXT, HASH, SLOW |
| Fire | Start. While it searches, pause. Paused, go on. After it is found, a fresh room |
| RESET | A fresh room. The word and the knobs are kept |
| SELECT | Back to the menu |

Turning a knob throws away any search. While it searches the stick does nothing.

## The rules

- **The hash is FNV-1a, 32 bits**, by Fowler, Noll and Vo: start from `$811C9DC5`, and for each letter exclusive-or it in and multiply by `$01000193`. It is a real published hash and the model checks it against published answers. It is not a hash for passwords, and nobody should keep one this way.
- **HASH** is the hash of the word. **SLOW** is the same hash run over the word 32 times in a row without starting again. It stands for what bcrypt and its kind do: make every guess cost more, for the attacker and the login page alike.
- **The search** is every word of one letter, then of two, and so on: A, B, ... Z, AA, AB, ... The attacker does not know the word's length. CAT is guess 2,074.
- **The multiply** is six shifted copies added, since the prime is 2^24 + 2^8 + 2^7 + 2^4 + 2 + 1. It takes 314 cycles a letter.
- **Work** is cut into passes: the hash once over one guess. A pass is started only if the timer has room for it, so the picture never rolls. Between passes the room draws its text and its bar.
- **The estimates on screen** are worked out in the model from speeds measured in the cartridge, and written into the ROM as text. The console does not divide.

## Build

| File | What |
|---|---|
| `src/rooms/ct.inc` | The room: slice 5, 563 bytes free |
| `src/rooms/ct_zp.inc` | Its variables: 74 of the 86 bytes |
| `sims/ct_model.py` | The answer key: FNV-1a, the order of guesses, the knobs, the text, the estimates |
| `tools/make_ct.py` | Writes the text and tables into the ROM from the model |
| `tests/test_ct.py` | The test |

Measured in the kit's 6507, the longest each unit took and what it asks the timer for:

| Unit | Longest | Asks for |
|---|---|---|
| A pass over 1 to 5 letters that ends a guess | 12.1 to 31.7 ticks | 15, 19, 24, 29, 34 |
| A pass that does not | 314 cycles a letter | 8, 13, 18, 23, 28 |
| A piece of text | 28.3 ticks | 34 |
| A column of the bar | 6.7 ticks | 8 |

The console's speed, which the test measures and compares with the model's:

| Guesses of | Hashed once | Hashed slowly |
|---|---|---|
| 3 letters | 231 a second | 9 a second |
| 4 letters | 171 | 7.25 |
| 5 letters | 119 | 5.25 |

Every word of up to two letters takes 2.1 seconds hashed once and 47.3 hashed slowly.

## What the test checks

`tests/test_ct.py` drives the room with the joystick and gives the model the same pushes. After every frame the word, the store, the knob and the state must be the model's. While it searches, the guess must be the model's guess of that number and what the site keeps must be the model's hash of the word. It must stop on the model's guess and no other. The speed and the seconds on screen must be what it did. When the drawing has caught up, the text and the bar must be the model's.

It runs CAT to the end, AB (past Z into AA), C hashed slowly, Z and ZZ both ways, HELLO as plain text, pausing and going on, RESET, and 160 random pushes. Then it measures the speeds.

## Not checked

- Nobody has played it. It has been driven by scripts and looked at as screenshots.
- No search of four or five letters has been run to the end. The model says no two words of up to three letters hash alike. For five letters it does not say: with 32 bits and 12 million words, another word with the same hash before yours is possible, at about 3 chances in a thousand. If that happens the room says it is cracked and shows the other word, which is what a real site would accept too.
- The speeds change when the room's code changes, because a pass either fits before the picture or does not. The test fails when they drift 10% from the model's, and the model's numbers are then measured again.

## Choices made in building it, for Michael

- **The console is the attacker.** The toy's three machines are gone. The numbers are small and real.
- **Five letters at most, capitals only.** The toy's presets and its dictionary beat are left out. They need lower case, digits and symbols.
- **SLOW is 32 times over.** Enough to turn seconds into minutes while you watch. The toy's cost slider is left out.
- **The quantum panel is left out.**
- **No sound.**
