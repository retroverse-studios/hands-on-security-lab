; Rule Order. Six firewall rules in a list and five kinds of traffic. The
; firewall reads its rules from the top and stops at the first that matches,
; so a rule's place decides what it does. docs/rooms/rule-order.md is the
; spec, and sims/ro_model.py the answer key the test compares this with.
;
; One room in the kit's picture, all of it text: thirteen lines, six rows
; apart. A help page first (RST 0), then the room. The packet is the kit's
; cursor. Every global label starts with Ro: all rooms share one set of names.

        include "ro_tab.inc"

; ================================================================ start and work
        SUBROUTINE
RoInit  lda #0
        sta RST
        sta RHELP
        rts

        SUBROUTINE
RoWork  ldx RST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta RST
        jmp RoFresh
.help   lda RHELP               ; a help page is 14 half lines
        cmp #14
        bcs .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        lda RHELP
        ldx #HELP_RO
        jsr HelpStep
        inc RHELP
        jmp .help
.room   cmp #0
        bne .units
        jsr RoInput
.units  lda RCLR                ; clearing first, a column a unit
        beq .text
        TIME_LEFT 16
        bcc .out
        dec RCLR
        ldx RCLR
        jsr ClearCol
        jmp .units
.text   lda RSTEP               ; then the text: a line is built, then drawn a half at a time
        bne .half
        lda RDL
        ora RDL+1
        beq .out
        TIME_LEFT 14
        bcc .out
        jsr RoBuild
        jmp .text
.half   TIME_LEFT TEXT_TICKS+2
        bcc .out
        jsr RoHalf
        jmp .text
.out    rts

; RoFresh: the starting order, and everything drawn again.
        SUBROUTINE
RoFresh ldx #5
.o      lda RoStart,x
        sta RORD,x
        dex
        bpl .o
        lda #0
        sta RSEL
        sta RCARRY
        sta RTF
        sta RSTEP
        lda #12
        sta RCLR
        lda #$FF
        sta RDL
        lda #$1F
        sta RDL+1
        jsr RoEval
; RoRestart: the packet goes back to the top of the list.
RoRestart
        lda #0
        sta RTI
; RoArrive: the packet is at place RTI. Does that rule match it? It stays
; longer where it is stopped. The kit's cursor is the packet.
RoArrive
        ldx RTI
        ldy RORD,x
        ldx RTF
        lda RoMatch,y
        and RoBit,x
        sta RHIT
        beq .pass
        lda #RO_REST
        bne .t
.pass   lda #RO_STEP
.t      sta RTT
        ldx RTI
        lda RoRow,x
        clc
        adc #RO_BALL_DY
        tay
        lda #RO_BALL_X
        jmp SetCursor

RoBit   .byte 1, 2, 4, 8, 16, 32, 64, 128

; ================================================================ the controls
; RESET first. Then fire, which is held to carry a rule. Then up, then down:
; the marker moves, and the rule with it if it is carried. Then the packet's clock.
        SUBROUTINE
RoInput lda btnNew
        and #$01
        beq .nr
        jsr RoFresh
        jmp .clock
.nr     lda btn
        and #$80
        cmp RCARRY
        beq .stick
        sta RCARRY
        ldx RSEL
        jsr RoMark
.stick  lda joyNew
        and #$30
        beq .clock
        and #$10
        beq .down
        ldx RSEL                ; up
        beq .clock
        dex
        stx RT0                 ; RT0: the upper place of the two. RT1: where the marker goes
        stx RT1
        jmp .go
.down   ldx RSEL
        cpx #5
        bcs .clock
        stx RT0
        inx
        stx RT1
.go     bit RCARRY
        bpl .walk
        ldx RT0                 ; carried: the two rules change places
        lda RORD,x
        ldy RORD+1,x
        sty RORD,x
        sta RORD+1,x
        lda RT1
        sta RSEL
        jsr RoEval
        lda #$BF                ; every line but the heading
        sta RDL
        lda #$1F
        sta RDL+1
        jsr RoRestart
        jmp .clock
.walk   ldx RSEL
        jsr RoMark
        ldx RT1
        stx RSEL
        jsr RoMark
.clock  dec RTT
        bne .out
        lda RHIT
        beq .on
        lda RTF                 ; stopped: the next kind of traffic, from the top
        clc
        adc #RO_L_FLOW
        tax
        jsr RoMark
        ldx RTF
        inx
        cpx #5
        bcc .w
        ldx #0
.w      stx RTF
        txa
        clc
        adc #RO_L_FLOW
        tax
        jsr RoMark
        jmp RoRestart
.on     inc RTI
        jmp RoArrive
.out    rts

; RoMark: line X wants drawing.
        SUBROUTINE
