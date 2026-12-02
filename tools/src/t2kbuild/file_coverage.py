from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FileCoverage:
    file: str
    covered: int
    total: int

    @property
    def complete(self) -> bool:
        return self.covered == self.total
