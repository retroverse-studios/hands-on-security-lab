; Crack Time's variables. A room has 86 bytes, from ROOMZP to $F3.
; sims/ct_model.py keeps the same things under the names in brackets.
CST     ds 1                    ; [state] 0 the help page, 1 ready, 2 the site hashing the word, 3 searching, 4 found, 5 paused
CHELP   ds 1                    ; help half lines drawn. In the room: lines of fixed text still to draw
CCLR    ds 1                    ; columns of the picture still to clear
CDIRTY  ds 2                    ; changing text to draw, a bit a piece: CT_L0 to CT_L7, then the store's name
CWORD   ds 6                    ; [word] five letters, "-" for none, and a space to end on
CSTORE  ds 1                    ; [store] 0 plain text, 1 hashed, 2 hashed slowly
CKNOB   ds 1                    ; [knob] 0-4 a letter, 5 the store
CWLEN   ds 1                    ; [length] letters before the first "-", 1-5
CUSED   ds 1                    ; [used] a search has started since the room was last fresh
CTGT    ds 4                    ; what the site keeps: the word's hash, low byte first
CGUESS  ds 6                    ; the guess being hashed, spaces after it
CGLEN   ds 1                    ; and its length
CH      ds 4                    ; the hash so far, low byte first
CT      ds 4                    ; the multiply's two workings
CO      ds 4
CRND    ds 1                    ; times round the word still to go for this guess
CCNT    ds 8                    ; [count] guesses finished, as eight digits
CRATE   ds 4                    ; guesses finished in this second, as four digits
CSHOW   ds 4                    ; and in the last whole second
CSEC    ds 4                    ; seconds of searching, as four digits
CFR     ds 1                    ; frames into this second, 0-59
CBARN   ds 3                    ; guesses until the bar grows a column
CBARX   ds 1                    ; the bar's columns lit, 0-96
CBARQ   ds 1                    ; columns it is owed
CPOST   ds 1                    ; rows of the post at the bar's far end still to draw
CHEX    ds 8                    ; what the site keeps, as it is shown: eight hex digits, or the word
