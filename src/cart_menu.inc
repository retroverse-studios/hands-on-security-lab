; The menu's title (24 characters) and its rooms (22 characters each).
; NITEMS, in main.asm, says how many rooms. The menu shows four to a page.
MenuTitle .byte " HANDS-ON SECURITY LAB  "
ItemLo  .byte <I0, <I1, <I2
ItemHi  .byte >I0, >I1, >I2
MenuRoom .byte ROOM_DID, ROOM_CT, ROOM_RO
I0      .byte "DEFENCE IN DEPTH      "
I1      .byte "CRACK TIME            "
I2      .byte "RULE ORDER            "
