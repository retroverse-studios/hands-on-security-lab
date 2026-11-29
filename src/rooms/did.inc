; Defence in Depth, level 1. Three walls with gaps, an attacker who comes
; down through them, and a detection clock that runs while the attacker
; searches sideways for the next gap. docs/rooms/defence-in-depth.md is the
; spec, and sims/did_model.py the answer key the test compares this with.
;
; Two rooms share this slice: the help page, which uses the kit's picture,
; and the game, which draws its own top 128 lines (DidKernel). This slice
; has what the kit calls: each room's start and work, the text, the
; missiles and the kernel. The rules are in a slice of their own,
; did_rules.inc, and are called through DidFar in the fixed slice.
;
; Every global label starts with Did: all rooms share one set of names.

DS_EDIT   = 1                   ; DST
DS_CHOOSE = 2
DS_ATTACK = 3
DS_OVER   = 4
PH_THINK  = 0                   ; DPH
PH_MOVE   = 1
PH_DROP   = 2
PH_POKE   = 3
PH_CAUGHT = 4
PH_BREACH = 5
F_POKE    = 1                   ; DFL
F_PROBING = 2
F_FAILED  = 4
F_FAST    = 8
M_TEXT    = $0F                 ; DDIRTY
M_STATUS  = $03
M_WALLS   = $D0                 ; a bit for each wall: $10, $40, $80
M_SUMS    = $20

D_AH      = DM_AH               ; the attacker's height in lines: 6
D_CH      = DM_CH               ; the cursor's: 2
D_MOFF    = 1                   ; a missile lands this far left of what DidPos is asked for
PHYS_COL  = $B6                 ; the walls: teal, blue, violet, as the toy's
ADMIN_COL = $86
TECH_COL  = $66
FRAME_COL = $04                 ; the pillars and the floor
ATT_COL   = $46                 ; the attacker: red
GAUGE_COL = $2A                 ; the gauges for C, I and A: amber
LETTER_COL = $08                ; and their letters

; scratch: the kit's, free when nothing is multiplying, and three of the room's
T_BLK   = t0
T_BD    = mb
T_BEST  = pSL
T_WANT  = pSH
T_AB    = pDL
T_X     = pDH
O_BD    = DT0
O_BEST  = DT1
O_Y     = DT2

; ================================================================ the help page
        SUBROUTINE
DidHelpInit
        lda #0
        sta DDIRTY
        rts

        SUBROUTINE
DidHelpWork
        cmp #0
        bne .help
        lda btnNew
        bpl .help
        lda #ROOM_DIDGAME       ; fire: into the game
        sta nextroom
        rts
.help   lda DDIRTY              ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda DDIRTY
        ldx #HELP_DID
        jsr HelpStep
        inc DDIRTY
        jmp .help
.out    rts

; ================================================================ the game
DF_START  = 0                   ; the rules' routines, for DidFar
DF_INPUT  = 1
DF_STEP   = 2
DF_WALLS  = 3
DF_SUMS   = 4

DidInit ldx #DF_START
        jmp DidFar

; ---------------------------------------------------------------- a frame's work
; Called twice a frame. A = 0 the first time, with the controls fresh: one
; push of the stick or one step of the attack, then the missiles are put
; in place for this frame's picture, and this frame's sound is set. Both times, whatever is waiting and fits: a wall at a time, the
; gauges, half a line of text.
        SUBROUTINE
DidWork cmp #0
        bne .units
        ldx DST
        cpx #DS_ATTACK
        bne .inp
        inc DTICK               ; the attack steps every second frame
        lda DTICK
        lsr
        bcs .place
        ldx #DF_STEP
        jsr DidFar
        jmp .place
.inp    ldx #DF_INPUT
        jsr DidFar
.place  jsr DidPlace
        jsr DidSound
.units  lda DDIRTY
        and #M_WALLS
        beq .nw
        TIME_LEFT 21
        bcc .out
        ldx #DF_WALLS           ; one wall, and round again for the next
        jsr DidFar
        jmp .units
.nw     lda DDIRTY
        and #M_SUMS
        beq .ns
        TIME_LEFT 14
        bcc .out
        ldx #DF_SUMS
        jsr DidFar
        lda DDIRTY
        and #$FF-M_SUMS
        sta DDIRTY
