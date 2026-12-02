from t2kbuild.byte_range import ByteRange
from t2kbuild.located_range import LocatedRange
from t2kbuild.region import Region


def test_address_adds_the_cartridge_base() -> None:
    # Arrange
    region = Region(name="code", span=ByteRange(start=0x2000, end=0x20090))
    located = LocatedRange(span=ByteRange(start=0xA1B2, end=0xA1B3), region=region)

    # Act
    address = located.address

    # Assert
    assert address == 0x80A1B2
