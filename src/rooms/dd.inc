; Detection Dial. Ten thousand events, each with a suspicion score, and three
; of them an attack. You choose the score from which an event is an alert.
; docs/rooms/detection-dial.md is the spec, and sims/dd_model.py the answer
; key the test compares this with.
;
; One room in the kit's picture: a help page first (VST 0), then the room. The
; day's events are tables made by the toy's own dice: dd_tab.inc. The console
; looks up the alerts, and does the two divisions itself.
; Every global label starts with Dd: all rooms share one set of names.

        include "dd_tab.inc"

; ================================================================ start and work
        SUBROUTINE
DdInit  lda #0
        sta VST
        sta VHELP
        rts

        SUBROUTINE
DdWork  ldx VST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta VST
        jmp DdFresh
.help   lda VHELP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda VHELP
        ldx #HELP_DD
        jsr HelpStep
        inc VHELP
        jmp .help
.out    rts
.room   cmp #0
        bne .units
        jsr DdInput
.units  lda VCLR                ; clearing first, a column a unit
        beq .text
        TIME_LEFT 16
        bcc .out
        dec VCLR
        ldx VCLR
        jsr ClearCol
        jmp .units
.text   lda VSTEP               ; then the numbers: a line is built, then drawn a half at a time
        bne .half
        lda VDL
        beq .shade
        TIME_LEFT 40
        bcc .out
        jsr DdBuild
        jmp .text
.half   TIME_LEFT TEXT_TICKS+2
        bcc .out
        jsr DdHalf
        jmp .text
.shade  lda VSH                 ; then the shade under what is alerted on, a column a unit
        cmp VT
        beq .pins
        TIME_LEFT 6
        bcc .out2
        jsr DdShade
        jmp .shade
.pins   lda VPIN                ; then the three attacks' pins, a dot a unit
        beq .bars
        TIME_LEFT 5
        bcc .out2
        jsr DdPinDot
        jmp .pins
.bars   lda VDX                 ; and the bars, eight dots a unit
        cmp #96
        bcs .out2
        TIME_LEFT 19
        bcc .out2
        jsr DdCol
        jmp .bars
.out2   rts

; DdFresh: the detector and the threshold the toy starts with.
        SUBROUTINE
DdFresh lda #DD_DET0
        sta VDET
        lda #DD_T0
        sta VT
        lda #0
        sta VPRE
        sta VHELD
        sta VSTEP
; DdNewDet: another detector. Its tables, and its picture drawn from nothing.
DdNewDet
        ldx VDET
        lda DdGeLoL,x
        sta VP
        lda DdGeLoH,x
        sta VP+1
        lda DdGeHiL,x
        sta VPH
        lda DdGeHiH,x
        sta VPH+1
        lda DdBarL,x
        sta VPB
        lda DdBarH,x
        sta VPB+1
        lda #12
        sta VCLR
        lda #0
        sta VDX
        sta VDY
        lda #24
        sta VPIN
        lda #DD_T_MAX+1
        sta VSH
; DdCalc: the attacks caught and the alerts, at this threshold. The kit's
; cursor marks it.
DdCalc  lda VDET
        asl
        clc
        adc VDET
        tax                     ; this detector's three scores
        ldy #0
        lda DdScore,x
        cmp VT
        bcc .a
        iny
.a      lda DdScore+1,x
        cmp VT
        bcc .b
        iny
.b      lda DdScore+2,x
        cmp VT
        bcc .c
        iny
.c      sty VCAU
        lda VT
        sec
        sbc #DD_T_MIN
        sta VT0
        ldx #0                  ; the benign events at or over it. The high byte: how many
        ldy #39                 ; of the 40 places where it falls lie beyond this score
.h      lda (VPH),y
        cmp VT0
        bcc .hn
        beq .hn
        inx
.hn     dey
        bpl .h
        ldy VT0
        lda (VP),y              ; the low byte, and the attacks caught
        clc
        adc VCAU
        sta VAL
        txa
        adc #0
        sta VAL+1
        lda #$0F
        sta VDL
        tya
        cmp #95
        bcc .x
        lda #94
.x      ldy #DD_BALL_Y
        jmp SetCursor

; ================================================================ the controls
; RESET first. Then fire, or else up, or else down. Then left or right, which
; repeats when held: a step at once, and after 12 frames one every 2.
        SUBROUTINE
