# Defence in Depth: design

**Status, 2026-11-29:** a design, not yet a specification. Nothing is built but a help page. The toy it comes from is fully specified in [`defence-in-depth/SPECIFICATION.md`](https://github.com/michael-borck/security-toys/blob/main/defence-in-depth/SPECIFICATION.md) in the security-toys repository; read that first. This page says how it becomes a 2600 game and what is still to decide.

## The one thing it teaches

**Risk never reaches zero. The defender's product is time.** Every layer of controls has holes. A breach happens when the holes line up. An attacker who gets through one hole must search sideways for the next, and that search is the delay that detection needs.

## The "wait, what?" moment

To be written by whoever builds it, from playing it. Two candidates from the toy:

> Plug every gap in one wall. The attacker probes it, again and again, and usually the alarm goes. One time in a few, a control fails under the probing and they are through. A wall with no holes was not a wall with no risk.

> Two boards with the same number of gaps open. On one the attacker is at the assets in half a second. On the other they are caught after three. The only difference is where the gaps are.

## The one big change: straight walls, not rings

The toy draws three rings round the assets. Here: **three walls across the screen, one above another**, each with gaps, and the assets at the bottom. The attacker starts at the top, comes through a gap, and travels sideways along the corridor to the next gap.

It is the swiss-cheese picture seen side on, and it keeps the lesson whole: gaps must not line up, and sideways travel is delay. Rings are hard to draw on a 2600. Straight walls are what it draws best.

One consequence to decide: a ring has no ends, so the toy's attacker can go either way round. A straight corridor has ends. Either the walls stop at the screen's edges, or the corridors wrap. Stopping is simpler to see and is suggested. It changes how far apart gaps can be, so the detection time below has to be tuned again in the model.

## The picture

The kit's own picture is one colour. This room should bring **a kernel of its own** (`kit/KIT.md`, "A kernel of your own") for the top 128 lines, and leave the kit's two lines of text under it.

- **The walls** in the playfield, 40 blocks across, each wall its own colour: the toy's teal for physical, blue for administrative, violet for technical. Colour can change on every line.
- **Gaps** two blocks wide: the toy's holes are 17 degrees of a ring, about a twentieth of the way round. 14 gaps in play: 5, 5 and 4.
- **A plugged gap** shown differently from wall and from gap: a dimmer colour, or a pattern.
- **The attacker**: a red sprite that moves smoothly, a dot a frame or so.
- **The assets** at the bottom: C, I and A, each with a bar that fills by what the placed controls cover.
- **The detection clock**: a bar that runs down only while the attacker is travelling sideways.
- **The cursor** for choosing a gap: the kit's cursor is the ball, and a kernel may use it.

What the kit's rules mean here: a kernel of its own cannot read cartridge RAM, so the walls live in zero page. Three walls of 40 blocks are 15 bytes. Forty blocks from the playfield registers need the registers written twice a line at exact times. B3/S23's 40 by 38 Life does exactly that: `../game-of-life/games/04-b3s23-hires/src/fastkernel.inc`, by the same author, with its timing table in that game's `SPEC.md`, section 6.

## The levels

The toy's three levels, each adding one decision.

| Level | Adds | On the 2600 |
|---|---|---|
| **1 Analyst** | Placing controls. All 16 are free | The stick moves along a wall and between walls. Fire puts a control in the gap under the cursor, or takes it out. The text line names the control. RESET launches the attack. Fits as it is |
| **2 Security Manager** | A budget: $400k against $990k of controls, and a button to seek funding | The same, with the control's cost on the text line and the money left always on show. Seeking funding is a choice on the knob line. Fits as it is |
| **3 CISO** | Six threats on a 3 by 3 risk matrix, which controls move; a quarter of 7 to 9 attempts; a board report with the costs | The matrix as a small grid with a letter for each threat. The quarter as it is. The report as four lines of text. Cut down, and built last |

Which control goes in a gap: the toy lets the player drag any control of the right layer into any gap. With a joystick, a way that works is to cycle through that layer's controls with up and down while the cursor is on a gap, and fire to place.

## Kept from the toy, exactly

**The controls**, 16, costing $990k in all. C, I, A are what each adds to the three bars, which are full at 9 points.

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

**The designed inequality:** 16 options, more than the 14 gaps, more than the 8 or so a budget of $400k buys.

**The attacker:** comes in at a random open gap in the first wall, because it cannot see the whole board, then takes the path through the other two walls with the least sideways travel. Twenty pairs of gaps at most: trivial to try them all.

**The detection clock:** only sideways travel counts. The toy draws a detection time at random each attack, 1.0 to 3.8 seconds of searching. Caught if the search takes longer; a breach if the attacker reaches the assets first.

**A sealed wall:** if a wall has no gap, the attacker probes plugged gaps one after another, the clock still running. After each probe there is a 9% chance that control fails and the gap opens. So a sealed board still loses about one time in five.

**Funding, level 2:** half the time refused; 42% a grant of $50k to $150k; 8% a windfall of $400k to $600k.

**Level 3:** the threats, what lowers each, the chances an attempt escalates (5%, 14%, 30% by likelihood) and the costs of a breach ($80k, $220k, $500k by impact) are in the toy's specification, sections 8.7 and 8.8.

## Changed or dropped

- Rings to straight walls, above.
- Emoji to names in text. 24 characters a line: `MFA  65K  C3 I1 A0` fits.
- Drag and drop to the stick and fire.
- The scrolling SOC feed to one line of it, or nothing.
- The six narrated Watch stories to one or two, or to an attract mode. Each is a page of text.
- The forensics timeline to two or three lines: where they came in, how long the search was, the verdict.

## Numbers to start from, all to be tuned in the model

The toy's units are pixels on its rings. Turned into blocks of a 40-block wall, as a first guess: the attacker crosses about 3 blocks a second, and the detection time allows 3 to 13 blocks of searching. With walls that stop at the edges, the furthest apart two gaps can be is 38 blocks, not half a ring. The toy's balance is "a well-spread board is contained about 85% of the time, a lined-up one never": the model should be tuned until that holds here.

## Still to decide

- Whether corridors wrap round or stop at the edges.
- How a plugged gap looks.
- How the player picks which control to place.
- How much of level 3's report fits, and what it leaves out.
- Whether there is a Watch mode at all.
- Sound: the kit has none. A game wants an alarm.
- Whether the dice are seeded, so that a class sees the same boards. The AI lab's rooms are seeded.
