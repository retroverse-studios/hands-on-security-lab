; Crack Time. You choose a word and how the site keeps it; then this console
; is the attacker. It tries A, B, ... Z, AA, AB, ... hashing each guess with
; FNV-1a and comparing it with what the site kept. docs/rooms/crack-time.md
; is the spec, and sims/ct_model.py the answer key the test compares this with.
;
; One room in the kit's picture: a help page first (CST 0), then the room.
; Every global label starts with Ct: all rooms share one set of names.

CT_READY  = 1                   ; CST
CT_PREP   = 2
CT_RUN    = 3
CT_FOUND  = 4
CT_PAUSED = 5
CT_NSTAT  = 12                  ; lines of fixed text: pieces 0 to 11
CT_L0     = $01                 ; CDIRTY: what the site keeps
CT_L1     = $02                 ; the guess
CT_L2     = $04                 ; guesses tried
CT_L3     = $08                 ; guesses a second
CT_L4     = $10                 ; seconds
CT_L56    = $60                 ; the status line's two halves
CT_L7     = $80                 ; the word
CT_BAR_Y  = 52                  ; the bar: four rows from here
CT_POST_Y = 50                  ; the post at its far end, the worst case: eight rows from here
CT_CUR_Y  = 78                  ; the cursor's row, under the knob line

        include "ct_tab.inc"

; ================================================================ start and work
        SUBROUTINE
CtInit  lda #0
        sta CST
        sta CHELP
        rts

        SUBROUTINE
CtWork  ldx CST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        jmp CtEnter             ; fire: into the room
.help   lda CHELP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda CHELP
        ldx #HELP_CT
        jsr HelpStep
        inc CHELP
        jmp .help
.out    rts
.room   cmp #0
        bne .units
        jsr CtInput
        jsr CtClock
.units  lda CCLR                ; clearing first, a column a unit
        beq .stat
        TIME_LEFT 16
        bcc .out
        dec CCLR
        ldx CCLR
        jsr ClearCol
        jmp .units
.stat   lda CHELP               ; then the fixed text, a piece a unit
        beq .live
        TIME_LEFT TEXT_TICKS+2
        bcc .out
        dec CHELP
        ldx CHELP
        jsr CtPiece
        jmp .stat
.live   lda CDIRTY              ; then the text that changes
        ora CDIRTY+1
        beq .bar
        TIME_LEFT TEXT_TICKS+2
        bcc .out
        jsr CtLive
        jmp .live
.bar    lda CPOST               ; then the bar's post, a dot a unit
        beq .bar2
        TIME_LEFT 5
        bcc .out
        dec CPOST
        lda CPOST
        clc
        adc #CT_POST_Y
        tay
        ldx #95
        jsr Plot
        jmp .bar
.bar2   lda CBARQ               ; and the bar
        beq .hash
        TIME_LEFT 9
        bcc .out3
        jsr CtBar
        jmp .bar2
.hash   lda CST                 ; and with what time is left, the search
        cmp #CT_PREP
        beq .go
        cmp #CT_RUN
        bne .out3
.go     ldx CGLEN
        ldy CRND
        dey
        beq .last               ; the last time round the word has the end of the guess to do too
        txa
        clc
        adc #6
        tax
.last   lda INTIM
        bpl .t
        lda #0
.t      cmp CtNeed,x
        bcc .out3
        jsr CtPass
        jmp .live
.out3   rts

; Timer ticks one pass over a guess of 0 to 5 letters needs: 314 cycles a
; letter, and 2 ticks over. First with the end of a guess, 461 cycles at
; most, then without.
CtNeed  .byte 0, 15, 19, 24, 29, 34
        .byte 0, 8, 13, 18, 23, 28

; CtEnter: from the help page. The word the room starts with, then a fresh room.
        SUBROUTINE
CtEnter ldx #5
.w      lda CtWord0,x
        sta CWORD,x
        dex
        bpl .w
        lda #1
        sta CSTORE
        lda #0
        sta CKNOB
