.PHONY: all abs rom verify diff digests clean test wrapper lint format typecheck ci lock doctor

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
TOOLCHAIN_LOCK := /opt/toolchain/toolchain.lock
WRAPPER_TESTS := tests
KCOV_DIR := /tmp/kcov
SHELL_SCRIPTS := t2k docker/fetch-pinned.sh tests/stubs/docker tests/stubs/colima tests/t2k.bats tests/fetch-pinned.bats
WORKFLOWS := .github/workflows/build.yml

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

digests:
	$(T2KBUILD) digests $(ROM)
	$(T2KBUILD) digests $(ABS)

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

wrapper:
	rm -rf $(KCOV_DIR)
	kcov --include-pattern=/t2k,/fetch-pinned.sh $(KCOV_DIR) bats $(WRAPPER_TESTS)
	$(T2KBUILD) kcov-gate $(KCOV_DIR)/bats/coverage.json

lint:
	cd $(TOOLS) && ruff check . && ruff format --check .
	shellcheck $(SHELL_SCRIPTS)
	yamllint --strict .yamllint.yaml $(WORKFLOWS)
	actionlint $(WORKFLOWS)

format:
	cd $(TOOLS) && ruff format .

typecheck:
	cd $(TOOLS) && mypy

ci: lint typecheck test wrapper rom digests

lock:
	cd $(TOOLS) && uv lock

clean:
	rm -rf $(BIN) $(BUILD)

doctor:
	@printf 'rmac      %s, pinned %s\n' "$$($(RMAC) 2>&1 | grep -m1 '^V')" "$$(awk '$$1 == "rmac" { print $$3 }' $(TOOLCHAIN_LOCK))"
	@printf 'rln       %s, pinned %s\n' "$$($(RLN) 2>&1 | grep -m1 '^V')" "$$(awk '$$1 == "rln" { print $$3 }' $(TOOLCHAIN_LOCK))"
	@printf 'python    %s\n' "$$($(PYTHON) --version)"
