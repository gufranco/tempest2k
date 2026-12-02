from dataclasses import dataclass

from t2kbuild.byte_range import ByteRange
from t2kbuild.region import Region
from t2kbuild.rom_map import CARTRIDGE_BASE


@dataclass(frozen=True, slots=True)
class LocatedRange:
    span: ByteRange
    region: Region

    @property
    def address(self) -> int:
        return CARTRIDGE_BASE + self.span.start
