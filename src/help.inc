; Help pages, in the data slice. The kit's HelpStep draws them. A page is
; seven picture rows (where each line goes), then seven lines of 24 characters.
HelpLo  .byte <HelpDid, <HelpCt, <HelpRo, <HelpDd, <HelpCb
HelpHi  .byte >HelpDid, >HelpCt, >HelpRo, >HelpDd, >HelpCb

HelpDid
        .byte 0, 16, 24, 32, 48, 56, 64
        .byte "    DEFENCE IN DEPTH    "
        .byte "EVERY WALL HAS GAPS. YOU"
        .byte "CANNOT STOP AN ATTACKER."
        .byte "YOU CAN SLOW THEM DOWN. "
        .byte "STICK DOWN: PICK A GAP. "
        .byte "FIRE: PLUG IT, OR UNPLUG"
        .byte "FIRE UP TOP: THE ATTACK."

HelpCt
        .byte 0, 16, 24, 32, 48, 56, 64
        .byte "       CRACK TIME       "
        .byte "PICK A WORD, AND HOW THE"
        .byte "SITE KEEPS IT. THEN THIS"
        .byte "CONSOLE GUESSES IT.     "
        .byte "LEFT, RIGHT: A LETTER.  "
        .byte "UP, DOWN: CHANGE IT.    "
        .byte "FIRE: START THE ATTACK. "

HelpRo
        .byte 0, 16, 24, 32, 48, 56, 64
        .byte "       RULE ORDER       "
        .byte "A FIREWALL READS ITS    "
        .byte "RULES FROM THE TOP, AND "
        .byte "STOPS AT THE FIRST MATCH"
        .byte "UP, DOWN: PICK A RULE.  "
        .byte "HOLD FIRE AND PUSH UP OR"
        .byte "DOWN: MOVE THAT RULE.   "

HelpDd
        .byte 0, 16, 24, 32, 48, 56, 64
        .byte "     DETECTION DIAL     "
        .byte "10,000 EVENTS TODAY.    "
        .byte "THREE ARE AN ATTACK.    "
        .byte "WHICH WILL YOU READ?    "
        .byte "LEFT, RIGHT: THE SCORE. "
        .byte "UP, DOWN: THE DETECTOR. "
        .byte "FIRE: THREE TO TRY.     "

HelpCb
        .byte 0, 16, 24, 32, 48, 56, 64
        .byte "   THE CIPHER BUREAU    "
        .byte "EVERY LETTER IS SWAPPED "
        .byte "FOR ANOTHER. THERE ARE  "
        .byte "403 SEPTILLION WAYS.    "
        .byte "FIRE: SCRAMBLE IT AGAIN."
        .byte "WATCH THE BARS. THEY ARE"
        .byte "THE LETTERS, COUNTED.   "
