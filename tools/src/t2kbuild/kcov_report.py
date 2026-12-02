import json
from pathlib import Path

from t2kbuild.build_error import BuildError
from t2kbuild.file_coverage import FileCoverage


class _ShapeError(Exception): ...


def _count(value: object) -> int:
    if isinstance(value, str) and value.isdigit():
        return int(value)
    raise _ShapeError


def _entry(value: object) -> FileCoverage:
    if not isinstance(value, dict) or not isinstance(value.get("file"), str):
        raise _ShapeError
    return FileCoverage(
        file=value["file"],
        covered=_count(value.get("covered_lines")),
        total=_count(value.get("total_lines")),
    )


def _files(text: str) -> list[object]:
    document = json.loads(text)
    if not isinstance(document, dict) or not isinstance(document.get("files"), list):
        raise _ShapeError
    return list(document["files"])


def load_kcov_report(path: Path) -> tuple[FileCoverage, ...]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        message = f"kcov report {path} not found"
        raise BuildError(message) from error
    try:
        report = tuple(_entry(item) for item in _files(text))
    except (json.JSONDecodeError, _ShapeError) as error:
        message = f"{path} is not a kcov coverage.json report"
        raise BuildError(message) from error
    if not report:
        message = f"{path} records no files; the kcov --include-pattern matched nothing"
        raise BuildError(message)
    return report
