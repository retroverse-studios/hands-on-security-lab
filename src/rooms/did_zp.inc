; Defence in Depth's variables. A room has 86 bytes, from ROOMZP to $F3.
; The help page is a room of its own and uses only DDIRTY.
; sims/did_model.py keeps the same things under the names in brackets.
DST     ds 1                    ; [state] 1 placing controls, 2 choosing one, 3 the attack, 4 over
DDIRTY  ds 1                    ; work waiting: bits 0-3 the text's four half lines, 4 the walls, 5 the gauges
DRNG    ds 2                    ; [rng] the dice: low byte, high byte
DGAP    ds 14                   ; [gap] each gap's left block, 0-30: wall 1's five, wall 2's five, wall 3's four
DPLUG   ds 14                   ; [plug] 0 open, else the control's number + 1. Bit 7: it failed in this attack
DWT     ds 12                   ; the walls as playfield bytes, plugged gaps filled: 4 a wall
DWB     ds 12                   ; the same with every gap open. Drawn on alternate lines
DCW     ds 1                    ; [cw] the cursor: 0 on the attacker, 1-3 on a wall
DCG     ds 1                    ; [cg] and its gap, as a place in DGAP
DCS     ds 1                    ; [csel] the control being offered
DCYK    ds 1                    ; the cursor's last line, for the kernel. 0: hidden
DAX     ds 1                    ; [ax] the attacker's left edge, in colour clocks
DAY     ds 1                    ; [ay] and its top line
DAYK    ds 1                    ; its last line, for the kernel
DPH     ds 1                    ; [phase] 0 think, 1 move, 2 drop, 3 poke, 4 caught, 5 breach
DLV     ds 1                    ; [level] 0 the sky, 1 and 2 the corridors, 3 the vault
DTG     ds 1                    ; [tgt] the gap it is making for, as a place in DGAP
DTX     ds 1                    ; [tx] and where that is
DPK     ds 1                    ; [pk] steps into a poke, 0-8
DCLK    ds 1                    ; [clock] the detection clock: clocks of searching left
DD0     ds 1                    ; [d0] what it started at
DFL     ds 1                    ; bit 0 [poke], 1 [probing], 2 [failed], 3 [fast]
DTICK   ds 1                    ; frames since the launch: a step every second one
DCIA    ds 3                    ; [cia] the gauges, doubled: 0-18
DWON    ds 1                    ; [won] attacks contained, 0-99
DLOST   ds 1                    ; [lost] breaches
DNUM    ds 2                    ; two digits on their way to the screen
DSI     ds 1                    ; [sfx] the effect's note being played, a place in DidSfxF. 0: none
DSA     ds 1                    ; [sage] frames into that note, 0-7
DT0     ds 1                    ; scratch, with the kit's
DT1     ds 1
DT2     ds 1
