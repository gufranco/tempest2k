import pytest
from faker import Faker

from t2kbuild.build_error import BuildError
from t2kbuild.coff import read_text_section
from tests.coff_image import encode_coff


def test_returns_the_text_section_bytes(fake: Faker) -> None:
    # Arrange
    text = fake.binary(length=96)
    image = encode_coff(text, fake.binary(length=32))

    # Act
    section = read_text_section(image)

    # Assert
    assert section == text


def test_skips_an_optional_header_of_any_declared_size(fake: Faker) -> None:
    # Arrange
    text = fake.binary(length=48)
    image = encode_coff(text, fake.binary(length=8), optional_size=0)

    # Act
    section = read_text_section(image)

    # Assert
    assert section == text


def test_rejects_a_file_with_another_magic(fake: Faker) -> None:
    # Arrange
    image = encode_coff(fake.binary(length=16), b"", magic=0x0107)

    # Act
    with pytest.raises(BuildError) as attempt:
        read_text_section(image)

    # Assert
    assert str(attempt.value) == "not an rln COFF file: magic 0x0107, expected 0x0150"


def test_rejects_a_truncated_file_header() -> None:
    # Arrange
    image = bytes(10)

    # Act
    with pytest.raises(BuildError) as attempt:
        read_text_section(image)

    # Assert
    assert str(attempt.value) == "truncated file header at offset 0x0: needs 20 bytes, file has 10"


def test_rejects_a_truncated_section_header(fake: Faker) -> None:
    # Arrange
    image = encode_coff(fake.binary(length=16), b"")[:58]

    # Act
    with pytest.raises(BuildError) as attempt:
        read_text_section(image)

    # Assert
    assert str(attempt.value) == (
        "truncated section header 0 at offset 0x30: needs 88 bytes, file has 58"
    )


def test_rejects_a_text_section_that_runs_past_the_end(fake: Faker) -> None:
    # Arrange
    image = encode_coff(fake.binary(length=64), b"")[:200]

    # Act
    with pytest.raises(BuildError) as attempt:
        read_text_section(image)

    # Assert
    assert str(attempt.value) == (
        "truncated .text section at offset 0xa8: needs 232 bytes, file has 200"
    )


def test_rejects_a_file_without_a_text_section(fake: Faker) -> None:
    # Arrange
    image = encode_coff(fake.binary(length=16), b"", text_name=b".code")

    # Act
    with pytest.raises(BuildError) as attempt:
        read_text_section(image)

    # Assert
    assert str(attempt.value) == "no .text section among 3 sections"
