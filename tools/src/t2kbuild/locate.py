from collections.abc import Iterable

from t2kbuild.byte_range import ByteRange
from t2kbuild.located_range import LocatedRange
from t2kbuild.rom_map import OUTSIDE_CARTRIDGE, ROM_REGIONS

_ALL_REGIONS = (*ROM_REGIONS, OUTSIDE_CARTRIDGE)


def locate(ranges: Iterable[ByteRange]) -> tuple[LocatedRange, ...]:
    return tuple(
        LocatedRange(span=shared, region=region)
        for span in ranges
        for region in _ALL_REGIONS
        if (shared := span.overlap(region.span)) is not None
    )
