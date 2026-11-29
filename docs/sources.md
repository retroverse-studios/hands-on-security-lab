# Sources

Where each claim in this folder comes from, and how it was read.

## 1. Measured

| Claim | Where it comes from |
|---|---|
| The scaffold builds to 131,072 bytes and passes its test: the menu, the way into Defence in Depth, its help page, SELECT back, every frame 262 lines | `make test`, run 2026-11-29 |
| What the lab kit does and how fast | The kit's own tests and Hands-on AI Lab's, in those folders. `kit/KIT.md` and `../ai-on-the-2600/docs/sources.md` |

## 2. Read

| Claim | How it was read |
|---|---|
| Defence in Depth's rules: the three levels, the 16 controls with their costs and C, I, A values, 14 gaps, the attacker's path, the detection time of 1.0 to 3.8 seconds, the 9% chance a probed control fails, the funding odds, level 3's threats and costs | [`defence-in-depth/SPECIFICATION.md`](https://github.com/michael-borck/security-toys/blob/main/defence-in-depth/SPECIFICATION.md) in the security-toys repository, read 2026-11-29. The toy itself was not played |
| What the other Security Toys teach | That repository's `README.md`, and the first section of `crack-time/SPEC.md` and `rule-order/SPEC.md`, read the same day |

## 3. Guesses

- Every "fit" in `01-plan.md`. No 2600 version of any toy has been tried.
- That three coloured walls of 40 blocks with gaps, a moving sprite and two lines of text fit a kernel on this kit. The kit's kernel hook has only been tested with colour bars.
- The numbers in `rooms/defence-in-depth.md` under "Numbers to start from".
- That a real published hash can run on a 6507 in a time worth watching.
