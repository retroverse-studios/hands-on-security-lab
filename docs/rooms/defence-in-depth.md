# Defence in Depth: room specification

**Status, 2026-11-29:** level 1 is built and passes its test. Levels 2 and 3 are designed and not built. The toy it comes from is specified in `/Volumes/Crucial X9/Projects/security/security-toys/defence-in-depth/SPECIFICATION.md`. The model is `sims/did_model.py`.

The game is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the game.

## The one thing it teaches

**Risk never reaches zero. The defender's product is time.** Every layer of controls has holes. A breach happens when the holes line up. An attacker who gets through one hole must search sideways for the next, and that search is the delay that detection needs.

## The "wait, what?" moment

> Press fire on a fresh board. The attacker drops straight through three walls in under a second. Now plug gaps until the ones left open are far apart, and launch again: the attacker runs along a corridor, the clock at the top burns down, and they are caught. You stopped nobody. You made them slow.

A second beat, for whoever plugs every gap in a wall:

> The attacker walks the wall, poking at each control. Nearly always the clock runs out first. Now and then a control fails, the gap is open, and they are through. A wall with no holes was not a wall with no risk.

As numbers, from the model, 400 attacks each:

| Board | Contained |
|---|---|
| A fresh board, nothing plugged | 1% |
| One gap left open in each wall, one under another | 0% |
| The same number open, as far apart as the walls allow | 100% |
| Eight controls, the six open gaps well apart: what a budget buys | 85% |
| The first wall sealed, a straight drop behind it | 88% |
| Every gap plugged | 99.9% of 2,000 |

The toy's balance is "a well-spread board is contained about 85% of the time, a lined-up one never", and these were tuned to it.

## The screen

The room draws the top 128 lines itself and leaves the kit its two lines of text.

- **The detection clock**, a bar at the top. It appears when an attack starts, as long as the searching the attacker is allowed: a clock on the bar is a clock of sideways travel. It burns down from both ends, green, then yellow, then red.
- **The attacker**, a red block, waiting in the sky.
- **Three walls**, one above another, teal, blue and violet as in the toy: physical, administrative, technical. Each is 32 blocks wide between two grey pillars and has gaps 2 blocks wide: 5, 5 and 4 of them.
- **A plugged gap** is striped: wall on every other line.
- **The cursor**, a white bar over the gap it is on, or over the attacker. It blinks, and is steady while a control is being chosen.
- **The vault** under the third wall, with a floor.
- **Three gauges**, amber, for C, I and A, each with its letter under it in grey and a mark where it is full. A gauge is full at 9 points. After a breach they flash red.
- **The status line**: what is under the cursor, or how the attack is going.
- **The line under it**: the score, `CAUGHT 03 BREACHED 02`.

Before the room starts, a help page. With the cursor on the attacker the status line reads `FIRE:ATTACK  DOWN:DEFEND`, and on an open gap `PHYSICAL GAP  FIRE: PLUG`: the first person to play it asked how to add a defence.

## Sound

Two channels, each a job of its own.

| Sound | When | What |
|---|---|---|
| A low ping, twice | The attack is launched | Channel 1 |
| Footsteps | The attacker is searching sideways. One every 16 frames in the sky, every 8 in the first corridor, every 4 in the second, and higher each time: it builds as the attacker nears the vault | Channel 0 |
| A falling note | It drops through a gap | Channel 0 |
| A knock | It pokes at a plug | Channel 0, noise |
| A crack | A probed control fails | Channel 1, noise |
| Three rising pings | Caught | Channel 1 |
| A low buzz, falling | A breach | Channel 1 |
| A click, high or low | A control placed, or taken out | Channel 1 |

An effect on channel 1 is a list of notes of 8 frames, each dying away. Channel 0 is worked out afresh every frame from where the attack stands, so it needs no memory. The pitches are in `sims/did_model.py`, and are the first thing to change if they sound wrong: nobody has heard them yet.

## Controls

| Control | What it does |
|---|---|
| Stick | Left and right along a wall's gaps, up and down between walls. Up from the first wall is the attacker |
| Fire on an open gap | Offers the first control of that layer that is not placed. Left and right go through the others, fire places it, up or down gives up |
| Fire on a plugged gap | Takes the control out |
| Fire on the attacker | Launches the attack. The room starts with the cursor here, so a first press shows a breach |
| Fire when it is over | Back to the same board |
| Reset | New walls. The score is kept |
| Select | Back to the menu |

A control fits only its own layer, and can be in one gap at a time. All 16 are free in level 1.

## The rules

All of it is in `sims/did_model.py`, and the cartridge matches it in every variable, every frame.

**The board.** A gap's place is its left block, 0 to 30. Walls 1 and 2 put a gap in each slot of 6 blocks, wall 3 in each slot of 8. The whole wall is pushed along by 0 to 2 blocks (0 to 3 for wall 3) and each gap by 0 to 3 more, by the dice. There is always at least one block of wall between two gaps.

