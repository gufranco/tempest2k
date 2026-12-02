from t2kbuild.byte_range import ByteRange
from t2kbuild.difference_report import summarize
from t2kbuild.locate import locate


def test_summarizes_the_first_difference_and_the_totals() -> None:
    # Arrange
    located = locate((ByteRange(start=0xA1B2, end=0xA1B3), ByteRange(start=0x20080, end=0x200A0)))

    # Act
    text = summarize(located)

    # Assert
    assert text == (
        "  first difference at offset 0x00a1b2 in region code, address 0x80a1b2\n"
        "  33 bytes differ in 3 ranges, run ./t2k diff to list them\n"
    )


def test_summary_uses_the_singular_for_one_byte() -> None:
    # Arrange
    located = locate((ByteRange(start=0x10, end=0x11),))

    # Act
    text = summarize(located)

    # Assert
    assert text.splitlines()[1] == "  1 byte differs in 1 range, run ./t2k diff to list them"


def test_summary_is_empty_without_differences() -> None:
    # Arrange
    located = locate(())

    # Act
    text = summarize(located)

    # Assert
    assert text == ""
