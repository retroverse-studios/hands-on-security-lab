; Help pages, in the data slice. The kit's HelpStep draws them. A page is
; seven picture rows (where each line goes), then seven lines of 24 characters.
HelpLo  .byte <HelpDid
HelpHi  .byte >HelpDid

HelpDid
        .byte 0, 16, 24, 32, 48, 56, 64
        .byte "    DEFENCE IN DEPTH    "
        .byte "EVERY WALL HAS GAPS. YOU"
        .byte "CANNOT STOP AN ATTACKER."
        .byte "YOU CAN SLOW THEM DOWN. "
        .byte "STICK DOWN: PICK A GAP. "
        .byte "FIRE: PLUG IT, OR UNPLUG"
        .byte "FIRE UP TOP: THE ATTACK."
