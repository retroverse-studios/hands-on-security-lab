# Hands-on Security Lab: the manual

Five ideas about keeping things safe from people who are trying to get at them, each one a room you can play with in a couple of minutes, on an Atari 2600. Every number on the screen is worked out by the console itself, while you watch.

## What security is

Safety is about accidents. Security is about opponents. A bridge has to stand up to wind, and the wind does not study the bridge and come back on Tuesday with a better idea. An attacker does. That one difference is why security is its own subject, and why so much of it is surprising.

Five ideas run through the rooms.

**There is no "secure", only "secure enough, for now".** Every defence has holes. The useful questions are how long it holds, what it costs, and whether anybody notices in time. Bruce Schneier's line for it is that security is a process, not a product.

**What is being protected comes in three kinds.** Keeping a secret secret is confidentiality. Keeping a record from being changed is integrity. Keeping a service running is availability. The three letters, C, I and A, are on the gauges in Defence in Depth, and an attack may hurt any of them.

**The attacker chooses where to push.** The defender has to cover everything; the attacker needs one way in. So you learn security by taking the attacker's chair: where is the gap, what was forgotten, which rule is never reached?

**Big numbers are not the same as safety.** A cipher with 403 septillion keys falls to somebody counting letters. A password that would take a century to guess falls in a minute if the site kept it carelessly. The strength of a thing is the cost of the cheapest attack on it, not the dearest.

**Most of it is trade-offs between people, not sums.** An alarm that goes off all day is an alarm nobody reads. A rule nobody understands is a rule nobody dares remove. Many of the famous failures were of this kind: the warning was there, in a queue too long to read.

None of these rooms teaches how to break into anything. They show why defences are shaped the way they are.

Hands-on means what it means in a museum: push the stick and see what happens.

There is no processor in the cartridge. The console's own 6507, running at 1.19 MHz with 128 bytes of memory of its own, does every sum: every password guess, every letter counted, every division. The cartridge is 128K, in the format called 3E, which homebrew programmers built from Tigervision's bank switching of 1982.

## Getting started

**What you need.** Any one of:

