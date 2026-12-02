from dataclasses import dataclass

from t2kbuild.digests import Digests


@dataclass(frozen=True, slots=True)
class ArtifactEntry:
    key: str
    filename: str
    digests: Digests