; CtFresh: nothing searched. The word, the store and the knob are kept.
CtFresh lda #CT_READY
        sta CST
        lda #12
        sta CCLR
        lda #CT_NSTAT
        sta CHELP
        lda #$FE                ; every changing piece but what the site keeps
        sta CDIRTY
        lda #1
        sta CDIRTY+1
        lda #0
        sta CUSED
        sta CBARX
        sta CBARQ
        sta CFR
        lda #8
        sta CPOST
        lda #"0"
        ldx #7
.c      sta CCNT,x
        dex
        bpl .c
        ldx #11                 ; CRATE, CSHOW and CSEC lie together
.r      sta CRATE,x
        dex
        bpl .r
        lda #" "
        ldx #5
.g      sta CGUESS,x
        dex
        bpl .g
        jsr CtLen
CtCursor
        ldx CKNOB
        lda CtKnobX,x
        ldy #CT_CUR_Y
        jmp SetCursor

CtWord0 .byte "CAT-- "
CtKnobX .byte 24, 28, 32, 36, 40, 86    ; the dot column under each knob

; CtLen: CWLEN from the word: the letters before the first "-".
        SUBROUTINE
CtLen   ldx #0
.l      lda CWORD,x
        cmp #"-"
        beq .end
        inx
        cpx #5
        bne .l
.end    stx CWLEN
        rts

; ================================================================ the controls
        SUBROUTINE
CtInput lda btnNew
        bpl .nofire
        lda CST
        cmp #CT_PREP
        beq .out
        cmp #CT_RUN
        bne .notrun
        lda #CT_PAUSED          ; fire while searching: pause, and show where it stands
        sta CST
        lda CDIRTY
        ora #CT_L1|CT_L2
        sta CDIRTY
.out    rts
.notrun cmp #CT_FOUND
        bne .start
        jmp CtFresh
.start  ldx #1
        stx CUSED
        ldx CSTORE
        bne .hashed
        jsr CtLoadWord          ; kept as plain text: nothing to crack
        ldx #5
.pl     lda CGUESS,x
        sta CHEX,x
        dex
        bpl .pl
        lda #" "
        sta CHEX+6
        sta CHEX+7
        lda #CT_FOUND
        sta CST
        lda CDIRTY
        ora #CT_L0|CT_L1|CT_L56
        sta CDIRTY
        rts
.hashed cmp #CT_PAUSED
        bne .prep
        lda #CT_RUN             ; go on from where it stopped
        sta CST
        rts
.prep   lda #CT_PREP            ; first the site hashes the word, as it did when the word was set
        sta CST
        jmp CtLoadWord
.nofire lda btnNew
        and #$01                ; RESET
        beq .stick
        jmp CtFresh
.stick  lda CST
        cmp #CT_PREP
        beq .out
        cmp #CT_RUN
        beq .out
        lda joyNew
        beq .out
        asl                     ; bit 7 right, 6 left, 5 down, 4 up. Left first, as the model
        asl
        bcs .left
        lda joyNew
        bmi .right
        and #$10
        bne .up
        lda #$FF                ; down: the letter before
        bne .turn
.up     lda #1
.turn   sta t0
        ldx CKNOB
        cpx #5
        bne .letter
        lda CSTORE              ; the store: three ways round
        clc
        adc t0
        bpl .s1
        lda #2
.s1     cmp #3
        bcc .s2
        lda #0
.s2     sta CSTORE
        jmp CtChanged
.left   lda CKNOB
        beq .out2
        dec CKNOB
        jmp CtCursor
.right  lda CKNOB
        cmp #5
        bcs .out2
        inc CKNOB
        jmp CtCursor
.out2   rts
.letter lda CWORD,x             ; A to Z, and after the first letter "-" between Z and A
        cmp #"-"
        bne .az
        lda #"A"
        ldy t0
        bpl .set
        lda #"Z"
        bne .set
.az     clc
        adc t0
        cmp #"A"
        bcs .hi
        lda #"Z"                ; down from A
        bne .ends
.hi     cmp #"Z"+1
        bcc .set
        lda #"A"                ; up from Z
.ends   cpx #0
        beq .set
        lda #"-"
.set    sta CWORD,x
; CtChanged: a knob was turned. Nothing searched stays. If nothing was, only
; the knob line and the estimate change.
CtChanged
        lda CUSED
        beq .light
        jmp CtFresh