.ns     lda DDIRTY
        and #M_TEXT
        beq .out
        TIME_LEFT TEXT_TICKS+4
        bcs DidText
.out    rts

; Half a line of text: the lowest of the four that are waiting. The status
; line says what is under the cursor or how the attack is going; the line
; under it is the score. Every line is a record of 24 characters in the
; data slice (build/gen/did_text.inc), found from the room's state.
DidText ldx #0
        lda DDIRTY
.find   lsr
        bcs .got
        inx
        bne .find
.got    lda DDIRTY
        and DidNotBit,x
        sta DDIRTY
        stx T_BLK               ; the half: 0 and 1 the status line, 2 and 3 the score
        lda #ST_ROW
        cpx #2
        bcc .row
        lda #KN_ROW
.row    sta trow
        txa
        and #1
        beq .col
        lda #12
.col    sta tcol
        cpx #2
        bcs .knob
        ldy DST
        cpy #DS_CHOOSE
        bne .s1
        lda DCS                 ; choosing: the control on offer
        bpl .rec
.s1     cpy #DS_ATTACK
        bne .s2
        lda DFL
        lsr
        lda #R_ATTACK
        bcc .rec
        ldy DTG                 ; probing: the control being probed
        lda DPLUG,y
        and #$7F
        clc
        adc #R_PROBE-1
        bpl .rec
.s2     cpy #DS_OVER
        bne .s3
        lda DPH                 ; over: one of five verdicts
        cmp #PH_CAUGHT
        bne .br
        lda DFL
        and #F_POKE             ; 0 caught searching, 1 caught probing
        bpl .v
.br     lda DFL
        and #F_FAILED
        beq .b2
        lda #2                  ; a control failed
        bne .v
.b2     lda DD0
        sec
        sbc DCLK
        cmp #DM_LINED_UP
        lda #3                  ; hardly any searching: the holes lined up
        bcc .v
        lda #4                  ; or not enough
.v      clc
        adc #R_VERDICT
        bpl .rec
.s3     lda DCW                 ; placing: what is under the cursor
        bne .s4
        lda #R_LAUNCH
        bpl .rec
.s4     ldy DCG
        lda DPLUG,y
        bne .s5
        lda DCW
        clc
        adc #R_OPEN-1
        bpl .rec
.s5     sec
        sbc #1
        bpl .rec
.knob   lda #R_SCORE
        ldy DST
        cpy #DS_CHOOSE
        bne .rec
        lda #R_CHOOSE
.rec    sta T_BD                ; the record: 24 times its number, and 12 for a right half
        asl
        adc T_BD
        ldy #0
        sty tptr+1
        asl
        rol tptr+1
        asl
        rol tptr+1
        asl
        rol tptr+1
        adc tcol
        bcc .n1
        inc tptr+1
        clc
.n1     adc #<DidTRec
        sta tptr
        lda tptr+1
        adc #>DidTRec
        sta tptr+1
        lda #12
        ldy T_BD
        cpy #R_SCORE
        bne .len
        lda #10                 ; the score's last two characters are its digits
.len    sta tlen
        jsr DataStr
        lda T_BD
        cmp #R_SCORE
        bne .done
        ldx T_BLK
        lda DWON-2,x            ; half 2 the contained, half 3 the breaches
        ldx #"0"-1
        sec
.ten    inx
        sbc #10
        bcs .ten
        adc #10+"0"
        stx DNUM
        sta DNUM+1
        lda #<DNUM
        sta tptr
        lda #0
        sta tptr+1
        lda #2
        sta tlen
        jsr DrawStr
.done   rts

DidNotBit .byte $FE, $FD, $FB, $F7

; ---------------------------------------------------------------- the sound
; DidSound: this frame's sound, from where things stand. Channel 1 plays
; an effect that the rules started: notes of 8 frames from DidSfxF, each
; dying away. Channel 0 is the attack: footsteps while it searches, faster
; and higher with every wall it is through; a falling note as it drops
; through a gap; a knock when it pokes at a plug. sims/did_model.py,
; sound(), is the same.
        SUBROUTINE
