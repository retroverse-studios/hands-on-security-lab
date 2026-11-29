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
SL_CT           = 5             ; Crack Time
SL_RO           = 6             ; Rule Order
SL_DD           = 7             ; Detection Dial
SL_CB           = 8             ; The Cipher Bureau

        include "kit_defs.inc"

NITEMS          = 5             ; rooms on the menu: four to a page
ROOM_DID        = 1             ; room numbers: the order of the tables in cart_rooms.inc
ROOM_DIDGAME    = 2             ; Defence in Depth is two rooms: its help page, then the game
ROOM_CT         = 3
ROOM_RO         = 4
ROOM_DD         = 5
ROOM_CB         = 6
HELP_DID        = 0             ; help page numbers: the order in help.inc
HELP_CT         = 1
HELP_RO         = 2
HELP_DD         = 3
HELP_CB         = 4

; Each room's variables, laid over one another from ROOMZP. Only one room
; runs at a time. Each block must end by $F4, to leave the stack 12 bytes.
        org ROOMZP
        include "kit_menu_zp.inc"
MENUZP_END
        org ROOMZP
        include "rooms/did_zp.inc"
DIDZP_END
        org ROOMZP
        include "rooms/ct_zp.inc"
CTZP_END
        org ROOMZP
        include "rooms/ro_zp.inc"
ROZP_END
        org ROOMZP
        include "rooms/dd_zp.inc"
DDZP_END
        org ROOMZP
        include "rooms/cb_zp.inc"
CBZP_END
        ECHO "zero page: shared $80 to", ROOMZP-1, "- menu to", MENUZP_END-1, "- Defence in Depth to", DIDZP_END-1, "- Crack Time to", CTZP_END-1, "- Rule Order to", ROZP_END-1, "- Detection Dial to", DDZP_END-1, "- the Cipher Bureau to", CBZP_END-1
        IF MENUZP_END > $F4 || DIDZP_END > $F4 || CTZP_END > $F4 || ROZP_END > $F4 || DDZP_END > $F4 || CBZP_END > $F4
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

        org SL_CT * $800
        rorg $F000
        include "rooms/ct.inc"
        ECHO "slice 5, Crack Time:", [$F800 - *]d, "bytes free"

        org SL_RO * $800
        rorg $F000
        include "rooms/ro.inc"
        ECHO "slice 6, Rule Order:", [$F800 - *]d, "bytes free"

        org SL_DD * $800
        rorg $F000
        include "rooms/dd.inc"
        ECHO "slice 7, Detection Dial:", [$F800 - *]d, "bytes free"

        org SL_CB * $800
        rorg $F000
        include "rooms/cb.inc"
        ECHO "slice 8, the Cipher Bureau:", [$F800 - *]d, "bytes free"

; The empty slices, up to the fixed one.
        org 9 * $800
        rorg $F000
        ds (SLICES - 10) * $800, $FF

        include "kit_fixed.inc"
