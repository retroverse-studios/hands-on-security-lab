# The Cipher Bureau: room specification

**Status, 2026-11-29:** built, and passes its test. The toy it comes from is specified in [`cryptography/SPEC.md`](https://github.com/michael-borck/security-toys/blob/main/cryptography/SPEC.md) of the security-toys repository. The model is `sims/cb_model.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

The toy is six exhibits. This room is one of them, exhibit 02, which the toy's specification names as its moment. The other five are not built.

## The one thing it teaches

**A huge number of keys does not make a cipher safe.** Swap every letter of the alphabet for another and there are 26! ways to do it, about 403 septillion. Nobody has to try them. The message still has the habits of the language it was written in, and counting letters finds them.

## The "wait, what?" moment

> Press fire. The top line turns to nonsense and the letters under the bars all change. The bars do not move. Press it again, and again. Under every scramble, the tallest bar is still E and the next is still T. The console counted the letters afresh each time.

## The screen

The kit's picture, in one colour.

```
ZCCK JK KOC LUA TIWAFC J        what was sent: the start of the message
(twelve bars, tallest first)    how often each of the twelve commonest letters was sent
C K G L D J U Z W O I F         row 1: those letters, as sent
E T S O N A L M I H R G         row 2: what each stood for
ROW 1: WHAT WAS SENT
ROW 2: WHAT IT MEANT
KEYS: 403 SEPTILLION
FIRE SCRAMBLES IT:  001
```

Before the first scramble nothing is swapped: the top line is the message and both rows of letters are the same.

## Controls

| Control | What it does |
|---|---|
| Fire | Scramble the alphabet again. A press while the last scramble is still being counted does nothing |
| RESET | Nothing swapped, and the count back to 000 |
| SELECT | Back to the menu |

## The rules

- **The message** is 193 characters in the ROM. It starts `MEET AT THE OLD BRIDGE AT NINE TONIGHT AND COME ALONE.` and goes on to say what the room shows. Only letters are swapped. Spaces and full stops stay.
- **A scramble** shuffles the alphabet as it stands: for each place from the last to the second, the letter there changes places with one at or before it, chosen by the dice. The dice are Defence in Depth's, seeded, so the first scramble is the same for everybody.
- **The count** is real. After each scramble the console goes through the message, swaps each letter, and counts what it sent. Then it picks the twelve commonest, clears the picture and draws it again.
- **The message was chosen** so that its twelve commonest letters all have different counts: 27, 22, 13, 12, 11, 10, 9, 8, 7, 6, 5 and 4, with the thirteenth at 3. So the order of the bars is never in doubt, and row 2 never changes.
- **Row 2 is the answer**, read from the key. The room does not break the cipher. It shows that the bars already have.

## Build

| File | What |
|---|---|
| `src/rooms/cb.inc` | The room: slice 8, 980 bytes free. The message is in its own slice |
| `src/rooms/cb_zp.inc` | Its variables: 83 of the 86 bytes |
| `sims/cb_model.py` | The answer key |
| `tools/make_cb.py` | Writes the message and the text into the ROM from the model |
| `tests/test_cb.py` | The test |

Measured in the kit's 6507:

| Unit | Longest | Asks for |
|---|---|---|
| A throw of the dice for the shuffle | 1.6 ticks | 18, as all the work after a scramble does |
| Counting 16 characters | 14.6 ticks | 18 |
| Picking the commonest letter left | 8.2 ticks | 18 |
| Clearing a column | 14.4 ticks | 18 |
| Half a fixed line of text | 25.7 ticks | 34 |
| Two characters of a row that changes | 10.0 ticks | 16 |
| A row of six dots of a bar | 12.2 ticks | 16 |

A throw of the dice that lands beyond the place is thrown again in the next unit, so no unit is ever long.

## What the test checks

`tests/test_cb.py` scrambles the model whenever the cartridge is scrambled. Each time the cartridge has finished drawing, its alphabet, its count of every letter sent and its twelve commonest must be the model's, and every dot of its picture must be the model's. The bars must be the same 804 dots every time.

It covers the room before any scramble, 29 scrambles, a second press of fire before the first is finished, and RESET. The model's own checks run 200 scrambles and get 200 different alphabets.

## Not checked

- Nobody has played it. It has been driven by scripts and looked at as screenshots.

## Choices made in building it, for Michael

- **One exhibit of six.** Caesar, the two modern ciphers, hashing and the quiz are left out. So is the toy's dossier look. The misconception this room breaks is the toy's second one, "a huge keyspace means security", and not its first, "hashing is encryption". Crack Time hashes, and a room that sets a hash beside a cipher could follow.
- **The bars are in order of size**, tallest first, with the letters under them. The toy draws all 26 in alphabet order beside English's usual counts. 26 letters do not fit across this screen with their names.
- **The message is the room's own**, chosen for letter counts that do not tie.
- **No sound.**