DdInput lda btnNew
        and #$01
        beq .nr
        jmp DdFresh
.nr     lda #0
        sta VT0                 ; VT0: 1 the threshold moved, 2 the detector changed
        lda btnNew
        bpl .nf
        lda VDET                ; fire: the next of three thresholds worth seeing
        asl
        clc
        adc VDET
        adc VPRE
        tax
        lda DdPre,x
        sta VT
        ldx VPRE
        inx
        cpx #3
        bcc .p
        ldx #0
.p      stx VPRE
        inc VT0
        bne .lr
.nf     lda joyNew
        and #$10
        beq .nu
        ldx VDET                ; up: the next detector
        inx
        cpx #3
        bcc .d
        ldx #0
        beq .d
.nu     lda joyNew
        and #$20
        beq .lr
        ldx VDET                ; down: the one before
        dex
        bpl .d
        ldx #2
.d      stx VDET
        lda #2
        sta VT0
.lr     lda joy
        and #$C0
        bne .held
        sta VHELD
        beq .done
.held   inc VHELD
        ldx VHELD
        cpx #1
        beq .step
        cpx #DD_HOLD+1
        bcc .wrap
        txa
        lsr
        bcs .wrap
.step   lda joy
        and #$40
        beq .right
        lda VT                  ; left
        cmp #DD_T_MIN+1
        bcc .wrap
        dec VT
        bne .moved
.right  lda VT
        cmp #DD_T_MAX
        bcs .wrap
        inc VT
.moved  lda VT0
        ora #1
        sta VT0
.wrap   lda VHELD               ; a byte: keep it from running out
        cmp #201
        bcc .done
        sbc #100
        sta VHELD
.done   lda VT0
        beq .out
        cmp #2
        bcc .calc
        jmp DdNewDet
.calc   jmp DdCalc
.out    rts

; ================================================================ the picture
; DdCol: up to eight dots of the bar at column VDX, from the bottom.
        SUBROUTINE
DdCol   ldy VDX
        lda (VPB),y
        sta VT0
        lda #8
        sta VQ
.d      lda VDY
        cmp VT0
        bcs .next
        lda #DD_BAR_BASE
        sec
        sbc VDY
        tay
        ldx VDX
        jsr Plot
        inc VDY
        dec VQ
        bne .d
        rts
.next   lda #0
        sta VDY
        inc VDX
        rts

; DdPinDot: one dot of a pin. VPIN counts down: its low three bits say which
; dot, the rest which attack.
        SUBROUTINE
DdPinDot
        dec VPIN
        lda VDET
        asl
        clc
        adc VDET
        sta VT0
        lda VPIN
        lsr
        lsr
        lsr
        clc
        adc VT0
        tax
        lda VPIN
        and #$07
        tay
        lda DdScore,x
        sec
        sbc #DD_T_MIN
        clc
        adc DdPinDX,y
        tax
        lda DdPinY,y
        tay
        jmp Plot

; DdShade: the shade moves one column towards the threshold.
        SUBROUTINE
DdShade lda VSH
        cmp VT
        bcc .less
        dec VSH                 ; more is alerted on: a column more
        lda VSH
        sec
        sbc #DD_T_MIN
        sta VT0
        tax
        ldy #DD_SHADE_Y
        jsr Plot
        ldx VT0
        ldy #DD_SHADE_Y+1
        jmp Plot
.less   sbc #DD_T_MIN-1         ; carry is clear: this takes DD_T_MIN away
        sta VT0
        tax
        ldy #DD_SHADE_Y
        jsr Unplot
        ldx VT0
        ldy #DD_SHADE_Y+1
        jsr Unplot
        inc VSH
        rts

; ================================================================ the numbers
; DdBuild: take the first line that is waiting, and build its 24 characters in VBUF.
        SUBROUTINE
DdBuild ldx #0
        lda VDL
.scan   lsr
        bcs .found
        inx
        bne .scan
.found  stx VLINE
        lda DdBit,x
        eor VDL
        sta VDL
        lda #1
        sta VSTEP
        cpx #1                  ; no attack caught: the second line has other words
        bne .tx
        lda VCAU
        bne .tx
        ldx #4
.tx     lda DdTxAt,x
        clc
        adc #23
        tay
        ldx #23
