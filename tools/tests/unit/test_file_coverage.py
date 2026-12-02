from t2kbuild.file_coverage import FileCoverage


def test_is_complete_when_every_line_ran() -> None:
    # Arrange
    coverage = FileCoverage(file="/work/t2k", covered=50, total=50)

    # Act
    complete = coverage.complete

    # Assert
    assert complete is True


def test_is_incomplete_when_a_line_never_ran() -> None:
    # Arrange
    coverage = FileCoverage(file="/work/t2k", covered=49, total=50)

    # Act
    complete = coverage.complete

    # Assert
    assert complete is False