RoMark  cpx #8
        bcs .hi
        lda RDL
        ora RoBit,x
        sta RDL
        rts
.hi     lda RDL+1
        ora RoBit-8,x
        sta RDL+1
        rts

; RoEval: what each kind of traffic gets, from the order: the first rule
; that matches it. Which rules were reached, and how many kinds are right.
        SUBROUTINE
RoEval  lda #0
        sta RUSED
        sta RRIGHT
        ldx #4
.f      ldy #0
.r      sty RT0
        lda RORD,y
        tay
        lda RoMatch,y
        and RoBit,x
        bne .hit
        ldy RT0
        iny
        cpy #6
        bne .r                  ; it never runs off the end: ANYTHING matches everything
.hit    lda RUSED
        ora RoBit,y
        sta RUSED
        lda RoVerb,y
        sta RGOT,x
        cmp RoShould,x
        bne .wrong
        inc RRIGHT
.wrong  dex
        bpl .f
        ldx #6                  ; rules never reached: six, less the bits set
        lda RUSED
.c      lsr
        bcc .z
        dex
.z      cmp #0
        bne .c
        stx RUNUSED
        rts

; ================================================================ the text
; RoBuild: take the first line that is waiting, and build its 24 characters in RBUF.
        SUBROUTINE
RoBuild ldx #0
        lda RDL
        bne .scan
        ldx #8
        lda RDL+1
.scan   lsr
        bcs .found
        inx
        bne .scan
.found  stx RLINE
        cpx #8
        bcs .hi
        lda RoBit,x
        eor RDL
        sta RDL
        jmp .b
.hi     lda RoBit-8,x
        eor RDL+1
        sta RDL+1
.b      lda #1
        sta RSTEP
        cpx #RO_L_HEAD
        bcc .rule
        beq .head
        cpx #RO_L_SCORE
        beq .score
        txa                     ; a kind of traffic: its name, what it gets, what it should, the marks
        sec
        sbc #RO_L_FLOW
        sta RT1
        tay
        ldx RoFlowAt,y
        ldy #0
.cf     lda RoFlow,x
        sta RBUF,y
        inx
        iny
        cpy #7
        bne .cf
        lda #" "
        sta RBUF+7
        sta RBUF+14
        sta RBUF+15
        ldy RT1
        lda RGOT,y
        ldx #8
        jsr RoPutVerb
        ldy RT1
        lda RoShould,y
        ldx #16
        jsr RoPutVerb
        ldy RT1
        ldx #" "
        cpy RTF
        bne .p
        ldx #"<"                ; the packet being shown is this one
.p      stx RBUF+22
        ldx #" "
        lda RGOT,y
        cmp RoShould,y
        beq .q
        ldx #"X"
.q      stx RBUF+23
        rts
.head   ldx #23
.ch     lda RoHead,x
        sta RBUF,x
        dex
        bpl .ch
        rts
.score  ldx #23
.cs     lda RoScore,x
        sta RBUF,x
        dex
        bpl .cs
        lda RRIGHT
        ora #"0"
        sta RBUF+7
        lda RUNUSED
        ora #"0"
        sta RBUF+23
        rts
.rule   lda #" "                ; a rule: the marker, its number, its name, what it does
        sta RBUF
        sta RBUF+3
        sta RBUF+17
        ldy #" "
        cpx RSEL
        bne .m
        ldy #">"
        bit RCARRY
        bpl .m
        ldy #"*"
.m      sty RBUF+1
        ldy RORD,x
        lda RUSED
        and RoBit,y
        bne .num
        lda #"-"                ; never reached
        bne .n
.num    txa
        clc
        adc #"1"
.n      sta RBUF+2
        ldx RoNameAt,y
        ldy #0
.cn     lda RoName,x
        sta RBUF+4,y
        inx
        iny
        cpy #13
        bne .cn
        ldy RLINE
        ldx RORD,y
        lda RoVerb,x
        ldx #18
; RoPutVerb: the six characters of verb A, to RBUF from X.
RoPutVerb
        asl
        sta RT0
        asl
        adc RT0
        tay
        lda #6
        sta RT0
.v      lda RoVerbTx,y
        sta RBUF,x
        iny
        inx
        dec RT0
        bne .v
        rts

; RoHalf: draw half of the line in RBUF.
        SUBROUTINE
RoHalf  ldx RLINE
        lda RoRow,x
        sta trow
        lda #0
        sta tptr+1
        ldx RSTEP
        cpx #2
        beq .right
        inc RSTEP
        sta tcol
        lda #RBUF
        bne .draw
.right  sta RSTEP               ; the line is done
        lda #12
        sta tcol
        lda #RBUF+12
.draw   sta tptr
        lda #12
        sta tlen
        jmp DrawStr
