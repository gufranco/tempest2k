.PHONY: all abs check-abs clean cartridge dirty run

RMAC ?= rmac
RLN ?= rln

BUILD := build
BIN := src/bin
ABS := $(BUILD)/t2000.abs
ABS_MD5 := 44e71799ee06615a59ff57b2c8a1ef52

GPU := donky camel antelope goat llama horse ox stoat xcamel
GPU_OBJS := $(GPU:%=$(BIN)/%.o)

all: abs

abs: clean
	$(MAKE) check-abs

check-abs: $(ABS)
	echo "$(ABS_MD5)  $(ABS)" | md5sum -c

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

cartridge: abs
	wine ./utils/filefix $(ABS)
	./utils/CreateCart.py t2k.rom  src/incbin/romheader.bin T2000.TX
	echo "602bc9953d3737b1ba52b2a0d9932f7c  t2k.rom" | md5sum -c

dirty: $(ABS)
	wine ./utils/filefix $(ABS)
	./utils/CreateCart.py t2k.rom  src/incbin/romheader.bin T2000.TX

run: cartridge
	wine ./utils/t2k.exe t2k.rom

clean:
	rm -rf $(BIN) $(BUILD)
	rm -f T2000.DB T2000.TX T2000.DTA t2k.rom