.light  jsr CtLen
        lda CDIRTY
        ora #CT_L56|CT_L7
        sta CDIRTY
        lda #1
        sta CDIRTY+1
        rts

; CtClock: once a frame. The cursor blinks while a knob can be turned. While
; searching: the second's tick, and the guess and the count shown in turn.
        SUBROUTINE
CtClock lda CST
        cmp #CT_RUN
        beq .run
        cmp #CT_PREP
        beq .hide
        lda frame
        and #$10
        beq .hide
        lda #79-CT_CUR_Y
        sta cur
        rts
.hide   lda #$FF
        sta cur
        rts
.run    lda #$FF
        sta cur
        inc CFR
        lda CFR
        cmp #60
        bcc .turns
        lda #0
        sta CFR
        ldx #3
.cp     lda CRATE,x             ; the second just gone is the speed shown
        sta CSHOW,x
        lda #"0"
        sta CRATE,x
        dex
        bpl .cp
        ldx #CSEC+3
        ldy #4
        jsr CtBump
        lda CDIRTY
        ora #CT_L3|CT_L4
        sta CDIRTY
.turns  lda frame
        and #$07
        bne .out
        lda frame
        and #$08
        beq .guess
        lda #CT_L2
        bne .mark
.guess  lda #CT_L1
.mark   ora CDIRTY
        sta CDIRTY
.out    rts

; CtBump: add one to a number kept as digits. X: where its last digit is. Y: how many digits.
        SUBROUTINE
CtBump  inc 0,x
        lda 0,x
        cmp #"9"+1
        bcc .ok
        lda #"0"
        sta 0,x
        dex
        dey
        bne CtBump
.ok     rts

; ================================================================ the text
; A piece is a row, a column, a length and where its characters are: in this
; slice, at the end of this file, or in the room's variables. Pieces 0 to 11 are fixed and are
; drawn once. The rest change, and each has a bit in CDIRTY.
CTP     = CtRec+24*CT_R_SITE
CtPRow  .byte 0, 0, 8, 8, 16, 24, 32, 32, 40, 40, KN_ROW, KN_ROW
        .byte 0, 16, 24, 32, 40, ST_ROW, ST_ROW, KN_ROW, KN_ROW
CtPCol  .byte 0, 12, 0, 12, 0, 0, 0, 12, 0, 12, 0, 12
        .byte 16, 8, 8, 8, 8, 0, 12, 6, 20
CtPLen  .byte 12, 12, 12, 12, 8, 8, 8, 12, 8, 12, 6, 8
        .byte 8, 6, 8, 4, 4, 12, 12, 6, 4
CtPLo   .byte <(CtRec+24*CT_R_SITE), <(CtRec+24*CT_R_SITE+12), <(CtRec+24*CT_R_HINT), <(CtRec+24*CT_R_HINT+12)
        .byte <(CtRec+24*CT_R_GUESS), <(CtRec+24*CT_R_GUESS+8), <(CtRec+24*CT_R_SPEED), <(CtRec+24*CT_R_SPEED+12)
        .byte <(CtRec+24*CT_R_TIME), <(CtRec+24*CT_R_TIME+12), <(CtRec+24*CT_R_KNOB), <(CtRec+24*CT_R_KNOB+12)
        .byte CHEX, CGUESS, CCNT, CSHOW, CSEC, 0, 0, CWORD, 0
CtPHi   .byte >(CtRec+24*CT_R_SITE), >(CtRec+24*CT_R_SITE+12), >(CtRec+24*CT_R_HINT), >(CtRec+24*CT_R_HINT+12)
        .byte >(CtRec+24*CT_R_GUESS), >(CtRec+24*CT_R_GUESS+8), >(CtRec+24*CT_R_SPEED), >(CtRec+24*CT_R_SPEED+12)
        .byte >(CtRec+24*CT_R_TIME), >(CtRec+24*CT_R_TIME+12), >(CtRec+24*CT_R_KNOB), >(CtRec+24*CT_R_KNOB+12)
        .byte 0, 0, 0, 0, 0, 0, 0, 0, 0

        SUBROUTINE
