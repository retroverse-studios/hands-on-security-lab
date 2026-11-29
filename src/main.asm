; Hands-on Security Lab for the Atari 2600.
; A 128K 3E cartridge built on the lab kit (kit/, from atari-lab-kit):
; kit_defs.inc and kit_fixed.inc are the framework, and kit/KIT.md its manual.
; This file is the cartridge: its slices, its rooms and their variables.
;
; Build: make (see the Makefile).

        processor 6502

SLICES          = 64            ; 128K. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; the menu, room 0
SL_SQUARES      = 1             ; the multiply's tables: the kit needs this slice
SL_DATA         = 2             ; help pages: the kit reads them from this slice
SL_DID          = 3             ; Defence in Depth: what the kit calls, and its kernel
SL_DID2         = 4             ; and its rules

        include "kit_defs.inc"

NITEMS          = 1             ; rooms on the menu, 1 to 4
ROOM_DID        = 1             ; room numbers: the order of the tables in cart_rooms.inc
ROOM_DIDGAME    = 2             ; Defence in Depth is two rooms: its help page, then the game
HELP_DID        = 0             ; help page numbers: the order in help.inc

; Each room's variables, laid over one another from ROOMZP. Only one room
; runs at a time. Each block must end by $F4, to leave the stack 12 bytes.
        org ROOMZP
        include "kit_menu_zp.inc"
MENUZP_END
        org ROOMZP
        include "rooms/did_zp.inc"
DIDZP_END
        ECHO "zero page: shared $80 to", ROOMZP-1, "- menu to", MENUZP_END-1, "- Defence in Depth to", DIDZP_END-1
        IF MENUZP_END > $F4 || DIDZP_END > $F4
            ECHO "a room's variables leave under 12 bytes for the stack"
            ERR
        ENDIF
ZPEND   = DIDZP_END             ; the deepest block, for the tests' stack check

        seg code

        org SL_MENU * $800
        rorg $F000
        include "kit_menu.inc"

        org SL_SQUARES * $800
        rorg $F000
        include "squares.inc"   ; 2K exactly

        org SL_DATA * $800
        rorg $F000
        include "help.inc"
        include "did_text.inc"  ; Defence in Depth's lines of text, from tools/make_did.py
        ECHO "slice 2, data:", [$F800 - *]d, "bytes free"

        org SL_DID * $800
        rorg $F000
        include "rooms/did.inc"
        ECHO "slice 3, Defence in Depth:", [$F800 - *]d, "bytes free"

        org SL_DID2 * $800
        rorg $F000
        include "rooms/did_rules.inc"
        ECHO "slice 4, its rules:", [$F800 - *]d, "bytes free"

; The empty slices, up to the fixed one.
        org 5 * $800
        rorg $F000
        ds (SLICES - 6) * $800, $FF

        include "kit_fixed.inc"
