import hashlib
import zlib
from dataclasses import dataclass, fields
from typing import Self


@dataclass(frozen=True, slots=True)
class Digests:
    size: int
    crc32: str
    md5: str
    sha1: str
    sha256: str

    @classmethod
    def of(cls, data: bytes) -> Self:
        return cls(
            size=len(data),
            crc32=f"{zlib.crc32(data):08x}",
            md5=hashlib.md5(data, usedforsecurity=False).hexdigest(),
            sha1=hashlib.sha1(data, usedforsecurity=False).hexdigest(),
            sha256=hashlib.sha256(data).hexdigest(),
        )

    def differing_fields(self, other: "Digests") -> tuple[str, ...]:
        return tuple(
            field.name
            for field in fields(self)
            if getattr(self, field.name) != getattr(other, field.name)
        )
