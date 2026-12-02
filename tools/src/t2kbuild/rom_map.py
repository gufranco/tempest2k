import sys

from t2kbuild.byte_range import ByteRange
from t2kbuild.region import Region

CARTRIDGE_BASE = 0x800000
CARTRIDGE_SIZE = 0x200000

_BOUNDARIES = (
    ("header", 0x000000),
    ("code", 0x002000),
    ("beasty3", 0x020090),
    ("beasty4", 0x03F400),
    ("beasty5", 0x05E800),
    ("beasty6", 0x084000),
    ("beasty7", 0x098000),
    ("beasty8", 0x0B7400),
    ("tune table", 0x0D6800),
    ("tune13", 0x0D6900),
    ("tune7", 0x0EF52C),
    ("tune1", 0x10E204),
    ("tune3", 0x13257C),
    ("rave4", 0x157322),
    ("tune5", 0x170572),
    ("tune12", 0x187250),
    ("padding before sample table", 0x1A3636),
    ("sample table", 0x1AC800),
    ("samples", 0x1ACD00),
    ("padding after samples", 0x1FCB98),
)

ROM_REGIONS = tuple(
    Region(name=name, span=ByteRange(start=start, end=end))
    for (name, start), (_, end) in zip(
        _BOUNDARIES, (*_BOUNDARIES[1:], ("", CARTRIDGE_SIZE)), strict=True
    )
)

OUTSIDE_CARTRIDGE = Region(
    name="outside the cartridge", span=ByteRange(start=CARTRIDGE_SIZE, end=sys.maxsize)
)
