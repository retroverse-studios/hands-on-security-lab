; The Cipher Bureau's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/cb_model.py keeps the same things under the names in brackets.
KST     ds 1                    ; 0 the help page, 1 the room
KHELP   ds 1                    ; help half lines drawn
KPH     ds 1                    ; the work after a scramble: 0 none, 1 shuffling, 2 counting, 3 picking the twelve, 4 clearing
KI      ds 1                    ; how far that work has got
KSTAT   ds 1                    ; halves of the fixed lines of text still to draw
KDL     ds 1                    ; rows waiting to be drawn: bit 0 what was sent, 1 its commonest letters, 2 what they meant, 3 the count
KCOL    ds 1                    ; the pair of characters of that row to draw next, 0-11
KBX     ds 1                    ; the bar being drawn, 0-11. 12: all drawn
KBY     ds 1                    ; and the rows of it drawn
KKEY    ds 26                   ; [key] the letter sent for each letter of the message, 0-25
KCNT    ds 26                   ; how often each letter was sent. Bit 7: it is one of the twelve
KTOP    ds 12                   ; the twelve commonest letters sent, commonest first
KRNG    ds 2                    ; [rng] the dice: low byte, high byte
KN      ds 4                    ; [n] scrambles, as three digits and a space
KCH     ds 2                    ; a pair of characters on its way to the screen
KT0     ds 1                    ; scratch
KT1     ds 1