CtPiece lda CtPLo,x
        sta tptr
        lda CtPHi,x
        sta tptr+1
CtPut   lda CtPRow,x
        sta trow
        lda CtPCol,x
        sta tcol
        lda CtPLen,x
        sta tlen
        jmp DrawStr

; CtLive: draw the first piece that is waiting, and take its bit away.
        SUBROUTINE
CtLive  ldx #0
        lda CDIRTY
        bne .scan
        sta CDIRTY+1            ; only the store's name is left
        ldx #CT_NSTAT+8
        lda CSTORE
        asl
        asl
        clc
        adc #<CtStoreNm
        sta tptr
        lda #>CtStoreNm
        adc #0
        sta tptr+1
        jmp CtPut
.scan   lsr
        bcs .hit
        inx
        bne .scan
.hit    lda CtBit,x
        eor CDIRTY
        sta CDIRTY
        txa
        clc
        adc #CT_NSTAT
        tax
        cpx #CT_NSTAT+5
        bcc CtPiece
        cpx #CT_NSTAT+7
        bcs CtPiece
        ldy #CT_R_NONE          ; the status line: which of its lines?
        lda CSTORE
        beq .rec
        ldy #CT_R_DONE
        lda CST
        cmp #CT_FOUND
        beq .rec
        ldy CWLEN               ; the worst case for this store and this length
        lda CSTORE
        cmp #2
        bne .one
        tya
        clc
        adc #5
        tay
.one    tya
        clc
        adc #CT_R_WORST-1
        tay
.rec    lda CtRecLo,y
        sta tptr
        lda CtRecHi,y
        sta tptr+1
        cpx #CT_NSTAT+6
        bne .put
        lda tptr                ; its right half
        clc
        adc #12
        sta tptr
        bcc .put
        inc tptr+1
.put    jmp CtPut

CtBit   .byte 1, 2, 4, 8, 16, 32, 64, 128

; CtBar: one more column of the bar.
        SUBROUTINE
CtBar   dec CBARQ
        lda CBARX
        cmp #96
        bcs .full
        ldx CBARX
        ldy #CT_BAR_Y
        jsr Plot
        ldx CBARX
        ldy #CT_BAR_Y+1
        jsr Plot
        ldx CBARX
        ldy #CT_BAR_Y+2
        jsr Plot
        ldx CBARX
        ldy #CT_BAR_Y+3
        jsr Plot
        inc CBARX
.full   rts

; ================================================================ the search
; CtLoadWord: the guess is the word itself, for the site to hash it.
        SUBROUTINE
CtLoadWord
        ldx #5
.l      lda #" "
        cpx CWLEN
        bcs .sp
        lda CWORD,x
.sp     sta CGUESS,x
        dex
        bpl .l
        lda CWLEN
        sta CGLEN
; CtArm: a new hash: FNV-1a's starting value, $811C9DC5, and the rounds this store asks for.
CtArm   lda #$C5
        sta CH
        lda #$9D
        sta CH+1
        lda #$1C
        sta CH+2
        lda #$81
        sta CH+3
        ldx CSTORE
        lda CtRounds,x
        sta CRND
        rts

; CtPass: the hash once over the guess. FNV-1a: for each letter, exclusive-or
; it into the low byte, then multiply by the prime $01000193, which is
; 2^24 + 2^8 + 2^7 + 2^4 + 2 + 1, so the product is six shifted copies added.
        SUBROUTINE