DidSound
        ldx DSI
        beq .q1
        lda DidSfxC,x
        sta AUDC1
        lda DidSfxF,x
        sta AUDF1
        lda DSA                 ; 14, 12, ... 0
        asl
        eor #$FF
        sec
        adc #14
        sta AUDV1
        inc DSA
        lda DSA
        cmp #DM_NOTE
        bne .ch0
        lda #0                  ; the next note, or the end
        sta DSA
        inx
        lda DidSfxF,x
        bpl .keep
        ldx #0
.keep   stx DSI
        jmp .ch0
.q1     stx AUDV1
.ch0    ldy #0                  ; the volume, unless something below sounds
        lda DST
        cmp #DS_ATTACK
        bne .v
        ldx DPH
        dex
        beq .move
        dex
        beq .drop
        dex
        bne .v
        lda DPK                 ; a poke: the knock is its three middle steps
        cmp #3
        bcc .v
        cmp #6
        bcs .v
        lda #DM_KNOCK_C
        sta AUDC0
        lda #DM_KNOCK_F
        sta AUDF0
        ldy #DM_KNOCK_V
        bne .v
.drop   ldx DLV                 ; a drop: lower the further it has fallen
        lda DAY
        sec
        sbc DidLevelY,x
        clc
        adc #DM_DROP_F0
        sta AUDF0
        lda #DM_DROP_C
        sta AUDC0
        ldy #DM_DROP_V
        bne .v
.move   lda DFL                 ; searching: a footstep every 16, 8 or 4 frames
        and #F_FAST
        bne .v
        ldx DLV
        lda DTICK
        and DidStepMask,x
        cmp #DM_STEP_ON
        bcs .v
        lda #DM_STEP_C
        sta AUDC0
        lda DidStepF,x
        sta AUDF0
        ldy #DM_STEP_V
.v      sty AUDV0
        rts

; ---------------------------------------------------------------- the missiles
; DidPlace: the attacker (missile 0) and the cursor (missile 1) to their
; places for this frame. Five scanlines, with the picture off.
        SUBROUTINE
DidPlace
        lda DAY
        clc
        adc #D_AH-1
        sta DAYK
        ldx DST
        cpx #DS_CHOOSE          ; the cursor is steady while choosing,
        beq .show
        lda #0
        cpx #DS_EDIT            ; blinks while placing, and is gone in an attack
        bne .cy
        lda frame
        and #$10
        beq .show
        lda #0
        beq .cy
.show   ldx DCW
        lda DidCurY,x
.cy     sta DCYK
        lda #DM_X_HOME-2        ; over the attacker, or over a gap
        ldx DCW
        beq .cx
        ldy DCG
        lda DGAP,y
        asl
        asl
        adc #16
.cx     clc
        adc #D_MOFF
        ldx #3
        jsr DidPos
        lda DAX
        clc
        adc #D_MOFF
        ldx #2
        jsr DidPos
        sta WSYNC
        sta HMOVE
        jsr DidRts              ; the motion registers are left alone for 24 cycles
        jsr DidRts
        sta HMCLR
DidRts  rts

; DidPos: A = x, 0 to 159. X = 2 missile 0, 3 missile 1. One scanline; the
; caller strobes HMOVE after the next WSYNC. B3/S23's shared/pos.inc, as
; the kit's PosObject is. The loop takes 5 cycles a turn, the time the beam
; takes over 15 clocks, so it must not cross a page.
        SUBROUTINE
DidPos  sec
        sta WSYNC
.div    sbc #15
        bcs .div
        IF ((.div) / 256) != ((.div+4) / 256)
            ECHO "DidPos's loop crosses a page"
            ERR
        ENDIF
        eor #7
        asl
        asl
        asl
        asl
        sta.wx HMP0,x
        sta RESP0,x
        rts

