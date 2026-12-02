from dataclasses import dataclass
from typing import Self

from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.build_error import BuildError
from t2kbuild.digests import Digests


@dataclass(frozen=True, slots=True)
class Verdict:
    entry: ArtifactEntry
    actual: Digests

    @classmethod
    def of(cls, entry: ArtifactEntry, data: bytes) -> Self:
        verdict = cls(entry=entry, actual=Digests.of(data))
        moved = verdict.differing_fields()
        if verdict.matched and moved:
            message = (
                f"manifest entry '{entry.key}' is inconsistent: "
                f"sha256 matches but {', '.join(moved)} differs"
            )
            raise BuildError(message)
        return verdict

    @property
    def matched(self) -> bool:
        return self.actual.sha256 == self.entry.digests.sha256

    def differing_fields(self) -> tuple[str, ...]:
        return self.entry.digests.differing_fields(self.actual)
