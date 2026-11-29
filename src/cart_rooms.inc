; The rooms, in room-number order: the menu is always room 0.
; Slice: the 2K slice the room's code is in.
; Init:  called once when the room is entered, with a clear picture.
; Work:  called twice a frame while the picture is off, with A = 0 the first
;        time (the controls are fresh) and 1 the second.
; Kern:  0 for the kit's 96 by 80 picture, or the room's own kernel
;        (kit/KIT.md, "A kernel of your own").
; Defence in Depth is two rooms: its help page, in the kit's picture, and
; the game, which draws its own. Only the first is on the menu.
RoomSlice  .byte SL_MENU, SL_DID, SL_DID, SL_CT, SL_RO, SL_DD, SL_CB
RoomInitLo .byte <(MenuInit-1), <(DidHelpInit-1), <(DidInit-1), <(CtInit-1), <(RoInit-1), <(DdInit-1), <(CbInit-1)
RoomInitHi .byte >(MenuInit-1), >(DidHelpInit-1), >(DidInit-1), >(CtInit-1), >(RoInit-1), >(DdInit-1), >(CbInit-1)
RoomWorkLo .byte <(MenuWork-1), <(DidHelpWork-1), <(DidWork-1), <(CtWork-1), <(RoWork-1), <(DdWork-1), <(CbWork-1)
RoomWorkHi .byte >(MenuWork-1), >(DidHelpWork-1), >(DidWork-1), >(CtWork-1), >(RoWork-1), >(DdWork-1), >(CbWork-1)
RoomKernLo .byte 0, 0, <(DidKernel-1), 0, 0, 0, 0
RoomKernHi .byte 0, 0, >(DidKernel-1), 0, 0, 0, 0
