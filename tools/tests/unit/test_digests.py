from t2kbuild.digests import Digests

ABC = Digests(
    size=3,
    crc32="352441c2",
    md5="900150983cd24fb0d6963f7d28e17f72",
    sha1="a9993e364706816aba3e25717850c26c9cd0d89d",
    sha256="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
)


def test_computes_the_published_test_vectors_for_abc() -> None:
    # Arrange
    data = b"abc"

    # Act
    digests = Digests.of(data)

    # Assert
    assert digests == ABC


def test_names_no_field_when_digests_are_equal() -> None:
    # Arrange
    other = Digests.of(b"abc")

    # Act
    fields = ABC.differing_fields(other)

    # Assert
    assert fields == ()


def test_names_every_field_that_differs_in_declaration_order() -> None:
    # Arrange
    other = Digests.of(b"abd")

    # Act
    fields = ABC.differing_fields(other)

    # Assert
    assert fields == ("crc32", "md5", "sha1", "sha256")
