; The menu's title (24 characters) and its rooms (22 characters each).
; NITEMS, in main.asm, says how many rooms: four at most until the kit's
; menu has pages.
MenuTitle .byte " HANDS-ON SECURITY LAB  "
ItemLo  .byte <I0
ItemHi  .byte >I0
MenuRoom .byte ROOM_DID
I0      .byte "DEFENCE IN DEPTH      "
