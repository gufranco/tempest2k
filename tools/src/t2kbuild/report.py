from pathlib import Path

from t2kbuild.verdict import Verdict


def describe(verdict: Verdict, path: Path) -> str:
    entry = verdict.entry
    if verdict.matched:
        return f"{path}: MATCH {entry.key} {entry.filename} sha256 {verdict.actual.sha256}\n"
    lines = [f"{path}: DIFFERS from {entry.key} {entry.filename}"] + [
        f"  {name}: expected {getattr(entry.digests, name)}, got {getattr(verdict.actual, name)}"
        for name in verdict.differing_fields()
    ]
    return "\n".join(lines) + "\n"
