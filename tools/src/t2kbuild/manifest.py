import json
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Self

from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.build_error import BuildError
from t2kbuild.digests import Digests

HEX_DIGEST_LENGTHS = {"crc32": 8, "md5": 32, "sha1": 40, "sha256": 64}


def _read_document(path: Path) -> object:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        message = f"manifest {path} not found"
        raise BuildError(message) from error
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        message = f"{path} is not valid JSON: {error.msg} at line {error.lineno}"
        raise BuildError(message) from error


def _object(value: object, where: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        message = f"{where} must be a JSON object"
        raise BuildError(message)
    return {str(key): item for key, item in value.items()}


def _text(fields: Mapping[str, object], name: str, where: str) -> str:
    value = fields.get(name)
    if not isinstance(value, str):
        message = f"{where}.{name} must be a string"
        raise BuildError(message)
    return value


def _hex(fields: Mapping[str, object], name: str, where: str) -> str:
    value = _text(fields, name, where)
    length = HEX_DIGEST_LENGTHS[name]
    if re.fullmatch(f"[0-9a-f]{{{length}}}", value) is None:
        message = f"{where}.{name} must be {length} lowercase hex digits"
        raise BuildError(message)
    return value


def _size(fields: Mapping[str, object], where: str) -> int:
    value = fields.get("size")
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        message = f"{where}.size must be a positive integer"
        raise BuildError(message)
    return value


def _entry(key: str, value: object, where: str) -> ArtifactEntry:
    fields = _object(value, where)
    digests = Digests(
        size=_size(fields, where),
        crc32=_hex(fields, "crc32", where),
        md5=_hex(fields, "md5", where),
        sha1=_hex(fields, "sha1", where),
        sha256=_hex(fields, "sha256", where),
    )
    return ArtifactEntry(key=key, filename=_text(fields, "filename", where), digests=digests)


@dataclass(frozen=True, slots=True)
class Manifest:
    path: Path
    entries: Mapping[str, ArtifactEntry]

    @classmethod
    def load(cls, path: Path) -> Self:
        document = _object(_read_document(path), f"{path}: the document")
        artifacts = _object(document.get("artifacts"), f"{path}: artifacts")
        if not artifacts:
            message = f"{path}: artifacts must declare at least one artifact"
            raise BuildError(message)
        entries = {
            key: _entry(key, value, f"{path}: artifacts.{key}") for key, value in artifacts.items()
        }
        return cls(path=path, entries=entries)

    def entry(self, key: str) -> ArtifactEntry:
        found = self.entries.get(key)
        if found is None:
            known = ", ".join(sorted(self.entries))
            message = f"{self.path} has no artifact '{key}'; known: {known}"
            raise BuildError(message)
        return found
