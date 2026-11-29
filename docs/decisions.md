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

## Not yet decided

- The details of Defence in Depth: `rooms/defence-in-depth.md`, "Still to decide".
- Which rooms follow, and in what order. `01-plan.md` proposes Crack Time, the Cipher Bureau, Rule Order.
- When this repository goes public, and a landing page. It is on GitHub, private, since 2026-11-29; the lab kit is public. Hands-on AI Lab is at `retroverse-studios/hands-on-ai-lab` and hands-on-ai.retroverse.studio.
