; The Cipher Bureau. A message, and a cipher that swaps every letter for
; another. Fire scrambles the alphabet again; the console counts the letters
; of what was sent and draws the twelve commonest as bars, which never change.
; docs/rooms/cipher-bureau.md is the spec, and sims/cb_model.py the answer
; key the test compares this with.
;
; One room in the kit's picture: a help page first (KST 0), then the room.
; Every global label starts with Cb: all rooms share one set of names.

CB_SHUFFLE = 1                  ; KPH
CB_COUNT   = 2
CB_PICK    = 3
CB_CLEAR   = 4

        include "cb_tab.inc"

; ================================================================ start and work
        SUBROUTINE
CbInit  lda #0
        sta KST
        sta KHELP
        rts

        SUBROUTINE
CbWork  ldx KST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta KST
        jmp CbFresh
.help   lda KHELP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda KHELP
        ldx #HELP_CB
        jsr HelpStep
        inc KHELP
        jmp .help
.out    rts
.room   cmp #0
        bne .units
        jsr CbInput
.units  ldx KPH                 ; the work after a scramble, a piece at a time
        beq .draw
        TIME_LEFT 18
        bcc .out
        dex
        bne .n1
        jsr CbSwap
        jmp .units
.n1     dex
        bne .n2
        jsr CbCount
        jmp .units
.n2     dex
        bne .n3
        jsr CbPick
        jmp .units
.n3     jsr CbClear
        jmp .units
.draw   lda KSTAT               ; then the picture: the fixed text, half a line a unit
        beq .rows
        TIME_LEFT TEXT_TICKS+2
        bcc .out
        jsr CbStatic
        jmp .draw
.rows   lda KDL                 ; the rows that change, two characters a unit
        beq .bars
        TIME_LEFT 16
        bcc .out2
        jsr CbPair
        jmp .rows
.bars   lda KBX                 ; and the bars, a row of dots a unit
        cmp #12
        bcs .out2
        TIME_LEFT 16
        bcc .out2
        jsr CbBarRow
        jmp .bars
.out2   rts

; CbFresh: the alphabet in order, so what is sent is the message itself.
        SUBROUTINE
CbFresh ldx #25
.k      txa
        sta KKEY,x
        dex
        bpl .k
        lda #<CB_SEED
        sta KRNG
        lda #>CB_SEED
        sta KRNG+1
        lda #"0"
        sta KN
        sta KN+1
        sta KN+2
        lda #" "
        sta KN+3
        lda #8
        sta KSTAT
        lda #0
        sta KDL
        sta KI
        lda #12
        sta KBX
        lda #CB_COUNT           ; count it, pick the twelve, clear, and draw
        sta KPH
        lda #$FF
        sta cur
        rts

; The controls: RESET, then fire, which waits for the last scramble to be drawn from.
        SUBROUTINE
CbInput lda btnNew
        and #$01
        bne CbFresh
        lda btnNew
        bpl .out
        lda KPH
        bne .out
        ldx #KN+2
        ldy #3
        jsr CbBump
        lda #CB_SHUFFLE
        sta KPH
        lda #25
        sta KI
.out    rts

; CbBump: add one to a number kept as digits. X: where its last digit is. Y: how many.
        SUBROUTINE
CbBump  inc 0,x
        lda 0,x
        cmp #"9"+1
        bcc .ok
        lda #"0"
        sta 0,x
        dex
        dey
        bne CbBump
.ok     rts

; CbRand: the dice, as Defence in Depth's. A sixteen-bit shift, 7 left, 9 right, 8 left. -> A.
        SUBROUTINE
CbRand  lda KRNG+1
        lsr
        lda KRNG
        ror
        eor KRNG+1
        sta KRNG+1
        ror
        eor KRNG
        sta KRNG
        eor KRNG+1
        sta KRNG+1
        rts

; ================================================================ a scramble
; CbSwap: one throw of the dice for the shuffle. The letter at place KI
; changes places with one at or before it. A throw beyond it is thrown
; again in the next unit, so a unit is never long.
        SUBROUTINE
CbSwap  jsr CbRand
        ldx KI
        and CbMask,x
        cmp KI
        beq .ok
        bcs .out
.ok     tax
        ldy KI
        lda KKEY,x
        sta KT0
        lda KKEY,y
        sta KKEY,x
        lda KT0
        sta KKEY,y
        dec KI
        bne .out
        lda #CB_COUNT
        sta KPH
.out    rts

; CbCount: count the letters of what is sent, sixteen characters a unit.
        SUBROUTINE
CbCount lda KI
        bne .go
        ldx #25
.z      sta KCNT,x
        dex
        bpl .z
.go     lda #16
        sta KT0
.c      ldy KI
        cpy #CB_LEN
        bcs .done
        lda CbText,y
        sec
        sbc #"A"
        cmp #26
        bcs .skip               ; a space or a full stop
        tax
        lda KKEY,x
        tax
        inc KCNT,x
