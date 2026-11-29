# Hands-on Security Lab. `make` builds the cartridge; `make test` runs every
# check that needs no person; `make release` copies the ROM to downloads/ for
# the web player. The framework is the lab kit, copied into kit/: see kit/KIT.md.

NAME     := hands-on-security-lab
KIT      := kit
ROM      := build/$(NAME).bin
GEN      := build/gen
DASM_INC := $(shell dirname $$(dirname $$(readlink -f $$(which dasm))))/machines/atari2600
PY       := python3
SRC      := $(wildcard src/*.asm src/*.inc src/rooms/*.inc $(KIT)/src/*.inc)
TABLES   := $(GEN)/font.inc $(GEN)/dither.inc $(GEN)/squares.inc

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

# The ROM must be exactly 128K: 64 slices of 2K.
$(ROM): $(SRC) $(TABLES)
	dasm src/main.asm -Isrc -I$(KIT)/src -I$(GEN) -I$(DASM_INC) -f3 -v0 -o$@ -lbuild/$(NAME).lst -sbuild/$(NAME).sym
	@size=$$(wc -c < $@); if [ $$size -ne 131072 ]; then echo "FAIL: ROM is $$size bytes, not 131072"; exit 1; fi

# Every check. The first is that kit/ is as it was copied.
test: $(ROM)
	$(PY) $(KIT)/tools/vendor.py --check .
	$(PY) tests/test_scaffold.py

release: $(ROM)
	@mkdir -p downloads
	cp $(ROM) downloads/$(NAME).bin

# Frame by frame in the 6507 model, with the longest time of each watched routine:
#   make run ARGS="--frames 300 fire@60 fire@120"
WATCH := MenuLine@0,DidWork@3,DrawStr,HelpStep,Plot,ClearCol,SetCursor
run: $(ROM)
	$(PY) $(KIT)/tools/run_rom.py $(ROM) build/$(NAME).sym --watch $(WATCH) $(ARGS)

.PHONY: all test release run
