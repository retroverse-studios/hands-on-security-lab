# Hands-on Security Lab. `make` builds the cartridge; `make test` runs every
# check that needs no person; `make release` copies the ROM to downloads/ for
# the web player. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := hands-on-security-lab
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(KIT)/src/*.inc) $(GEN)/did_text.inc $(GEN)/ct_text.inc $(GEN)/ro_tab.inc $(GEN)/dd_tab.inc $(GEN)/cb_tab.inc
TABLES   := $(GEN)/font.inc $(GEN)/dither.inc $(GEN)/squares.inc $(GEN)/did_text.inc $(GEN)/ct_text.inc $(GEN)/ro_tab.inc $(GEN)/dd_tab.inc $(GEN)/cb_tab.inc

all: $(ROM)

# The kit's tables.
$(GEN)/font.inc: $(KIT)/tools/make_font.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_font.py $@
$(GEN)/dither.inc: $(KIT)/tools/make_dither.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_dither.py $@
$(GEN)/squares.inc: $(KIT)/tools/make_squares.py
	@mkdir -p $(GEN)
	$(PY) $(KIT)/tools/make_squares.py $@

# Defence in Depth's text and tables, from its model: one place for the controls.
$(GEN)/did_text.inc: tools/make_did.py sims/did_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_did.py $(GEN)/did_text.inc $(GEN)/did_tab.inc $(GEN)/did_pic.inc

# Crack Time's text and tables, from its model.
$(GEN)/ct_text.inc: tools/make_ct.py sims/ct_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_ct.py $(GEN)/ct_text.inc $(GEN)/ct_tab.inc

# Rule Order's tables, from its model.
$(GEN)/ro_tab.inc: tools/make_ro.py sims/ro_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_ro.py $(GEN)/ro_tab.inc

# Detection Dial's tables, from its model.
$(GEN)/dd_tab.inc: tools/make_dd.py sims/dd_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_dd.py $(GEN)/dd_tab.inc

# The Cipher Bureau's message and text, from its model.
$(GEN)/cb_tab.inc: tools/make_cb.py sims/cb_model.py
	@mkdir -p $(GEN)
	$(PY) tools/make_cb.py $(GEN)/cb_tab.inc

# The ROM must be exactly 128K: 64 slices of 2K.
$(ROM): $(SRC) $(TABLES)
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 131072 ]; then echo "FAIL: ROM is $$size bytes, not 131072"; exit 1; fi

# Every check. The first is that kit/ is as it was copied.
test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tests/test_scaffold.py
	$(PY) sims/did_model.py
	$(PY) tests/test_did.py
	$(PY) sims/ct_model.py
	$(PY) tests/test_ct.py
	$(PY) sims/ro_model.py
	$(PY) tests/test_ro.py
	$(PY) sims/dd_model.py
	$(PY) tests/test_dd.py
	$(PY) sims/cb_model.py
	$(PY) tests/test_cb.py

release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/$(NAME).bin

# Frame by frame in the 6507 model, with the longest time of each watched routine:
#   make run ARGS="--frames 300 fire@60 fire@120"
WATCH := MenuLine@0,DidWork@3,DidPlace@3,DidStart@4,DidInput@4,DidStep@4,DidThink@4,DidWalls@4,DidSums@4,CtPass@5,CtLive@5,CtBar@5,CtInput@5,CtClock@5,CtPiece@5,RoInput@6,RoBuild@6,RoHalf@6,RoEval@6,DdInput@7,DdBuild@7,DdHalf@7,DdCol@7,DdShade@7,DdPinDot@7,CbSwap@8,CbCount@8,CbPick@8,CbClear@8,CbStatic@8,CbPair@8,CbBarRow@8,DataStr,DrawStr,HelpStep
run: $(ROM)
	$(PY) $(KIT)/tools/run_rom.py $(ROM) build/$(NAME).sym --watch $(WATCH) $(ARGS)

.PHONY: all test release run
