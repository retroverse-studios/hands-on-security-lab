; Defence in Depth's rules: the board, the stick, the attack, and the sums
; for the walls and the gauges. sims/did_model.py is the same rules in
; Python, and the test compares the two. A slice of its own: the kit
; calls into did.inc, and did.inc calls here through DidFar in the fixed
; slice, with X = which routine.
        SUBROUTINE
DidRules
        lda DidRuleHi,x
        pha
        lda DidRuleLo,x
        pha
        rts
DidRuleLo .byte <(DidStart-1), <(DidInput-1), <(DidStep-1), <(DidWalls-1), <(DidSums-1)
DidRuleHi .byte >(DidStart-1), >(DidInput-1), >(DidStep-1), >(DidWalls-1), >(DidSums-1)

; ---------------------------------------------------------------- the board
; DidStart: a new game. The dice start from the same seed every time.
        SUBROUTINE
DidStart
        lda #<DM_SEED
        sta DRNG
        lda #>DM_SEED
        sta DRNG+1
        lda #0
        sta DWON
        sta DLOST
        sta DSI
        sta DCYK                ; nothing to draw until the first frame's work
        sta DAYK
        ldx #23
        lda #$FF                ; solid walls until they are built
.f      sta DWT,x
        dex
        bpl .f
        ; and a board

; DidNewBoard: fresh gaps, nothing plugged, the cursor on the attacker.
        SUBROUTINE
DidNewBoard
        ldx #0                  ; the wall
        ldy #0                  ; the gap
.wall   jsr DidRand
        and #3                  ; how far along the whole wall is pushed
        cpx #2
        beq .k
        cmp #3                  ; five gaps leave room for 0 to 2
        bne .k
        lda #1
.k      sta T_BLK
        lda DidN,x
        sta T_BD
.gap    jsr DidRand
        and #3                  ; and each gap by itself
        clc
        adc T_BLK
        sta DGAP,y
        lda #0
        sta DPLUG,y
        lda T_BLK
        clc
        adc DidPitch,x
        sta T_BLK
        iny
        dec T_BD
        bne .gap
        inx
        cpx #3
        bne .wall
        lda #0
        sta DCW
        sta DCG
        lda #DS_EDIT
        sta DST
        jsr DidHome
        lda #M_TEXT|M_WALLS|M_SUMS
        sta DDIRTY
        rts

; DidHome: the attacker back in the sky, failed controls mended.
        SUBROUTINE
DidHome ldy #13
.h      lda DPLUG,y
        and #$7F
        sta DPLUG,y
        dey
        bpl .h
        lda #DM_X_HOME
        sta DAX
        lda DidY
        sta DAY
        lda #0
        sta DLV
        sta DPH
        sta DCLK
        rts

; DidRand: the dice. A sixteen-bit shift, 7 left, 9 right, 8 left. -> A.
; Changes only A.
        SUBROUTINE
DidRand lda DRNG+1
        lsr
        lda DRNG
        ror
        eor DRNG+1
        sta DRNG+1
        ror
        eor DRNG
        sta DRNG
        eor DRNG+1
        sta DRNG+1
        rts

; ---------------------------------------------------------------- the stick
; One new push a frame. Fire first, then RESET, then up, down, left, right.
        SUBROUTINE
DidInput
        ldx DST
        cpx #DS_CHOOSE
        bne .nc
        jmp DidInChoose
.nc     cpx #DS_OVER
        bne .edit
        jmp DidInOver
.edit   lda btnNew
        bpl .nf
        lda DCW
        bne .gap
        jmp DidLaunch           ; fire on the attacker
.gap    ldy DCG
        lda DPLUG,y
        beq .ch
        lda #0                  ; fire on a plugged gap: the control comes out
        sta DPLUG,y
        lda #SFX_REMOVE
        jsr DidSfx
        ldx DCW
        lda DidWallBit-1,x
        ora #M_STATUS|M_SUMS
        bne DidMark
.ch     ldx DCW                 ; fire on an open one: offer the layer's first free control
        lda DidCtlLast-1,x
        sta DCS
        lda #1
        jsr DidStepCs
        lda #DS_CHOOSE
        sta DST
        lda #M_TEXT
        bne DidMark
.nf     lsr
        bcc .stick
        jmp DidNewBoard         ; RESET: new walls
.stick  lda joyNew
        and #$10
        bne .up
        lda joyNew
        and #$20
        bne .down
        bit joyNew
        bvs .left
        bmi .right
        rts
.up     lda DCW
        beq .rts
        jsr DidCurBlk
        dec DCW
        beq .moved
        bne .near
