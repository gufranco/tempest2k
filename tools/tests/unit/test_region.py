from t2kbuild.byte_range import ByteRange
from t2kbuild.region import Region


def test_keeps_name_and_span() -> None:
    # Arrange
    span = ByteRange(start=0, end=0x2000)

    # Act
    region = Region(name="header", span=span)

    # Assert
    assert (region.name, region.span) == ("header", span)
