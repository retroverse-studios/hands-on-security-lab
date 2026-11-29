; Defence in Depth: the scaffold. A help page, then one line of text.
; The game is still to be written: docs/rooms/defence-in-depth.md is its
; design, and docs/HANDOVER.md says where to start.
;
; Every global label of this room starts with Did: all rooms share one set
; of names.

; Called once when the room is entered. The picture is already clear.
        SUBROUTINE
DidInit lda #0
        sta DST
        sta DDIRTY
        rts

; Called twice a frame. A = 0 the first time: read the controls then.
; Work only in units, each started only if the timer has room for it.
        SUBROUTINE
DidWork ldx DST
        bne .room
        cmp #0                  ; the help page
        bne .help
        lda btnNew
        bpl .help
        lda #1                  ; fire: into the room
        sta DST
        lda #2
        sta DDIRTY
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
.room   lda DDIRTY              ; the room, so far: one line on the status line
        beq .out
        TIME_LEFT TEXT_TICKS
        bcc .out
        dec DDIRTY
        lda #ST_ROW
        sta trow
        lda DDIRTY
        beq .right
        lda #0
        sta tcol
        STR DidSLeft, 12
        rts
.right  lda #12
        sta tcol
        STR DidSRight, 12
.out    rts

DidSLeft  .byte "THE GAME IS "
DidSRight .byte "NOT BUILT   "