.skip   inc KI
        dec KT0
        bne .c
        rts
.done   lda #CB_PICK
        sta KPH
        lda #0
        sta KI
        rts

; CbPick: the commonest letter not yet picked. Of two alike, the earlier in the alphabet.
        SUBROUTINE
CbPick  lda #0
        sta KT0
        ldx #25
.p      lda KCNT,x
        bmi .n
        cmp KT0
        bcc .n
        sta KT0
        stx KT1
.n      dex
        bpl .p
        ldx KT1
        lda KCNT,x
        ora #$80
        sta KCNT,x
        ldy KI
        txa
        sta KTOP,y
        iny
        sty KI
        cpy #12
        bcc .out
        lda #CB_CLEAR
        sta KPH
.out    rts

; CbClear: clear a column of the picture. After the last, everything is drawn again.
        SUBROUTINE
CbClear dec KI
        ldx KI
        jsr ClearCol
        lda KI
        bne .out
        sta KPH
        sta KCOL
        sta KBX
        sta KBY
        lda #$0F
        sta KDL
        lda KSTAT               ; the two fixed lines that were cleared, or all four the first time
        cmp #4
        bcs .out
        lda #4
        sta KSTAT
.out    rts

; ================================================================ the picture
; CbStatic: half of a fixed line of text.
        SUBROUTINE
CbStatic
        dec KSTAT
        ldx KSTAT
        lda CbStatRow,x
        sta trow
        lda CbHalfCol,x
        sta tcol
        lda CbStatLo,x
        sta tptr
        lda CbStatHi,x
        sta tptr+1
        lda #12
        sta tlen
        jmp DrawStr

CbHalfCol .byte 0, 12, 0, 12, 0, 12, 0, 12
CbStatLo  .byte <CbStat, <(CbStat+12), <(CbStat+24), <(CbStat+36), <(CbStat+48), <(CbStat+60), <(CbStat+72), <(CbStat+84)
CbStatHi  .byte >CbStat, >(CbStat+12), >(CbStat+24), >(CbStat+36), >(CbStat+48), >(CbStat+60), >(CbStat+72), >(CbStat+84)

; CbPair: two characters of the first row that is waiting.
        SUBROUTINE
CbPair  lda #0
        sta tptr+1
        lda KDL
        lsr
        bcs .sent
        lsr
        bcs .top
        lsr
        bcs .real
        lda #CB_ROW_N           ; the count of scrambles: four characters at once
        sta trow
        lda #20
        sta tcol
        lda #KN
        sta tptr
        lda #4
        sta tlen
        lda #0
        sta KDL
        jmp DrawStr
.sent   lda KCOL                ; what was sent: the message's letters, each swapped for its own
        asl
        tay
        jsr CbSend
        sta KCH
        iny
        jsr CbSend
        sta KCH+1
        lda #CB_ROW_SENT
        ldx #$FE
        bne .put
.top    ldy KCOL                ; the commonest letters sent, each over its bar
        lda KTOP,y
        clc
        adc #"A"
        sta KCH
        lda #CB_ROW_TOP
        ldx #$FD
        bne .sp
.real   ldy KCOL                ; and what each stood for: the letter the alphabet swaps for it
        lda KTOP,y
        ldx #25
.f      cmp KKEY,x
        beq .got
        dex
        bpl .f
.got    txa
        clc
        adc #"A"
        sta KCH
        lda #CB_ROW_REAL
        ldx #$FB
.sp     ldy #" "
        sty KCH+1
.put    sta trow
        stx KT0                 ; the row's bit, to take away when the row is done
        lda KCOL
        asl
        sta tcol
        lda #KCH
        sta tptr
        lda #2
        sta tlen
        inc KCOL
        lda KCOL
        cmp #12
        bcc .more
        lda #0
        sta KCOL
        lda KDL
        and KT0
        sta KDL
.more   jmp DrawStr

; CbSend: character Y of the message, as it is sent. Keeps Y.
        SUBROUTINE
CbSend  lda CbText,y
        sec
        sbc #"A"
        cmp #26
        bcs .asis
        tax
        lda KKEY,x
        clc
        adc #"A"
        rts
.asis   lda CbText,y
        rts

; CbBarRow: one row of six dots of the bar being drawn, from the bottom.
        SUBROUTINE
CbBarRow
        ldx KBX
        ldy KTOP,x
        lda KCNT,y
        and #$7F
        cmp #CB_BAR_MAX+1
        bcc .h
        lda #CB_BAR_MAX
.h      cmp KBY
        beq .next
        bcc .next
        lda KBX
        asl
        asl
        asl
        sta KT0                 ; the dot before the bar's first
        lda #6
        sta KT1
.d      inc KT0
        lda #CB_BAR_BASE
        sec
        sbc KBY
        tay
        ldx KT0
        jsr Plot
        dec KT1
        bne .d
        inc KBY
        rts
.next   lda #0
        sta KBY
        inc KBX
        rts
