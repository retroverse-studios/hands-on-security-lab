# Detection Dial: room specification

**Status, 2026-11-29:** built, and passes its test. The toy it comes from is specified in [`detection-dial/SPEC.md`](https://github.com/michael-borck/security-toys/blob/main/detection-dial/SPEC.md) of the security-toys repository. The model is `sims/dd_model.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**No alert threshold gives you both every attack and a queue somebody can read.** Ten thousand events crossed the network today and three were an attack. When the thing you are looking for is that rare, choosing the threshold is a question of how many people you can pay to read alerts.

## The "wait, what?" moment

> Press fire. The threshold drops to 37, the score of the quietest attack, and all three are caught. The numbers under the picture read 3,659 alerts, one real one in every 1,220, and 30.5 analysts to read them. Press fire again for a queue one analyst can read. Two of the three attacks walk past.

And the answer everybody reaches for:

> Push up for the best detector and press fire. Catching all three still costs 733 alerts and 6.1 analysts. A better detector moves the number. It does not remove it.

The toy's numbers, which the model reproduces exactly by running the toy's own dice:

| Detector | To catch 1 | To catch 2 | To catch all 3 | One analyst's queue |
|---|---|---|---|---|
| Basic | 158 alerts | 1,572 | 6,062, and 50.5 analysts | At score 81, none of the 3 |
| Good | 7 | 292 | 3,659, and 30.5 analysts | At 71, 1 of 3 |
| Best | 1 | 3 | 733, and 6.1 analysts | At 57, 2 of 3 |

## The screen

The kit's picture, in one colour.

- **The bars**: how many of the day's events had each score, from 5 on the left to 100 on the right, a column a score. The scale is a square root, as the toy's is, so the thin right-hand tail where the attacks are can be seen. Scores under 5 are off the screen.
- **Three pins** over the bars, one at each attack's score.
- **The threshold**: the kit's white cursor under the bars, and a bar from there to the right edge under everything that is alerted on.
- **Four lines of numbers**:

```
ALERTS  3659  CAUGHT 3/3
REAL: 1 IN  1220 ALERTS
ANALYSTS TO READ:  30.5
SCORE  37 DETECTOR GOOD
```

When no attack is caught the second line reads `REAL: NONE OF THEM`.

## Controls

| Control | What it does |
|---|---|
| Left, right | The threshold, a score at a time. Held, it repeats: after 12 frames, a step every 2 |
| Up, down | The detector: BASIC, GOOD, BEST |
| Fire | The next of three thresholds worth seeing: catch everything, a queue one analyst can read, a quiet life (only the loudest attack) |
| RESET | The good detector at score 60, where the toy starts |
| SELECT | Back to the menu |

## The rules

- **The events** are the toy's: 9,997 benign scores from its seeded dice and its bell curve, and three attacks at fixed scores. `sims/dd_model.py` runs the same dice and gets the toy's published numbers.
- **In the ROM**, for each detector and each score from 5 to 100: how many benign events score that or more, and how tall that score's bar is. The console does not make the events. It looks them up.
- **The alerts** are that number and the attacks caught.
- **One real alert in so many** is the alerts over the attacks caught. **Analysts** is the alerts over 120, shown to a tenth: 4 minutes an alert and 480 minutes a shift, as the toy has it. The console does both divisions itself, a bit at a time, and rounds halves up.
- **The high bytes** of the counts are not stored. They only ever fall as the score rises, so the ROM keeps the 40 places where they fall, and the room counts how many lie beyond the threshold.

## Build

| File | What |
|---|---|
| `src/rooms/dd.inc` | The room: slice 7, 130 bytes free |
| `src/rooms/dd_zp.inc` | Its variables: 56 of the 86 bytes |
| `sims/dd_model.py` | The answer key, with the toy's dice |
| `tools/make_dd.py` | Writes the tables into the ROM from the model |
| `tests/test_dd.py` | The test |

Measured in the kit's 6507:

| Unit | Longest | Asks for |
|---|---|---|
| Building a line of numbers, with its division | 25.4 ticks | 40 |
| Drawing half a line | 25.6 ticks | 34 |
| Eight dots of a bar | 16.5 ticks | 19 |
| A column of the shade | 3.6 ticks | 6 |
| A dot of a pin | 2.4 ticks | 5 |
| The controls, with the alerts looked up | 17.2 ticks | runs first, in a spell of 56 |

A detector's picture is about 2,000 dots and takes a little over half a second to draw. The numbers are drawn first.

## What the test checks

`tests/test_dd.py` gives the model the same pushes as the cartridge. After every frame the detector, the threshold, the attacks caught and the alerts must be the model's. When the drawing has caught up, every dot of the picture must be the model's: the bars, the pins, the shade and the four lines of numbers.

It goes through fire's three thresholds on all three detectors, holds the stick to both ends, presses RESET, and makes 240 random pushes.

## Not checked

- Nobody has played it. It has been driven by scripts and looked at as screenshots.
- The toy says "about 31 analysts" where this room says 30.5, and its specification says 6 for the best detector where its page says 7. The toy's page rounds up to whole analysts; this room shows the tenth, which is the toy's own "analyst shifts" figure.

## Choices made in building it, for Michael

- **The three attacks have no names.** The toy names them: a port scan, credential stuffing, exfiltration over DNS. Here they are three pins.
- **Scores under 5 are off the screen**, to fit 96 columns. A tenth of the day's events pile up at 0 in the toy, because it clamps there.
- **The verdict line is left out.** The toy has a sentence that never congratulates. Here the numbers stand without it.
- **No sound.**