.down   lda DCW
        cmp #3
        beq .rts
        jsr DidCurBlk
        inc DCW
.near   ldx #0                  ; to the gap of the new wall nearest the old place
        stx T_WANT
        ldx DCW
        dex
        jsr DidNear
        sty DCG
        bpl .moved
.left   ldx DCW
        beq .rts
        lda DCG
        cmp DidFirst-1,x
        beq .rts
        dec DCG
        bpl .moved
.right  ldx DCW
        beq .rts
        lda DCG
        cmp DidLastGap-1,x
        beq .rts
        inc DCG
.moved  lda #M_STATUS
DidMark ora DDIRTY
        sta DDIRTY
.rts    rts

; DidCurBlk: the block the cursor is over. -> A.
        SUBROUTINE
DidCurBlk
        lda #15
        ldx DCW
        beq .r
        ldy DCG
        lda DGAP,y
.r      rts

; Choosing a control: left and right go through the layer's free ones,
; fire places it, up or down gives up.
        SUBROUTINE
DidInChoose
        lda btnNew
        bpl .nf
        ldy DCG
        ldx DCS
        inx
        stx DPLUG,y
        lda #SFX_PLACE
        jsr DidSfx
        ldx DCW
        lda DidWallBit-1,x
        ora #M_TEXT|M_SUMS
        bne .edit
.nf     lda joyNew
        and #$30
        beq .lr
        lda #M_TEXT
.edit   ldx #DS_EDIT
        stx DST
        bne DidMark
.lr     bit joyNew
        bvs .l
        bpl .rts
        lda #1
        bne .st
.l      lda #$FF
.st     jsr DidStepCs
        lda #M_STATUS
        bne DidMark
.rts    rts

; DidStepCs: DCS to the next control of the cursor's layer that is in no
; gap, forwards (A = 1) or back (A = $FF). There is always one: an open gap
; means a control of its layer is not placed.
        SUBROUTINE
DidStepCs
        sta T_X
        ldx DCW
.again  lda T_X
        bmi .back
        lda DCS
        cmp DidCtlLast-1,x
        bne .inc
        lda DidCtlFirst-1,x
        bpl .set
.inc    clc
        adc #1
        bne .set
.back   lda DCS
        cmp DidCtlFirst-1,x
        bne .dec
        lda DidCtlLast-1,x
        bpl .set
.dec    sec
        sbc #1
.set    sta DCS
        clc
        adc #1
        ldy #13
.f      cmp DPLUG,y
        beq .again
        dey
        bpl .f
        rts

; After an attack: fire goes back to the same board, RESET to a new one.
        SUBROUTINE
DidInOver
        lda btnNew
        bpl .nf
        jsr DidHome
        lda #DS_EDIT
        sta DST
        lda #M_TEXT|M_WALLS
        jmp DidMark
.nf     lsr
        bcc .rts
        jmp DidNewBoard
.rts    rts

; DidNear: the gap of wall X (0-2) nearest to block A. T_WANT: 0 any gap,
; otherwise open ones. -> Y its place in DGAP, with N set if there is
; none; T_BD how far. The lowest of equals.
        SUBROUTINE
DidNear sta T_BLK
        lda #$FF
        sta T_BEST
        sta T_BD
        ldy DidLastGap,x
        lda DidN,x
        tax
.l      lda T_WANT
        beq .ok
        lda DPLUG,y
        beq .ok
        bpl .n
.ok     lda DGAP,y
        sec
        sbc T_BLK
        bcs .p
        eor #$FF
        adc #1
.p      cmp T_BD
        beq .t
        bcs .n
.t      sta T_BD
        sty T_BEST
.n      dey
        dex
        bne .l
        ldy T_BEST
        rts

; ---------------------------------------------------------------- the attack
        SUBROUTINE
DidLaunch
        jsr DidHome
        lda #DS_ATTACK
        sta DST
.d      jsr DidRand             ; the detection clock: a roll of 0 to 99, and 16
        and #127
        cmp #DM_D_SPAN
        bcs .d
        adc #DM_D_MIN
        sta DCLK
        sta DD0
        lda #0
        sta DFL
        sta DTICK
        lda #SFX_LAUNCH
        jsr DidSfx
        lda #M_STATUS
        jmp DidMark

; DidSfx: start effect A on channel 1. Changes only A.
DidSfx  sta DSI
        lda #0
        sta DSA
        rts

; DidStep: one step of the attack.
        SUBROUTINE
DidStep ldx DPH
        beq DidThink
        dex
        bne .n1
        jmp DidMove
