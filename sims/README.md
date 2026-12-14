# sims/

The Python model of each room, in whole numbers the 6507 can match: the answer key its test compares the cartridge with. A model is not the game and is not on the cartridge. `docs/01-plan.md`, under House rules, says how they are used.

| File | Room |
|---|---|
| `did_model.py` | Defence in Depth, level 1. Run it for a board in text and the room's moment as numbers. `tools/make_did.py` writes the controls, the text and the picture's tables into the ROM from it |
| `ct_model.py` | Crack Time. FNV-1a, the order of the guesses, the knobs, and the worst case for each length of word at the console's measured speed. Run it for that table. `tools/make_ct.py` writes its text into the ROM |
| `ro_model.py` | Rule Order. The six rules, the five kinds of traffic and what each order gives them. Run it for the screen in text. `tools/make_ro.py` writes its tables into the ROM |
| `dd_model.py` | Detection Dial. The toy's own dice, run again, and the alerts, real ones and analysts at every threshold. Run it for the toy's numbers. `tools/make_dd.py` writes its tables into the ROM |
| `cb_model.py` | The Cipher Bureau. The message, the shuffle with the cartridge's dice, and the letter counts. Run it for two scrambles in text. `tools/make_cb.py` writes the message into the ROM |
