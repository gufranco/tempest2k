import pytest

from t2kbuild.byte_range import ByteRange


def test_measures_its_size() -> None:
    # Arrange
    span = ByteRange(start=0x10, end=0x18)

    # Act
    size = span.size

    # Assert
    assert size == 8


def test_overlap_keeps_the_shared_bytes() -> None:
    # Arrange
    span = ByteRange(start=0x10, end=0x30)

    # Act
    shared = span.overlap(ByteRange(start=0x20, end=0x40))

    # Assert
    assert shared == ByteRange(start=0x20, end=0x30)


def test_overlap_of_touching_ranges_is_empty() -> None:
    # Arrange
    span = ByteRange(start=0x10, end=0x20)

    # Act
    shared = span.overlap(ByteRange(start=0x20, end=0x30))

    # Assert
    assert shared is None


@pytest.mark.parametrize(("start", "end"), [(4, 4), (8, 4), (-1, 4)])
def test_rejects_an_empty_or_negative_range(start: int, end: int) -> None:
    # Arrange
    bounds = {"start": start, "end": end}

    # Act
    with pytest.raises(ValueError, match="byte range") as attempt:
        ByteRange(**bounds)

    # Assert
    assert str(attempt.value) == f"byte range needs 0 <= start < end, got {start:#x}..{end:#x}"