.n1     dex
        bne .n2
        jmp DidDrop
.n2     jmp DidPoke

; Thinking: where next? In the sky, any open gap of the first wall. In the
; first corridor, the gap that leaves the least searching to the vault. In
; the second, the nearest. If the wall below has no open gap, a plug to probe.
        SUBROUTINE
DidThink
        lda DLV
        cmp #3
        bne .go
        lda #PH_BREACH          ; in the vault
        sta DPH
        lda #DS_OVER
        sta DST
        lda DLOST
        cmp #99
        bcs .m
        inc DLOST
.m      lda #SFX_BREACH
        jsr DidSfx
        lda #M_TEXT
        jmp DidMark
.go     lda DAX
        sec
        sbc #18
        lsr
        lsr
        sta T_AB                ; the block the attacker is at
        lda DFL
        and #$FF-F_FAST-F_POKE
        sta DFL
        lda #1
        sta T_WANT
        ldx DLV
        lda T_AB
        jsr DidNear
        bpl .open
        jmp .sealed
.open   ldx DLV
        beq .entry
        dex
        beq .mid
        jmp .tgt                ; the last wall: the nearest open gap

.entry  ldx #0                  ; how many are open?
        ldy #4
.cnt    lda DPLUG,y
        beq .o
        bpl .c
.o      inx
.c      dey
        bpl .cnt
        stx T_BD
        jsr DidRand
        and #7
.mod    cmp T_BD
        bcc .pick
        sbc T_BD
        bcs .mod
.pick   tax                     ; that many open gaps along from the left
        ldy #$FF
.nx     iny
        lda DPLUG,y
        beq .op
        bpl .nx
.op     dex
        bpl .nx
        lda DFL
        ora #F_FAST             ; and run to it: the clock is not running yet
        sta DFL
        jmp .tgt

.mid    lda #$FF
        sta O_BD
        sta O_BEST
        ldy #9
.ml     sty O_Y
        lda DPLUG,y
        beq .mo
        bpl .mn
.mo     lda DGAP,y              ; this far to the gap,
        sec
        sbc T_AB
        bcs .mp
        eor #$FF
        adc #1
.mp     sta T_X
        ldx #2                  ; and this far on to the last wall's nearest
        lda DGAP,y
        jsr DidNear
        bmi .mc                 ; unless that wall is sealed
        lda T_X
        clc
        adc T_BD
        sta T_X
.mc     lda T_X
        cmp O_BD
        beq .mt
        bcs .mn
.mt     sta O_BD
        lda O_Y
        sta O_BEST
.mn     ldy O_Y
        dey
        cpy #5
        bcs .ml
        ldy O_BEST
        jmp .tgt

.sealed lda DFL
        ora #F_POKE
        sta DFL
        and #F_PROBING
        bne .next
        lda DFL                 ; the first probe: the nearest plug
        ora #F_PROBING
        sta DFL
        lda #0
        sta T_WANT
        ldx DLV
        lda T_AB
        jsr DidNear
        jmp .tgt
.next   ldx DLV                 ; then the plug on one side or the other
        jsr DidRand
        lsr
        ldy DTG
        bcc .dn
        iny
        tya
        cmp DidLastGap,x
        beq .tgt
        bcc .tgt
        dey                     ; off the end: the other way
        dey
        bpl .tgt
.dn     dey
        bmi .fix
        tya
        cmp DidFirst,x
        bcs .tgt
.fix    iny
        iny
.tgt    sty DTG
        lda DGAP,y
        asl
        asl
        clc
        adc #18
        sta DTX
        lda #PH_MOVE
        sta DPH
        lda #M_STATUS
        jmp DidMark

; Moving sideways to the gap. Every clock moved is a tick of the detection
; clock, except the run across the sky to the way in.
        SUBROUTINE
DidMove lda DAX
        cmp DTX
        bne .go
        lda #0                  ; there: down through it, or a poke at its plug
        sta DPK
        lda DFL
        lsr
        lda #PH_DROP
        bcc .p
        lda #PH_POKE
.p      sta DPH
        rts
.go     lda DFL                 ; carry set: the gap is to the left
        and #F_FAST
        beq .slow
        lda DAX
        bcs .fl
        adc #4
        bne .fs
.fl     sbc #4
.fs     sta DAX
        rts
.slow   bcs .sl
        inc DAX
        bne DidTick
.sl     dec DAX
        ; a tick of the clock