CtPass  ldx #0
.let    lda CGUESS,x
        eor CH
        sta CH
        sta CO                  ; CO: the hash as it was. CT: twice it
        asl
        sta CT
        lda CH+1
        sta CO+1
        rol
        sta CT+1
        lda CH+2
        sta CO+2
        rol
        sta CT+2
        lda CH+3
        sta CO+3
        rol
        sta CT+3
        jsr CtAdd               ; 3 times
        asl CT
        rol CT+1
        rol CT+2
        rol CT+3
        asl CT
        rol CT+1
        rol CT+2
        rol CT+3
        asl CT
        rol CT+1
        rol CT+2
        rol CT+3
        jsr CtAdd               ; 19 times
        clc                     ; and 256 times
        lda CH+1
        adc CO
        sta CH+1
        lda CH+2
        adc CO+1
        sta CH+2
        lda CH+3
        adc CO+2
        clc
        adc CO                  ; and 2^24 times
        sta CH+3
        lsr CO+3                ; and 128 times: half of it, a byte up, and its lowest bit a byte down
        ror CO+2
        ror CO+1
        ror CO
        lda #0
        ror
        clc
        adc CH
        sta CH
        lda CH+1
        adc CO
        sta CH+1
        lda CH+2
        adc CO+1
        sta CH+2
        lda CH+3
        adc CO+2
        sta CH+3
        inx
        cpx CGLEN
        beq .end
        jmp .let
.end    dec CRND
        beq .done
        rts
.done   lda CST
        cmp #CT_PREP
        bne .guess
        ldx #3                  ; the site has hashed the word: that is what it keeps
.tg     lda CH,x
        sta CTGT,x
        dex
        bpl .tg
        jsr CtHex
        lda #" "
        ldx #5
.b      sta CGUESS,x
        dex
        bne .b
        lda #"A"                ; and the search starts at A
        sta CGUESS
        lda #1
        sta CGLEN
        lda #CT_RUN
        sta CST
        lda CDIRTY
        ora #CT_L0|CT_L1
        sta CDIRTY
        jsr CtBarArm
        jmp CtArm
.guess  ldx #CCNT+7             ; a guess is finished
        ldy #8
        jsr CtBump
        ldx #CRATE+3
        ldy #4
        jsr CtBump
        ldx #3
.cmp    lda CH,x
        cmp CTGT,x
        bne .miss
        dex
        bpl .cmp
        lda #CT_FOUND           ; it matches what the site keeps
        sta CST
        lda CDIRTY
        ora #CT_L1|CT_L2|CT_L56
        sta CDIRTY
        rts
.miss   lda CBARN               ; the bar: a column every so many guesses
        bne .d0
        lda CBARN+1
        bne .d1
        dec CBARN+2
.d1     dec CBARN+1
.d0     dec CBARN
        lda CBARN
        ora CBARN+1
        ora CBARN+2
        bne .next
        inc CBARQ
        jsr CtBarArm
.next   ldx CGLEN               ; the next guess: the last letter on, and carry leftwards
        dex
.inc    inc CGUESS,x
        lda CGUESS,x
        cmp #"Z"+1
        bcc .armed
        lda #"A"
        sta CGUESS,x
        dex
        bmi .all
        jmp .inc
.all    ldx CGLEN               ; every word of this length tried: one letter more
        cpx #5
        bcc .longer
        lda #CT_PAUSED          ; nothing of five letters matched. It cannot happen: the word is one of them
        sta CST
        rts
.longer lda #"A"
        sta CGUESS,x
        inc CGLEN
.armed  jmp CtArm

; CtAdd: the hash plus CT.
        SUBROUTINE
CtAdd   clc
        lda CH
        adc CT
        sta CH
        lda CH+1
        adc CT+1
        sta CH+1
        lda CH+2
        adc CT+2
        sta CH+2
        lda CH+3
        adc CT+3
        sta CH+3
        rts

; CtBarArm: guesses to the bar's next column, for a word of this length.
        SUBROUTINE
CtBarArm
        ldx CWLEN
        lda CtStepLo,x
        sta CBARN
        lda CtStepMid,x
        sta CBARN+1
        lda CtStepHi,x
        sta CBARN+2
        rts

; CtHex: what the site keeps, as eight hex digits, highest first.
        SUBROUTINE
CtHex   ldx #3
        ldy #0
.h      lda CTGT,x
        lsr
        lsr
        lsr
        lsr
        stx t0
        tax
        lda CtDigit,x
        sta CHEX,y
        iny
        ldx t0
        lda CTGT,x
        and #$0F
        tax
        lda CtDigit,x
        sta CHEX,y
        iny
        ldx t0
        dex
        bpl .h
        rts

CtDigit .byte "0123456789ABCDEF"

        include "ct_text.inc"   ; the room's lines of text, from tools/make_ct.py
