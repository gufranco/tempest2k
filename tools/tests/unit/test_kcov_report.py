import json
from pathlib import Path

import pytest

from t2kbuild.build_error import BuildError
from t2kbuild.file_coverage import FileCoverage
from t2kbuild.kcov_report import load_kcov_report


def write_report(directory: Path, document: object) -> Path:
    path = directory / "coverage.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def test_reads_each_file_with_kcov_string_counts(tmp_path: Path) -> None:
    # Arrange
    path = write_report(
        tmp_path,
        {
            "files": [
                {
                    "file": "/work/t2k",
                    "percent_covered": "98.08",
                    "covered_lines": "51",
                    "total_lines": "52",
                }
            ],
            "covered_lines": 51,
            "total_lines": 52,
        },
    )

    # Act
    report = load_kcov_report(path)

    # Assert
    assert report == (FileCoverage(file="/work/t2k", covered=51, total=52),)


def test_rejects_a_report_that_recorded_no_files(tmp_path: Path) -> None:
    # Arrange
    path = write_report(tmp_path, {"files": [], "covered_lines": 0, "total_lines": 0})

    # Act
    with pytest.raises(BuildError) as attempt:
        load_kcov_report(path)

    # Assert
    assert str(attempt.value) == (
        f"{path} records no files; the kcov --include-pattern matched nothing"
    )


def test_names_a_missing_report(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "coverage.json"

    # Act
    with pytest.raises(BuildError) as attempt:
        load_kcov_report(path)

    # Assert
    assert str(attempt.value) == f"kcov report {path} not found"


def test_rejects_a_report_that_is_not_json(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "coverage.json"
    path.write_text("<html>", encoding="utf-8")

    # Act
    with pytest.raises(BuildError) as attempt:
        load_kcov_report(path)

    # Assert
    assert str(attempt.value) == f"{path} is not a kcov coverage.json report"


@pytest.mark.parametrize(
    "document",
    [
        [],
        {"files": "t2k"},
        {"files": ["t2k"]},
        {"files": [{"file": 7, "covered_lines": "1", "total_lines": "1"}]},
        {"files": [{"file": "t2k", "covered_lines": "x", "total_lines": "1"}]},
        {"files": [{"file": "t2k", "covered_lines": "1"}]},
    ],
)
def test_rejects_a_report_of_another_shape(tmp_path: Path, document: object) -> None:
    # Arrange
    path = write_report(tmp_path, document)

    # Act
    with pytest.raises(BuildError) as attempt:
        load_kcov_report(path)

    # Assert
    assert str(attempt.value) == f"{path} is not a kcov coverage.json report"