; DidTick: a tick of the detection clock. -> Z set if that was the last:
; the attacker is caught.
DidTick dec DCLK
        bne .r
        lda #PH_CAUGHT
        sta DPH
        lda #DS_OVER
        sta DST
        lda DWON
        cmp #99
        bcs .m
        inc DWON
.m      lda #SFX_CAUGHT
        jsr DidSfx
        lda #M_TEXT
        jsr DidMark
        lda #0
.r      rts

; Dropping through a gap to the next level: 22 lines, 2 a step.
        SUBROUTINE
DidDrop inc DAY
        inc DAY
        ldx DLV
        lda DAY
        cmp DidY+1,x
        bne .r
        inc DLV
        lda DFL
        and #$FF-F_PROBING
        sta DFL
        lda #PH_THINK
        sta DPH
.r      rts

; Poking at a plug: four steps in, four back, the clock running. Then a
; roll: 9 times in 100 the control fails and its gap is open.
        SUBROUTINE
DidPoke lda DPK
        cmp #4
        lda DAY
        bcs .up
        adc #2
        bne .s
.up     sbc #2
.s      sta DAY
        inc DPK
        jsr DidTick
        beq .r
        lda DPK
        cmp #8
        bne .r
        jsr DidRand
        cmp #DM_FAIL
        bcs .nf
        ldy DTG
        lda DPLUG,y
        ora #$80
        sta DPLUG,y
        lda DFL
        ora #F_FAILED
        sta DFL
        lda #SFX_FAIL
        jsr DidSfx
        ldx DLV
        lda DidWallBit,x
        jsr DidMark
.nf     lda #PH_THINK
        sta DPH
.r      rts

; ---------------------------------------------------------------- the walls and the gauges
; DidWalls: the 8 playfield bytes of one wall from its gaps: the lowest
; wall that is waiting. Each wall is PF1 left, PF2 left, PF2 right, PF1
; right, with the playfield mirrored: so blocks 0 to 31 are bits 7-0, 0-7,
; 7-0, 0-7 of the four bytes.
        SUBROUTINE
DidWalls
        ldx #0
        lda DDIRTY
        and #$10
        bne .go
        inx
        bit DDIRTY
        bvs .go
        inx
.go     lda DDIRTY
        and DidWallClr,x
        sta DDIRTY
        txa
        asl
        asl
        sta T_WANT              ; the wall's first byte
        tay
        lda #$FF
        sta DWT,y
        sta DWT+1,y
        sta DWT+2,y
        sta DWT+3,y
        sta DWB,y
        sta DWB+1,y
        sta DWB+2,y
        sta DWB+3,y
        ldy DidLastGap,x
        lda DidN,x
        sta T_X
.g      lda DGAP,y              ; a gap is two blocks
        jsr .blk
        lda DGAP,y
        clc
        adc #1
        jsr .blk
        dey
        dec T_X
        bne .g
        rts
.blk    pha
        lsr
        lsr
        lsr
        ora T_WANT
        tax                     ; the byte
        pla
        and #7
        sta T_BLK
        txa
        lsr
        bcc .even
        lda #7                  ; the second and fourth bytes run the other way
        sbc T_BLK
        sta T_BLK
.even   sty T_BD
        ldy T_BLK
        lda DidBit,y
        eor #$FF
        ldy T_BD
        sta T_BLK
        and DWB,x               ; open on the lines that show every gap,
        sta DWB,x
        lda DPLUG,y
        beq .open
        bpl .r
.open   lda T_BLK               ; and on the others unless it is plugged
        and DWT,x
        sta DWT,x
.r      rts

DidWallBit .byte $10, $40, $80
DidWallClr .byte $EF, $BF, $7F
DidBit  .byte $80, $40, $20, $10, $08, $04, $02, $01

; DidSums: what the placed controls add up to for C, I and A. Each gauge
; is full at 9, and is kept doubled: the kernel's gauge is 18 lines.
        SUBROUTINE
DidSums lda #0
        sta DCIA
        sta DCIA+1
        sta DCIA+2
        ldy #13
        clc                     ; and it stays clear: no sum passes 20
.g      lda DPLUG,y
        and #$7F
        beq .n
        tax
        lda DidAddC-1,x
        adc DCIA
        sta DCIA
        lda DidAddI-1,x
        adc DCIA+1
        sta DCIA+1
        lda DidAddA-1,x
        adc DCIA+2
        sta DCIA+2
.n      dey
        bpl .g
        ldx #2
.c      lda DCIA,x
        cmp #9
        bcc .d
        lda #9
.d      asl
        sta DCIA,x
        dex
        bpl .c
        rts

        include "did_tab.inc"