**The controls** are the toy's 16, with its values for C, I and A. Names are cut to 15 characters. The line for one reads `BADGE ACCESS    C2 I1 A0`.

**The attack.** A step is every second frame, a thirtieth of a second.

1. The clock is set: 16 clocks of searching and a roll of 0 to 99 more. At 30 clocks a second that is 0.5 to 3.8 seconds. The toy's is 1.0 to 3.8.
2. In the sky the attacker picks any open gap of the first wall by the dice, because it cannot see the board, and runs to it. The clock is not running yet.
3. In the first corridor it takes the gap that leaves the least searching to the vault: the distance to a gap of wall 2 and on to wall 3's nearest. In the second corridor it takes the nearest. Of equals, the leftmost.
4. Every clock moved sideways is a tick of the detection clock. Dropping through a gap is free. If the clock runs out, the attacker is caught. If it reaches the vault first, that is a breach.
5. **A sealed wall.** If the wall below has no open gap, the attacker goes to the nearest plug and pokes at it: four steps in, four back, the clock running. Then a roll: 23 times in 256, which is 9%, the control fails and its gap is open until the attack is over. If not, the attacker goes to the plug on one side or the other, by the dice, and tries that.

**The verdict** is one of five lines:

| Line | When |
|---|---|
| `CAUGHT! DELAY WON TIME` | The clock ran out while the attacker was searching |
| `CAUGHT PROBING THE WALL` | It ran out while the attacker was at a sealed wall |
| `BREACH! A CONTROL FAILED` | A breach, and a probed control had failed |
| `BREACH! HOLES LINED UP` | A breach after less than 16 clocks of searching |
| `BREACH! TOO LITTLE DELAY` | Any other breach |

**The dice** are a 16-bit shift, 7 left, 9 right, 8 left, starting at $2600 each time the room is entered. So the first board is the same for everybody, and so is what happens on it for the same pushes.

## How it is built

Two rooms: the help page, which uses the kit's picture, and the game, which has a kernel of its own. Only the first is on the menu, and fire on it goes to the second.

| Slice | What |
|---|---|
| 3, `src/rooms/did.inc` | What the kit calls: each room's start and work, the text, the missiles, the sound, the kernel. 579 bytes free |
| 4, `src/rooms/did_rules.inc` | The rules: the board, the stick, the attack, the walls' bytes, the gauges' sums. 689 bytes free |
| 2, the data slice | Every line of text the room shows, 44 lines of 24 characters |
| The fixed slice | `DataStr`, which draws text kept in the data slice, and `DidFar`, which calls the rules. 358 bytes free |

The controls, their names, the text and the picture's tables are written into the ROM from the model by `tools/make_did.py`, so they are written down once.

**The kernel.** The playfield is mirrored about the middle, so PF0 is the two pillars and never changes in a line. A wall's line writes PF1 and PF2 for the left half, then again for the right. The right PF2 must land on cycle 48 exactly, the instant the left one ends, as in B3/S23's kernel. A wall's ten lines alternate between its gaps as they are and every gap open, which is what stripes a plug. Each wall is 4 bytes of zero page twice over: 24 bytes for the three.

The attacker is missile 0 and the cursor missile 1. The kernel counts lines in X, and each line works out whether a missile is on in the next. The kit's cursor, the ball, is not used. The kit's settings for the two players are put back before the text.

| Lines | What |
|---|---|
| 2 to 5 | The detection clock |
| 7 to 19 | The sky |
| 20 to 29, 42 to 51, 64 to 73 | The three walls |
| 30 to 41, 52 to 63 | The two corridors |
| 74 to 85 | The vault and its floor |
| 87 to 105 | The gauges, with the mark above them |
| 109 to 123 | The letters C, I and A |

**Memory.** 84 of the room's 86 bytes. Levels 2 and 3 will need some back: a gap's place and its control can share a byte, which frees 14.

## Measured

In the kit's 6507, the longest each unit took, in timer ticks of 64 cycles:

| Unit | Longest | Asked for |
|---|---|---|
| The room's start: the dice, a board | 29.6 | It runs alone |
| A step of the attack. The longest is choosing a gap in the first corridor | 28.6 | It runs first |
| A push of the stick. The longest is going through the controls with all placed | 14.5 | It runs first |
| The missiles to their places | 6.4 | It runs first |
| The frame's sound | 1.6 | It runs first |
| One wall's 8 bytes from its gaps | 17.2 | 21 |
| The gauges' sums, with all 14 gaps plugged | 11.2 | 14 |
| Half a line of text | 29.0 | 36 |
| The most work in one spell with the picture off | 49.3 | A spell has about 56 before the picture and 50 after |

The test, `tests/test_did.py`: about 10,900 frames, all 262 lines.

