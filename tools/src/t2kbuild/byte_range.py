from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ByteRange:
    start: int
    end: int

    def __post_init__(self) -> None:
        if not 0 <= self.start < self.end:
            message = f"byte range needs 0 <= start < end, got {self.start:#x}..{self.end:#x}"
            raise ValueError(message)

    @property
    def size(self) -> int:
        return self.end - self.start

    def overlap(self, other: "ByteRange") -> "ByteRange | None":
        start = max(self.start, other.start)
        end = min(self.end, other.end)
        if start >= end:
            return None
        return ByteRange(start=start, end=end)
