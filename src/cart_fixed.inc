; This cartridge's own routines for the fixed slice.
; Put here only what must run while cartridge RAM or another slice is in the
; window. The fixed slice is 2K for everything, so it is the scarcest space.

; DataStr: the kit's DrawStr, for characters kept in the data slice. A
; room's text is most of its size, and a room's slice is 2K. Set tptr,
; tlen, tcol and trow as for DrawStr. As the kit's HelpStep does it: the
; text routine puts curslice back after each pair of characters, so
; curslice is the data slice until the string is drawn.
        SUBROUTINE
DataStr lda curslice
        pha
        lda #SL_DATA
        sta curslice
        sta $3F
        jsr DrawStr
        pla
        sta curslice
        sta $3F
        rts

; DidFar: call routine X of Defence in Depth's rules, which are in a slice
; of their own (rooms/did_rules.inc), and come back to the room's slice.
        SUBROUTINE
DidFar  lda #SL_DID2
        sta curslice
        sta $3F
        jsr DidRules
        lda #SL_DID
        sta curslice
        sta $3F
        rts