- An Atari 2600 or 7800 with a flash cartridge that runs the 3E format, such as an UnoCart, a PlusCart or a Harmony. Copy `hands-on-security-lab.bin` to it and choose it.
- Stella, the emulator, with the cartridge type set to 3E.
- A web browser: [hands-on-security.retroverse.studio](https://hands-on-security.retroverse.studio/).

A joystick in the left port is all it needs.

**The menu.** The cartridge opens on a list of its rooms.

| | On the menu | In a room |
|---|---|---|
| Joystick | Up, down: choose a room | The room's knobs |
| Fire | Go into the room | What the room's help page says |
| Select | | Back to the menu |
| Reset | | The room from the start |

**In every room.** A room opens on a help page saying what it is and how to drive it. Fire starts it. Select always comes back to the menu.

## The rooms

### 1. Defence in Depth

*You stopped nobody. You made them slow.*

Three walls stand between an attacker and a vault: physical, administrative and technical. Each wall has gaps. You have sixteen controls, guards and policies and firewalls among them, and each plugs one gap in its own kind of wall. Then the attacker comes, and a clock at the top starts: the time until somebody notices.

Move with the stick. Fire on an open gap offers a control; left and right go through the others, and fire places it. Fire on a plugged gap takes the control out. Fire on the attacker, above the first wall, launches the attack. Reset builds new walls.

**Try this.** Press fire on a fresh board. The attacker drops straight through three walls in under a second. Now plug gaps until the ones left open are far apart, one wall from the next, and launch again. The attacker has to run sideways to find each next gap, the clock burns down, and they are caught. Then plug every gap in one wall. Nearly always that holds; now and then a control fails and they are through anyway.

**What to take away.** The walls did not stop the attack. They made it take longer than detection takes. Gaps that line up are a door, however many walls there are.

*Its story.* The phrase is a soldier's: do not hold one line, give ground slowly through several. Engineers took it up for nuclear power stations, and security people after them. The picture of holes lining up is James Reason's, a psychologist who studied accidents. In 1990 he described a disaster as a failure of several layers of defence at once; later in the decade the layers were drawn as slices of Swiss cheese, each with holes, and the name stuck. This room is level 1 of three; in the others the controls will cost money.

### 2. Crack Time

*How long a password lasts is mostly not your decision.*

Choose a word of up to five letters, and how the site keeps it: as plain TEXT, as a HASH, or hashed SLOW. Press fire and the console becomes the attacker. It tries A, B, C and on through every word, hashing each guess and comparing it with what the site kept.

Left and right choose a letter or KEPT AS; up and down change it. Fire starts and pauses the search.

**Try this.** Search for CAT kept as HASH: found in 8 seconds. Change KEPT AS to SLOW and search again. Same word, same console, and the speed falls from 230 guesses a second to 9. The worst case for three letters goes from 78 seconds to 33 minutes. Then add a letter, and another: 46 minutes, then 28 hours.

**What to take away.** You choose the word. The site chooses how it is kept, and you never see that choice. It matters as much as a letter does. Kept as plain text, there is nothing to crack at all: whoever steals the list has every password.

*Its story.* A hash is a sum that is easy to do forwards and hard to undo, so a site can check your password without keeping it. Roger Needham, at Cambridge, is credited with using one for passwords in the 1960s. In 1979 Robert Morris and Ken Thompson, who looked after Unix at Bell Labs, wrote down what they had learned from attacking their own system: people choose bad passwords, so make each guess slow on purpose, and add a little random salt so that one guess cannot be tried against everybody at once. Sites that skipped the lesson are still found out. In 2009 a games company called RockYou lost 32 million passwords it had kept as plain text, and that list has been the attackers' first dictionary ever since. The hash in this room, FNV, is a quick one made for looking things up, chosen because a 6507 can do it. No real site should keep passwords with it.

### 3. Rule Order

*A rule's place decides what it does, and whether it does anything.*

A firewall stands between networks and decides which traffic passes. Its rules are a list. It reads from the top and stops at the first rule that fits. Here are six rules and five kinds of traffic, with what each gets and what it should get.

Up and down move the marker. Hold fire and push up or down to carry the marked rule a place.

**Try this.** Look at the start: three rules have a dash where their number should be. No traffic ever reaches them, because a leftover rule that accepts ANYTHING sits above them. Nothing warned anybody. Carry that rule to the bottom: five of five right. Then carry ANY TO INSIDE to the top and watch four rules go dead at once.

**What to take away.** Of the 720 orders these six rules can be in, 60 get all five right. And no order at all reaches every rule: a list can do the right thing and still hold a rule that does nothing.

*Its story.* The first firewalls were built at the end of the 1980s, when the internet stopped being a place where everybody knew everybody. Bill Cheswick and Steve Bellovin of Bell Labs wrote the book that taught a generation to build them, in 1994. The lists grew. In 2004 Avishai Wool looked closely at the rule lists of 37 real companies' firewalls and found mistakes in every one, and more mistakes the more complicated the list. Rules that can never be reached have a name, shadowed rules, and tools now hunt for them.

### 4. Detection Dial

*No threshold gives you both every attack and a queue somebody can read.*

Ten thousand events crossed the network today. Three were an attack. A detector has given every event a score, and you choose the score above which somebody is alerted. The bars show how many events had each score; three pins mark the attacks.

Left and right move the threshold. Up and down change the detector: BASIC, GOOD, BEST. Fire jumps between three thresholds worth seeing.

**Try this.** Press fire to catch all three attacks. The good detector raises 3,659 alerts to do it: one real one in every 1,220, and 30.5 analysts to read them. Press fire again for a queue one analyst can read. Two of the three attacks walk past. Now push up for the best detector. Catching all three still costs 733 alerts.

**What to take away.** When the thing you are looking for is rare, nearly every alarm is false, even from a very good detector. A better detector moves the number. It does not remove it. The threshold is a decision about how many people you can pay to read alerts.

*Its story.* The same sum was first done for radar in the Second World War: is that blip an aeroplane or a flock of birds, and what does each kind of mistake cost? Dorothy Denning described how a computer might watch for intruders in 1986. In 1999 Stefan Axelsson showed why it is so hard: the base rate. If one event in thousands is an attack, a detector that is right 99 times in 100 still buries the attack under false alarms. It has happened in public. When a large American shop lost forty million card numbers in 2013, its detectors had raised the alarm, and the alarm was one of too many.

### 5. The Cipher Bureau

*A huge number of keys does not make a cipher safe.*

A message, and under it a bar for each of its twelve commonest letters. Fire swaps every letter of the alphabet for another: the top line turns to nonsense, and the console counts the letters afresh. There are 403 septillion ways to do the swapping.

Fire scrambles again. Reset puts the message back.

**Try this.** Press fire, and again, and again. The letters under the bars change every time. The bars do not move. Under every scramble the tallest bar is still E and the next still T, whatever they have been dressed as.

**What to take away.** Nobody has to try the keys. The message keeps the habits of the language it was written in, and counting finds them. A cipher is as strong as the cleverest attack on it, not as the number on the tin.

*Its story.* Al-Kindi, a scholar in Baghdad in the ninth century, wrote down the method: count the letters in the secret message, count them in ordinary writing, and match the commonest to the commonest. It broke every cipher of this kind for a thousand years. It cost Mary, Queen of Scots, her head: in 1586 Thomas Phelippes read the letters in which she agreed to a plot against Elizabeth, and she was executed the next year. Edgar Allan Poe built a story on it, *The Gold-Bug*, in 1843, and Sherlock Holmes reads a cipher of dancing stick men the same way. This room is one exhibit of six in the toy it comes from; the other five are not built.

## The same ideas in other cartridges

| Here | Elsewhere | What links them |
|---|---|---|
| Detection Dial | Threshold dial, in [Hands-on AI Lab](https://hands-on-ai.retroverse.studio/) | The same trade-off, for a fault detector: the best headline figure ships most of the faults |
| Detection Dial | Biased coin, in Hands-on AI Lab | How evidence should change a belief, which is where the base rate comes from |
| Crack Time | Cloakroom, in [Hands-on Algorithms Lab](https://hands-on-algorithms.retroverse.studio/) | A hash again, used there to find a coat's peg at once |
| The Cipher Bureau | Squeeze the picture, in Hands-on Algorithms Lab | Both work because real messages are not random |
| The Cipher Bureau | Nearly English, in Hands-on AI Lab | Counting which letters English uses, there to write with instead of to read |

[Hands-on CA Lab](https://hands-on-ca.retroverse.studio/) is the fourth of the set: small rules that every cell follows at once.

## A walk through the history

| Year | What happened | Room |
|---|---|---|
| 9th century | Al-Kindi, in Baghdad, describes breaking a cipher by counting letters | The Cipher Bureau |
| 1586 | Mary, Queen of Scots, is undone by a broken cipher | The Cipher Bureau |
| 1843 | Edgar Allan Poe's *The Gold-Bug* | The Cipher Bureau |
| The 1940s | Radar operators and the sums of hits and false alarms | Detection Dial |
| The 1960s | Roger Needham, at Cambridge, is credited with keeping passwords as hashes | Crack Time |
| 1979 | Robert Morris and Ken Thompson write up Unix's passwords: slow hashing and salt | Crack Time |
| 1986 | Dorothy Denning describes a system for detecting intruders | Detection Dial |
| Late 1980s | The first firewalls | Rule Order |
| 1990 | James Reason's layers of defence, later drawn as Swiss cheese | Defence in Depth |
| 1994 | Bill Cheswick and Steve Bellovin's book on firewalls | Rule Order |
| 1999 | Stefan Axelsson on the base rate and intrusion detection | Detection Dial |
| 2004 | Avishai Wool counts the mistakes in real firewalls | Rule Order |
| 2009 | 32 million plain-text passwords are stolen from RockYou | Crack Time |

The dates and stories in this manual were checked on the web on 2026-12-14. If one is wrong, please say so. The numbers in each room's *Try this* are the cartridge's own. `docs/sources.md` says where both come from.

## Where to go next

- ***The Code Book***, by Simon Singh (1999), is the story of ciphers from Mary, Queen of Scots, to the internet, and needs no mathematics.
- ***Secrets and Lies***, by Bruce Schneier (2000), is where "a process, not a product" comes from.
- ***The Cuckoo's Egg***, by Clifford Stoll (1989), is a true story of noticing an intruder from a 75-cent error in the accounts.
- **The security toys** these rooms come from run in a browser and go further: [securitytoys.borck.education](https://securitytoys.borck.education/).

## For teachers

- **Two minutes a room** is the aim: the help page, one push, and the *Try this* above. Ask the class to guess first: how long for CAT, how many alerts to catch all three, how many of 720 orders work. The guesses are the lesson.
- **Take the attacker's chair, then the defender's.** Every room can be argued from both.
- **Good questions for after.** Crack Time: who should be blamed when a short password is cracked? Detection Dial: would you rather miss one attack or read 3,659 alerts? Rule Order: how would you find a rule that is never reached, in a list of a thousand?
- **Away from the screen.** The Cipher Bureau works with a page of any book and a tally. Rule Order works with six cards on a desk.
- **Every number is the console's.** Each room was checked against a Python model of the same idea, exactly, and the models are in the repository's `sims/` folder.

## About this cartridge

Hands-on Security Lab is a RetroVerse Studios project by Michael Borck, who has watched the Atari 2600 scene for a long time and makes things with AI. He is not one of its experts. The experts are the people who worked out how to program this console and who share what they know. The rooms are 2600 versions of security toys he made for his students.

The cartridge's code, the programs that check it, this manual and the web page were made with generative AI models, under his direction. He checks the work by playing it: in Stella, in the browser, and from a cartridge on a real console. He does not review the code line by line; automated checks do that job, comparing every room with the same idea written in Python. The full account is in the repository: [AI-USE.md](https://github.com/retroverse-studios/hands-on-security-lab/blob/main/AI-USE.md).

The ideas belong to the people named in this manual. The cartridge depends on the work of the homebrew scene: the 3E format, the assembler dasm, the emulator Stella. The browser player is Stellerator, from 6502.ts, by Christian Speckner.

Mistakes may remain. If you find one, please open an issue or send a pull request: [https://github.com/retroverse-studios/hands-on-security-lab/issues](https://github.com/retroverse-studios/hands-on-security-lab/issues).

More from RetroVerse Studios: [2600.retroverse.studio](https://2600.retroverse.studio/), [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).

Atari is a trademark of its owner, which has no connection with this project.
