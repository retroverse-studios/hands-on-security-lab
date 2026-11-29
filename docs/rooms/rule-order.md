# Rule Order: room specification

**Status, 2026-11-29:** built, and passes its test. The toy it comes from is specified in [`rule-order/SPEC.md`](https://github.com/michael-borck/security-toys/blob/main/rule-order/SPEC.md) of the security-toys repository. The model is `sims/ro_model.py`.

The room is 6507 code on the cartridge. The Python model is the answer key its test is marked against, and is not part of the room.

## The one thing it teaches

**A firewall's rules are a list, and the order is part of what they say.** The firewall reads from the top and stops at the first rule that matches. A rule's place decides what it does, and whether it does anything.

## The "wait, what?" moment

> Three of the six rules have a dash where their number should be. They are spelled right and name the right machines, and no traffic ever reaches them, because a leftover ACCEPT sits above them in third place. Nothing warned anybody.

Two more, from the same idea:

> Carry the general rule, ANY TO INSIDE, to the top. Four rules go dead at once, the manager's among them.

> Carry the leftover ACCEPT to the bottom. Five of five right. And the leftover rule now has the dash: the firewall does the right thing and the list still has a rule that does nothing.

From the model:

| Order | Right | Never reached |
|---|---|---|
| The start, the leftover ACCEPT third | 3 of 5 | 3 rules |
| The leftover ACCEPT last | 5 of 5 | 1, the leftover itself |
| ANY TO INSIDE first | 3 of 5 | 4 |
| The leftover ACCEPT first | 2 of 5 | 5 |

Of the 720 orders, 60 get all five right. No order at all reaches every rule.

## The screen

The kit's picture, all of it text: thirteen lines, six rows apart.

```
 >1 PC4 TO PC1    ACCEPT
  2 PC2 TO PC1    DROP
  3 ANYTHING      ACCEPT
  - PC3 TO PC1    REJECT
  - ANY TO INSIDE DROP
  - INSIDE TO ANY ACCEPT
TRAFFIC GETS    SHOULD
PC2>PC1 DROP    DROP  <
PC3>PC1 ACCEPT  REJECT X
PC4>PC1 ACCEPT  ACCEPT
PC2>DNS ACCEPT  DROP   X
PC1>PC4 ACCEPT  ACCEPT
RIGHT: 3 OF 5  UNUSED: 3
```

- **The rules**, top first. `>` is the marker, and `*` while its rule is being carried. A rule that some traffic reaches has its place as a number. A rule none reaches has a dash.
- **The traffic**: five kinds, what each gets from this order, and what it should get. `X` marks one that gets the wrong thing.
- **The packet**: a white dot at the left of the rules. It goes down the list a rule at a time and stays where it is stopped. `<` marks whose packet it is. Each kind of traffic has its turn.
- **The last line**: how many kinds are right, and how many rules are never reached.

## Controls

| Control | What it does |
|---|---|
| Up, down | Move the marker |
| Fire held, and up or down | Carry the marked rule up or down a place |
| RESET | The starting order |
| SELECT | Back to the menu |

## The rules

Kept from the toy exactly: its six rules, its five kinds of traffic and its starting order.

| Rule | Does | Matches |
|---|---|---|
| PC4 TO PC1 | ACCEPT | the manager's machine |
| PC2 TO PC1 | DROP | an untrusted machine |
| PC3 TO PC1 | REJECT | a staff machine, told it is blocked |
| ANY TO INSIDE | DROP | anything to the inside network |
| INSIDE TO ANY | ACCEPT | anything from it |
| ANYTHING | ACCEPT | everything. Left over from a Friday afternoon |

| Traffic | Should get |
|---|---|
| PC2 to PC1 | DROP |
| PC3 to PC1 | REJECT |
| PC4 to PC1 | ACCEPT |
| PC2 to DNS | DROP |
| PC1 to PC4 | ACCEPT |

PC1 and DNS are inside. PC2, PC3 and PC4 are outside.

"Never reached" means none of these five kinds of traffic reaches the rule. The room cannot say that no traffic at all could. The toy makes the same limit plain.

The packet takes 8 frames to pass a rule and stays 45 at the one that stops it. Moving a rule sends it back to the top.

## Build

| File | What |
|---|---|
| `src/rooms/ro.inc` | The room: slice 6, 1,065 bytes free. Its text is in its own slice |
| `src/rooms/ro_zp.inc` | Its variables: 53 of the 86 bytes |
| `sims/ro_model.py` | The answer key |
| `tools/make_ro.py` | Writes the rules, the traffic and their names into the ROM from the model |
| `tests/test_ro.py` | The test |

A line of text is built in the room's variables, then drawn a half at a time. Measured in the kit's 6507:

| Unit | Longest | Asks for |
|---|---|---|
| Building a line | 9.6 ticks | 14 |
| Drawing half a line | 25.6 ticks | 34 |
| The controls, with working out what every kind of traffic gets | 15.1 ticks | runs first, in a spell of 56 |

## What the test checks

`tests/test_ro.py` gives the model the same pushes as the cartridge. After every frame the order, the marker, what each kind of traffic gets, which rules were reached and the packet's place and clock must be the model's. When the drawing has caught up, every dot of the picture must be the model's thirteen lines, and the packet must be on the model's line.

It watches 600 frames of packets, carries the leftover rule to the bottom and to the top, walks the marker off both ends, presses RESET, and makes 400 random pushes.

## Not checked

- Nobody has played it. It has been driven by scripts and looked at as screenshots.
- Thirteen lines six rows apart is as tight as the kit's letters go. Whether it reads well on a television has not been seen.

## Choices made in building it, for Michael

- **Text, and one dot.** The plan said packets as dots and dead rules going dim. The kit's picture has one colour, so a dead rule has a dash for its number.
- **Fire held carries a rule.** The toy has two buttons a rule.
- **The lab's addresses are left out.** `10.1.2.5` does not fit 24 characters a line beside the rest. The machines keep the lab's names.
- **DROP and REJECT look the same but for the word.** The toy says what each feels like to the sender. Here there was no room.
- **No sound.**
