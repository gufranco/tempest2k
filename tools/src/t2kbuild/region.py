from dataclasses import dataclass

from t2kbuild.byte_range import ByteRange


@dataclass(frozen=True, slots=True)
class Region:
    name: str
    span: ByteRange
