; Help pages, in the data slice. The kit's HelpStep draws them. A page is
; seven picture rows (where each line goes), then seven lines of 24 characters.
HelpLo  .byte <HelpDid
HelpHi  .byte >HelpDid

HelpDid
        .byte 0, 16, 24, 32, 48, 56, 72
        .byte "    DEFENCE IN DEPTH    "
        .byte "EVERY LAYER HAS HOLES   "
        .byte "PLUG THEM SO THEY NEVER "
        .byte "LINE UP                 "
        .byte "YOU CANNOT STOP THEM    "
        .byte "YOU CAN SLOW THEM DOWN  "
        .byte "FIRE TO START           "