- The cartridge's gaps, controls, cursor, attacker, clock and dice against the model's, after every frame: a fresh board and an attack on it; choosing, placing and taking out controls; a board left well spread; 25 attacks on a sealed wall; every gap plugged; RESET; 3,600 frames of random pushes.
- All five verdicts turned up in the attacks.
- The walls' bytes, the gauges, both lines of text and the playfield against the model's, at 17 points. The 6507 model draws nothing, so the playfield is worked out from every write to the TIA and the cycle it lands on. In the walls' lines PF2 is written only at cycles 15, 25 and 48.
- The attacker's missile was put where the cartridge's variable said, at 105 places across the screen.
- The six sound registers against the model's, after every frame. SELECT in the middle of a footstep leaves the menu quiet.

Seen in a second emulator, the atari-2600 checker's, as screenshots: the walls, the gaps, the stripes, the cursor over its gap, the attacker in a corridor, the clock's bar, the gauges and the text. The attacker waits at clocks 78 to 81 and the cursor sat at 92 to 99 over a gap at block 19, as the model says.

## Not checked

- No ROM has run on a real console, in Stella or in Gopher2600. The mirrored playfield's write on cycle 48 was confirmed in Gopher2600 for B3/S23, not for this kernel.
- Michael has started to play it, in the browser. How the pace feels is not yet known.
- Nobody has heard the sound. The checks show what is sent to the sound chip and when, not whether it is pleasant.

## Decided in building, for Michael to say yes or no to

Each is recorded in `../decisions.md` as proposed.

- **The corridors stop at the pillars.** They do not wrap round.
- **A plugged gap is striped.**
- **Choosing a control:** fire, then left and right, then fire.
- **Fire on the attacker launches.** The design had RESET launch. RESET gives new walls instead, as the kit's rooms use it to start again.
- **The dice are seeded**, as the AI lab's are.
- **No Watch mode.** The first press of fire on a fresh board does its job: a breach in under a second.
- **The attacker probes the plug next door**, not any plug of the wall. The toy picks any. Next door keeps a probe to about a second, as the toy's are.
- **The pace:** 30 clocks a second, which is the toy's 150 pixels a second scaled to this screen.

One thing found on the way, which the toy has too: leaving one gap open in each wall, far apart, is contained every time, and sealing every gap is not quite. The far-apart board is the lesson working. But it means level 1, where controls are free, can be beaten for certain. Level 2's budget takes that away.

## Levels 2 and 3: the design, not built

| Level | Adds | On the 2600 |
|---|---|---|
| **1 Analyst** | Placing controls. All 16 are free | Built |
| **2 Security Manager** | A budget: $400k against $990k of controls, and a way to seek funding | The control's cost on its line, `MFA  65K  C3 I1 A0`, and the money left on the line under it. Seeking funding is a fourth place for the cursor. Half the time refused; 42% a grant of $50k to $150k; 8% a windfall of $400k to $600k |
| **3 CISO** | Six threats on a 3 by 3 risk matrix, which controls move; a quarter of 7 to 9 attempts; a board report with the costs | The matrix as a small grid with a letter for each threat. The report as lines of text. Cut down, and built last. The toy's specification, sections 8.7 and 8.8, has the numbers |

How a level is chosen is not decided. The kit's menu holds four rooms, so one line a level would leave one line for everything else.

The controls, kept from the toy exactly, costing $990k in all:

| Layer | Control | Cost $k | C | I | A |
|---|---|---|---|---|---|
| Physical | Perimeter fence | 70 | 1 | 0 | 2 |
| Physical | CCTV | 50 | 1 | 1 | 0 |
| Physical | Badge access | 60 | 2 | 1 | 0 |
| Physical | Security guards | 110 | 1 | 1 | 2 |
| Physical | Fire/UPS protection | 80 | 0 | 0 | 3 |
| Admin | Security training | 40 | 2 | 1 | 0 |
| Admin | Policies & procedures | 30 | 1 | 2 | 0 |
| Admin | Vendor vetting | 45 | 1 | 1 | 1 |
| Admin | Background checks | 35 | 2 | 1 | 0 |
| Admin | IR plan & drills | 55 | 0 | 1 | 2 |
| Technical | MFA | 65 | 3 | 1 | 0 |
| Technical | Patching | 55 | 1 | 2 | 1 |
| Technical | EDR | 90 | 1 | 2 | 0 |
| Technical | Backups | 60 | 0 | 1 | 3 |
| Technical | Encryption | 75 | 3 | 1 | 0 |
| Technical | Firewall | 70 | 1 | 1 | 1 |

## Changed from the toy

- Rings to straight walls: the swiss-cheese picture seen side on. Gaps must not line up, and sideways travel is delay, as before.
- 16 named controls with emoji to names in text.
- Drag and drop to the stick and fire.
- The scrolling feed of fizzled attacks, the six narrated stories and the forensics timeline are left out. The verdict line is what is left of the timeline.
