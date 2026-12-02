from pathlib import Path

from t2kbuild.byte_range import ByteRange
from t2kbuild.difference_listing import list_differences
from t2kbuild.locate import locate


def test_lists_every_range_with_region_address_and_size() -> None:
    # Arrange
    located = locate((ByteRange(start=0xA1B2, end=0xA1B3), ByteRange(start=0x20080, end=0x200A0)))

    # Act
    text = list_differences(Path("build/t2k.rom"), "t2k.jag", located)

    # Assert
    assert text == (
        "build/t2k.rom: 33 bytes differ from t2k.jag in 3 ranges\n"
        "  0x00a1b2..0x00a1b3  address 0x80a1b2  1 byte  code\n"
        "  0x020080..0x020090  address 0x820080  16 bytes  code\n"
        "  0x020090..0x0200a0  address 0x820090  16 bytes  beasty3\n"
    )


def test_reports_an_identical_image() -> None:
    # Arrange
    located = locate(())

    # Act
    text = list_differences(Path("build/t2k.rom"), "t2k.jag", located)

    # Assert
    assert text == "build/t2k.rom: no differences from t2k.jag\n"
