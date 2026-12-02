.PHONY: all abs rom verify diff clean test lint format typecheck ci lock

RMAC ?= rmac
RLN ?= rln
PYTHON ?= python

BUILD := build
BIN := src/bin
ABS := $(BUILD)/t2000.abs
ROM := $(BUILD)/t2k.rom
ROM_HEADER := src/incbin/romheader.bin
MANIFEST := artifacts.manifest.json
REFERENCE := orig/t2k.jag
TOOLS := tools

export PYTHONPATH := $(CURDIR)/$(TOOLS)/src
T2KBUILD := $(PYTHON) -m t2kbuild
VERIFY := $(T2KBUILD) verify --manifest $(MANIFEST) --artifact

GPU := donky camel antelope goat llama horse ox stoat xcamel
GPU_OBJS := $(GPU:%=$(BIN)/%.o)

all: rom

abs: clean
	$(MAKE) $(ABS)
	$(VERIFY) linked $(ABS)

rom: clean
	$(MAKE) $(ROM)
	$(MAKE) verify

verify:
	$(VERIFY) cartridge --reference $(REFERENCE) $(ROM)

diff:
	$(T2KBUILD) diff --manifest $(MANIFEST) --artifact cartridge --reference $(REFERENCE) $(ROM)

$(BIN) $(BUILD):
	mkdir -p $@

$(BIN)/%.o: src/gpu/%.gas | $(BIN)
	$(RMAC) -fr -mtom -isrc $< -o $@

$(BIN)/yak.cof: src/yak.s | $(BIN)
	$(RMAC) -fb -isrc $< -o $@

$(BIN)/yakgpu.cof: src/yakgpu.s $(GPU_OBJS) | $(BIN)
	$(RMAC) -fb -isrc $< -o $@

$(BIN)/vidinit.cof: src/vidinit.s | $(BIN)
	$(RMAC) -fb -isrc $< -o $@

$(BIN)/images_sounds.o: src/images_sounds.s | $(BIN)
	$(RMAC) -fb -isrc $< -o $@

$(ABS): $(BIN)/yak.cof $(BIN)/vidinit.cof $(BIN)/yakgpu.cof $(BIN)/images_sounds.o | $(BUILD)
	$(RLN) -z -e -a 802000 4000 efa8 $^ -o $@

$(ROM): $(ABS) $(ROM_HEADER)
	$(T2KBUILD) cartridge --header $(ROM_HEADER) --linked $(ABS) --output $@

test:
	cd $(TOOLS) && $(PYTHON) -m pytest

lint:
	cd $(TOOLS) && ruff check . && ruff format --check .

format:
	cd $(TOOLS) && ruff format .

typecheck:
	cd $(TOOLS) && mypy

ci: lint typecheck test rom

lock:
	cd $(TOOLS) && uv lock

clean:
	rm -rf $(BIN) $(BUILD)