; ================================================================ the kernel
; The top 128 lines of the picture, in place of the kit's (kit/KIT.md, "A
; kernel of your own"). From the top:
;
;     0 -   1  nothing
;     2 -   5  the detection clock: a bar that shrinks from both ends
;     6        nothing
;     7 -  19  the sky, where the attacker waits
;    20 -  29  wall 1, physical
;    30 -  41  corridor 1
;    42 -  51  wall 2, administrative
;    52 -  63  corridor 2
;    64 -  73  wall 3, technical
;    74 -  83  the vault
;    84 -  85  its floor
;    86        nothing
;    87        a mark where each gauge is full
;    88 - 105  the gauges for C, I and A: 9 steps of 2 lines
;   106 - 108  nothing
;   109 - 123  the letters C, I and A: 5 rows of 3 lines
;   124 - 127  nothing
;
; The playfield is mirrored, so PF0 is the two pillars and never changes
; in a line. A wall's line writes PF1 and PF2 for the left half, then
; again for the right: the right PF2 must land on cycle 48 exactly, the
; instant the left one ends, as in B3/S23's kernel. A wall's ten lines
; alternate between its gaps as they are and every gap open, so a plugged
; gap is striped.
;
; The attacker is missile 0 and the cursor missile 1. X counts the lines.
; Each line works out whether a missile is on in the next: it is, for the
; D_AH lines that end at DAYK, or the D_CH that end at DCYK. Y carries
; missile 0's answer to the next line and A missile 1's.

; DIDOPEN last+1: lines with no wall in them, up to but not line {1}.
        MAC DIDOPEN
        SUBROUTINE
.l      sta WSYNC
        sty ENAM0               ; 3
        sta ENAM1               ; 6
        lda #FRAME_COL          ; 8
        sta COLUPF              ; 11
        lda #0                  ; 13
        sta PF1                 ; 16
        sta PF2                 ; 19
        txa                     ; 21
        sec                     ; 23
        sbc DAYK                ; 26
        cmp #256-D_AH           ; 28
        lda #0                  ; 30
        rol                     ; 32
        asl                     ; 34
        tay                     ; 36
        txa                     ; 38
        sec                     ; 40
        sbc DCYK                ; 43
        cmp #256-D_CH           ; 45
        lda #0                  ; 47
        rol                     ; 49
        asl                     ; 51
        inx                     ; 53
        cpx #{1}                ; 55
        bne .l                  ; 58
        ENDM

; DIDWALL gaps as they are, every gap open, colour, last+1: a wall's lines.
        MAC DIDWALL
        SUBROUTINE
.l      sta WSYNC
        sty ENAM0               ; 3
        lda #{3}                ; 5
        sta COLUPF              ; 8
        lda #$F0                ; 10
        sta PF0                 ; 13  the pillars, from the first wall down
        lda {1}+0               ; 16
        sta PF1                 ; 19  left, blocks 4 to 11
        lda {1}+1               ; 22
        sta PF2                 ; 25  left, 12 to 19
        txa                     ; 27
        sec                     ; 29
        sbc DAYK                ; 32
        cmp #256-D_AH           ; 34
        lda #0                  ; 36
        rol                     ; 38
        asl                     ; 40
        tay                     ; 42
        lda {1}+2               ; 45
        sta PF2                 ; 48  right, 20 to 27: exactly here
        lda {1}+3               ; 51
        sta PF1                 ; 54  right, 28 to 35
        inx                     ; 56
        sta WSYNC
        sty ENAM0               ; 3
        lda {2}+0               ; 6
        sta PF1                 ; 9
        lda {2}+1               ; 12
        sta PF2                 ; 15
        txa                     ; 17
        sec                     ; 19
        sbc DAYK                ; 22
        cmp #256-D_AH           ; 24
        lda #0                  ; 26
        rol                     ; 28
        asl                     ; 30
        tay                     ; 32
        inx                     ; 34
        nop                     ; 36
        nop                     ; 38
        nop                     ; 40
        nop                     ; 42
        lda {2}+2               ; 45
        sta PF2                 ; 48
        lda {2}+3               ; 51
        sta PF1                 ; 54
        cpx #{4}                ; 56
        bne .l                  ; 59
        lda #0                  ; missile 1 is off in the line after a wall
        ENDM

