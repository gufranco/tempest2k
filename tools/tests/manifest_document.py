import json
from dataclasses import asdict
from pathlib import Path

from t2kbuild.digests import Digests


def write_manifest(directory: Path, artifacts: dict[str, object]) -> Path:
    path = directory / "artifacts.manifest.json"
    path.write_text(json.dumps({"artifacts": artifacts}), encoding="utf-8")
    return path


def entry_fields(filename: str, data: bytes) -> dict[str, object]:
    return {"filename": filename, **asdict(Digests.of(data))}
