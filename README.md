# Tempest 2000 (1994) by Jeff Minter
<img src="https://user-images.githubusercontent.com/58846/121210319-7da9b400-c873-11eb-87c0-7a8e6f4b425b.png" height=300><img src="https://user-images.githubusercontent.com/58846/121211760-a8e0d300-c874-11eb-9fec-fe6a47e9be1d.gif" height=300>

This is the source code for Tempest 2000 by Jeff Minter originally published in 1994 for the ill-fated Atari Jaguar.

The source code can be compiled into an executable that you can run in `virtual-jaguar`.

## Build Instructions

### Build Requirements

The build runs inside a Docker container, so the host needs only a Docker engine and git.

On macOS, install and start [Colima](https://github.com/abiosoft/colima):

```sh
brew install colima docker git
colima start --profile tempest2k --cpu 2 --memory 2
```

On Linux, install Docker Engine and git from your distribution.

The container carries the assembler `rmac` and the linker `rln`, built from the commits pinned in [`docker/toolchain.lock`](docker/toolchain.lock), on a Debian base pinned in [`docker/Dockerfile`](docker/Dockerfile).

### Build Tempest 2000

```sh
git clone https://github.com/mwenge/tempest2k.git
cd tempest2k
./t2k build
```

The first run builds the toolchain image. When no Docker engine answers, `./t2k` stops and prints the `colima start` command to run. The build writes the linked file `build/t2000.abs` and the cartridge `build/t2k.rom`, then compares the cartridge with the retail digests in [`artifacts.manifest.json`](artifacts.manifest.json):

```
build/t2k.rom: MATCH cartridge t2k.jag sha256 f82b80771f410b4f4cda4726f7926b07bcada728ee2c75ef4d3e8c3b20ca34ce
```

After an edit to the source, the build still writes both files and exits with status 1. It lists each digest that changed and locates the first differing byte by ROM offset, region, and 68000 address:

```
build/t2k.rom: DIFFERS from cartridge t2k.jag
  ...
  first difference at offset 0x00a1b2 in region code, address 0x80a1b2
  1 byte differs in 1 range, run ./t2k diff to list them
```

| Command | What it does |
|---|---|
| `./t2k build` | Assemble, link, write the cartridge, and verify it |
| `./t2k build abs` | Assemble and link only, then verify `build/t2000.abs` |
| `./t2k verify` | Verify the existing `build/t2k.rom` without rebuilding |
| `./t2k diff` | List every byte range where `build/t2k.rom` differs from the retail image, with its region |
| `./t2k ci` | Lint, type check, and test the build tools and the `t2k` script, then build and verify |
| `./t2k clean` | Remove `build/` and `src/bin/` |
| `./t2k doctor` | Show the Docker context, the engine, the image, and the pinned `rmac` and `rln` |
| `./t2k shell` | Open a shell inside the toolchain at the repository root |
| `./t2k image` | Rebuild the toolchain image from scratch |

### Play Tempest 2000
Your best option is using [BigPEmu](https://www.richwhitehouse.com/jaguar/index.php?content=download).

```sh
wget https://www.richwhitehouse.com/jaguar/builds/BigPEmu_Linux64_v118.tar.gz
tar zxvf BigPEmu_Linux64_v118.tar.gz
bigpemu/bigpemu build/t2000.abs
```

### Other Play Options

The cartridge `build/t2k.rom` runs in `virtual-jaguar`:
```sh
virtual-jaguar build/t2k.rom
```

or bigpemu:
```sh
bigpemu build/t2k.rom
```

You can also run the game in 'Tempest
2k' a Jaguar emulator specifically optimized for Tempest 2000. 
Tempest 2K is available in the `utils` folder as `t2k.exe`. To use it run the
following at the command line:
```sh
wine ./utils/t2k.exe build/t2k.rom
```

### Reading the source code.

The place to start is in [yak.s](src/yak.s).

### Reading the original, uncommented source code.
Take a look in the [orig folder](orig/).