DidKernel                       ; in the blank line before the picture, at about cycle 46
        lda #$11
        sta CTRLPF              ; the playfield mirrored about the middle
        lda #$20
        sta NUSIZ0              ; missile 0: one, 4 clocks wide
        lda #$30
        sta NUSIZ1              ; missile 1: one, 8 wide, a gap's width
        lda #ATT_COL
        sta COLUP0
        lda #CURSOR_COL
        sta COLUP1
        sta WSYNC               ; ---- line 0
        lda DCLK                ; the clock's bar: a step is 8 clocks of searching,
        clc                     ; and is 8 clocks long on the screen
        adc #7
        lsr
        lsr
        lsr
        tay
        sta WSYNC               ; ---- line 1
        sta WSYNC               ; ---- lines 2 to 5: the detection clock
        lda DidClkCol,y         ; 4
        sta COLUPF              ; 7
        lda DidClk1,y           ; 11
        sta PF1                 ; 14
        lda DidClk2,y           ; 18
        sta PF2                 ; 21
        sta WSYNC
        sta WSYNC
        sta WSYNC
        sta WSYNC               ; ---- line 6
        lda #0
        sta PF1
        sta PF2
        tay                     ; no missile in line 7
        ldx #7
        DIDOPEN 20              ; ---- lines 7 to 19: the sky
        DIDWALL DWT+0, DWB+0, PHYS_COL, 30
        DIDOPEN 42
        DIDWALL DWT+4, DWB+4, ADMIN_COL, 52
        DIDOPEN 64
        DIDWALL DWT+8, DWB+8, TECH_COL, 74
        DIDOPEN 84              ; ---- lines 74 to 83: the vault
        SUBROUTINE
        sta WSYNC               ; ---- lines 84 and 85: its floor
        sty ENAM0
        lda #$FF
        sta PF1
        sta PF2
        sta WSYNC
        sta WSYNC               ; ---- line 86
        lda #0
        sta PF0
        sta PF1
        sta PF2
        sta WSYNC               ; ---- line 87: a mark where each gauge is full
        lda #FRAME_COL+2
        sta COLUPF
        lda #DM_G_C
        sta PF1                 ; C and A are each other's mirror image
        lda #DM_G_I
        sta PF2
        ldx #GAUGE_COL          ; the gauges flash red after a breach
        lda DPH
        cmp #PH_BREACH
        bne .gc
        lda frame
        and #8
        beq .gc
        ldx #ATT_COL
.gc     ldy #17
.g      sta WSYNC               ; ---- lines 88 to 105: the gauges, C left, I middle, A right
        stx COLUPF              ; 3
        cpy DCIA                ; 6   a gauge is lit in the lines under its level
        lda #0                  ; 8
        bcs .c                  ; 10 / 11
        lda #DM_G_C             ; 12
.c      sta PF1                 ; 15  C: blocks 8 and 9
        cpy DCIA+1              ; 18
        lda #0                  ; 20
        bcs .i                  ; 22 / 23
        lda #DM_G_I             ; 24
.i      sta PF2                 ; 27  I: 19 and 20, the same both sides
        cpy DCIA+2              ; 30
        lda #0                  ; 32
        bcs .a                  ; 34 / 35
        lda #DM_G_A             ; 36
.a      nop                     ; 38
        nop                     ; 40
        sta PF1                 ; 43  A: 30 and 31. Any time from 39 to 59
        dey
        bpl .g
        sta WSYNC               ; ---- lines 106 to 108
        lda #0
        sta PF1
        sta PF2
        lda #LETTER_COL
        sta COLUPF
        sta WSYNC
        sta WSYNC
        ldy #14
.t      sta WSYNC               ; ---- lines 109 to 123: the letters
        lda DidGlyC,y           ; 4
        sta PF1                 ; 7
        lda DidGlyI,y           ; 11
        sta PF2                 ; 14
        lda DidGlyA,y           ; 18
        nop                     ; 20
        nop                     ; 22
        nop                     ; 24
        nop                     ; 26
        nop                     ; 28
        nop                     ; 30
        nop                     ; 32
        nop                     ; 34
        nop                     ; 36
        nop                     ; 38
        sta PF1                 ; 41  any time from 39 to 59
        dey
        bpl .t
        sta WSYNC               ; ---- line 124: everything back as the kit left it
        lda #0
        sta PF1
        sta PF2
        sta ENAM0
        sta ENAM1
        lda #6
        sta NUSIZ0
        sta NUSIZ1
        lda #CELL_COL
        sta COLUP0
        sta COLUP1
        lda #CURSOR_COL
        sta COLUPF
        lda #$10
        sta CTRLPF
        sta WSYNC               ; ---- lines 125 and 126
        sta WSYNC
        sta WSYNC               ; ---- line 127: the kit's two lines of text follow
        jmp HiTail

        include "did_pic.inc"   ; the clock's bar, the letters, the cursor's lines: from the model
