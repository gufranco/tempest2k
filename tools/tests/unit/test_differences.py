from faker import Faker

from t2kbuild.byte_range import ByteRange
from t2kbuild.differences import find_differences


def flipped(data: bytes, *offsets: int) -> bytes:
    changed = bytearray(data)
    for offset in offsets:
        changed[offset] ^= 0xFF
    return bytes(changed)


def test_identical_images_have_no_differences(fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=10000)

    # Act
    ranges = find_differences(data, data)

    # Assert
    assert ranges == ()


def test_finds_one_changed_byte(fake: Faker) -> None:
    # Arrange
    expected = fake.binary(length=10000)
    actual = flipped(expected, 0x1234)

    # Act
    ranges = find_differences(expected, actual)

    # Assert
    assert ranges == (ByteRange(start=0x1234, end=0x1235),)


def test_joins_a_run_that_crosses_a_comparison_chunk(fake: Faker) -> None:
    # Arrange
    expected = fake.binary(length=10000)
    actual = flipped(expected, 4095, 4096, 4097, 9000)

    # Act
    ranges = find_differences(expected, actual)

    # Assert
    assert ranges == (ByteRange(start=4095, end=4098), ByteRange(start=9000, end=9001))


def test_counts_missing_bytes_of_a_short_image_as_one_range(fake: Faker) -> None:
    # Arrange
    expected = fake.binary(length=10000)
    actual = expected[:9000]

    # Act
    ranges = find_differences(expected, actual)

    # Assert
    assert ranges == (ByteRange(start=9000, end=10000),)


def test_counts_extra_bytes_of_a_long_image_as_one_range(fake: Faker) -> None:
    # Arrange
    expected = fake.binary(length=100)
    actual = expected + fake.binary(length=20)

    # Act
    ranges = find_differences(expected, actual)

    # Assert
    assert ranges == (ByteRange(start=100, end=120),)
