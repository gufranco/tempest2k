from t2kbuild.byte_range import ByteRange
from t2kbuild.locate import locate


def test_names_the_region_that_holds_a_range() -> None:
    # Arrange
    ranges = (ByteRange(start=0xA1B2, end=0xA1B4),)

    # Act
    located = locate(ranges)

    # Assert
    assert [(item.region.name, item.span) for item in located] == [("code", ranges[0])]


def test_splits_a_range_at_a_region_boundary() -> None:
    # Arrange
    ranges = (ByteRange(start=0x20080, end=0x200A0),)

    # Act
    located = locate(ranges)

    # Assert
    assert [(item.region.name, item.span) for item in located] == [
        ("code", ByteRange(start=0x20080, end=0x20090)),
        ("beasty3", ByteRange(start=0x20090, end=0x200A0)),
    ]


def test_places_bytes_past_the_cartridge_outside_it() -> None:
    # Arrange
    ranges = (ByteRange(start=0x1FFFF0, end=0x200010),)

    # Act
    located = locate(ranges)

    # Assert
    assert [(item.region.name, item.span) for item in located] == [
        ("padding after samples", ByteRange(start=0x1FFFF0, end=0x200000)),
        ("outside the cartridge", ByteRange(start=0x200000, end=0x200010)),
    ]
