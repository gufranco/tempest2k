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

The first run builds the toolchain image. The build writes `build/t2000.abs` and checks its MD5. `./t2k image` rebuilds the image from scratch, and `./t2k shell` opens a shell inside the toolchain at the repository root.

### Play Tempest 2000
Your best option is using [BigPEmu](https://www.richwhitehouse.com/jaguar/index.php?content=download).

```sh
wget https://www.richwhitehouse.com/jaguar/builds/BigPEmu_Linux64_v118.tar.gz
tar zxvf BigPEmu_Linux64_v118.tar.gz
bigpemu/bigpemu build/t2000.abs
```

### Other Build and Play Options

To build a cartridge file that is byte-for-byte identical to the rom commonly circulated in forums, run this on a host with `wine`, `rmac`, and `rln` on the PATH:
```sh
make cartridge
```

This will create a file `t2k.rom`. You can run this as follows using `virtual-jaguar`:
```sh
virtual-jaguar t2k.rom
```

or bigpemu:
```sh
bigpemu t2k.rom
```

You can also run the game in 'Tempest
2k' a Jaguar emulator specifically optimized for Tempest 2000. 
Tempest 2K is available in the `utils` folder as `t2k.exe`. To use it run the
following at the command line:
```sh
wine ./utils/t2k.exe t2k.rom
```

### Reading the source code.

The place to start is in [yak.s](src/yak.s).

### Reading the original, uncommented source code.
Take a look in the [orig folder](orig/).