.cp     lda DdTx,y
        sta VBUF,x
        dey
        dex
        bpl .cp
        ldx VLINE
        beq .alerts
        dex
        beq .onein
        dex
        beq .staff
        lda VT                  ; the threshold, and the detector's name
        sta VQ
        lda #0
        sta VQ+1
        jsr DdDigits
        jsr DdBlank
        lda VDIG+2
        sta VBUF+6
        lda VDIG+3
        sta VBUF+7
        lda VDIG+4
        sta VBUF+8
        lda VDET
        asl
        asl
        clc
        adc VDET
        tax
        ldy #0
.nm     lda DdName,x
        sta VBUF+19,y
        inx
        iny
        cpy #5
        bne .nm
        rts
.alerts lda VAL                 ; the alerts, and the attacks caught
        sta VQ
        lda VAL+1
        sta VQ+1
        jsr DdDigits
        jsr DdBlank
        ldx #4
.a5     lda VDIG,x
        sta VBUF+7,x
        dex
        bpl .a5
        lda VCAU
        ora #"0"
        sta VBUF+21
        rts
.onein  lda VCAU                ; one real alert in so many: the alerts over the attacks caught, halves up
        beq .none
        asl
        sta VD
        lda VAL
        asl
        sta VQ
        lda VAL+1
        rol
        sta VQ+1
        lda VQ
        clc
        adc VCAU
        sta VQ
        bcc .dv
        inc VQ+1
.dv     jsr DdDiv
        jsr DdDigits
        jsr DdBlank
        ldx #4
.o5     lda VDIG,x
        sta VBUF+11,x
        dex
        bpl .o5
.none   rts
.staff  lda VAL                 ; analysts, in tenths: 4 minutes an alert and 480 a shift, so the alerts over 12
        clc
        adc #6
        sta VQ
        lda VAL+1
        adc #0
        sta VQ+1
        lda #12
        sta VD
        jsr DdDiv
        jsr DdDigits
        lda VDIG+1
        cmp #"0"
        bne .s1
        lda #" "
        sta VDIG+1
        lda VDIG+2
        cmp #"0"
        bne .s1
        lda #" "
        sta VDIG+2
.s1     lda VDIG+1
        sta VBUF+18
        lda VDIG+2
        sta VBUF+19
        lda VDIG+3
        sta VBUF+20
        lda VDIG+4
        sta VBUF+22
        rts

DdBit   .byte 1, 2, 4, 8
DdTxAt  .byte 0, 24, 48, 72, 96

; DdDiv: VQ divided by VD (under 128), a bit at a time. The whole part is left in VQ.
        SUBROUTINE
DdDiv   ldx #16
        lda #0
.l      asl VQ
        rol VQ+1
        rol
        cmp VD
        bcc .n
        sbc VD
        inc VQ
.n      dex
        bne .l
        rts

; DdDigits: VQ as five digits in VDIG, by taking 10,000s, 1,000s, 100s and 10s away.
        SUBROUTINE
DdDigits
        ldx #0
.p      lda #"0"
        sta VDIG,x
.s      lda VQ
        sec
        sbc DdPowLo,x
        tay
        lda VQ+1
        sbc DdPowHi,x
        bcc .next
        sta VQ+1
        sty VQ
        inc VDIG,x
        bne .s
.next   inx
        cpx #4
        bne .p
        lda VQ
        ora #"0"
        sta VDIG+4
        rts
DdPowLo .byte <10000, <1000, 100, 10
DdPowHi .byte >10000, >1000, 0, 0

; DdBlank: spaces for the noughts in front.
        SUBROUTINE
DdBlank ldx #0
.b      lda VDIG,x
        cmp #"0"
        bne .out
        lda #" "
        sta VDIG,x
        inx
        cpx #4
        bne .b
.out    rts

; DdHalf: draw half of the line in VBUF.
        SUBROUTINE
DdHalf  ldx VLINE
        lda DdRow,x
        sta trow
        lda #0
        sta tptr+1
        ldx VSTEP
        cpx #2
        beq .right
        inc VSTEP
        sta tcol
        lda #VBUF
        bne .draw
.right  sta VSTEP               ; the line is done
        lda #12
        sta tcol
        lda #VBUF+12
.draw   sta tptr
        lda #12
        sta tlen
        jmp DrawStr
