import pytest
from faker import Faker

from t2kbuild.build_error import BuildError
from t2kbuild.cartridge import ROM_HEADER_SIZE, build_cartridge


def test_places_the_text_section_right_after_the_rom_header(fake: Faker) -> None:
    # Arrange
    header = fake.binary(length=8192)
    text = fake.binary(length=512)

    # Act
    cartridge = build_cartridge(header, text)

    # Assert
    assert cartridge == header + text


def test_rejects_a_rom_header_of_the_wrong_size(fake: Faker) -> None:
    # Arrange
    header = fake.binary(length=ROM_HEADER_SIZE - 1)
    text = fake.binary(length=32)

    # Act
    with pytest.raises(BuildError) as attempt:
        build_cartridge(header, text)

    # Assert
    assert str(attempt.value) == "rom header is 8191 bytes, expected 8192"
