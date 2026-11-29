; Detection Dial's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/dd_model.py keeps the same things under the names in brackets.
VST     ds 1                    ; 0 the help page, 1 the room
VHELP   ds 1                    ; help half lines drawn
VCLR    ds 1                    ; columns of the picture still to clear
VDET    ds 1                    ; [det] the detector: 0 basic, 1 good, 2 best
VT      ds 1                    ; [t] the threshold: the score from which an event is an alert, 5-100
VPRE    ds 1                    ; [pre] which threshold fire gives next: 0 catch everything, 1 a readable queue, 2 a quiet life
VHELD   ds 1                    ; [held] frames the stick has been held left or right
VSH     ds 1                    ; the threshold the shade under the bars shows. It walks to VT. 101: none drawn
VDX     ds 1                    ; the bar being drawn, 0-95. 96: all drawn
VDY     ds 1                    ; and the dots of it drawn
VPIN    ds 1                    ; dots of the three pins still to draw
VDL     ds 1                    ; lines of text waiting to be drawn, a bit each
VSTEP   ds 1                    ; drawing a line: 0 none, 1 its left half is next, 2 its right
VLINE   ds 1                    ; the line being drawn
VCAU    ds 1                    ; attacks caught at this threshold, 0-3
VAL     ds 2                    ; alerts at this threshold
VQ      ds 2                    ; a number being divided, and turned into digits
VD      ds 1                    ; what it is divided by
VDIG    ds 5                    ; its five digits
VP      ds 2                    ; this detector's tables: benign events at or over each score, low bytes
VPH     ds 2                    ; and where their high bytes fall
VPB     ds 2                    ; and the bars' heights
VBUF    ds 24                   ; a line of text, built here before it is drawn
VT0     ds 1                    ; scratch
