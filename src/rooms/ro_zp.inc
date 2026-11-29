; Rule Order's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/ro_model.py keeps the same things under the names in brackets.
RST     ds 1                    ; 0 the help page, 1 the room
RHELP   ds 1                    ; help half lines drawn
RCLR    ds 1                    ; columns of the picture still to clear
RDL     ds 2                    ; lines of text waiting to be drawn, a bit each: lines 0-7, then 8-12
RSTEP   ds 1                    ; drawing a line: 0 none, 1 its left half is next, 2 its right
RLINE   ds 1                    ; the line being drawn
RORD    ds 6                    ; [order] the rule in each place, top first
RSEL    ds 1                    ; [sel] the place the marker is on
RCARRY  ds 1                    ; [carry] $80 while fire is held: the rule moves with the marker
RGOT    ds 5                    ; what each kind of traffic gets: 0 accept, 1 drop, 2 reject
RUSED   ds 1                    ; a bit for each rule some traffic reached
RRIGHT  ds 1                    ; kinds of traffic that get what they should
RUNUSED ds 1                    ; rules never reached
RTF     ds 1                    ; [tf] the traffic whose packet is being shown
RTI     ds 1                    ; [ti] the place it has reached
RTT     ds 1                    ; [tt] frames until it moves
RHIT    ds 1                    ; [hit] not 0: the rule at that place matches it
RBUF    ds 24                   ; a line of text, built here before it is drawn
RT0     ds 1                    ; scratch
RT1     ds 1
