from dataclasses import replace

import pytest
from faker import Faker

from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.build_error import BuildError
from t2kbuild.digests import Digests
from t2kbuild.verdict import Verdict


def test_matches_when_the_sha256_matches(fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=128)
    entry = ArtifactEntry(key="cartridge", filename="t2k.jag", digests=Digests.of(data))

    # Act
    verdict = Verdict.of(entry, data)

    # Assert
    assert (verdict.matched, verdict.differing_fields()) == (True, ())


def test_differs_and_names_each_field_that_moved(fake: Faker) -> None:
    # Arrange
    expected = fake.binary(length=128)
    entry = ArtifactEntry(key="cartridge", filename="t2k.jag", digests=Digests.of(expected))
    actual = expected[:-1]

    # Act
    verdict = Verdict.of(entry, actual)

    # Assert
    assert (verdict.matched, verdict.differing_fields()) == (
        False,
        ("size", "crc32", "md5", "sha1", "sha256"),
    )


def test_rejects_a_manifest_entry_whose_digests_disagree(fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=32)
    digests = replace(Digests.of(data), md5="0" * 32)
    entry = ArtifactEntry(key="linked", filename="t2000.abs", digests=digests)

    # Act
    with pytest.raises(BuildError) as attempt:
        Verdict.of(entry, data)

    # Assert
    assert str(attempt.value) == (
        "manifest entry 'linked' is inconsistent: sha256 matches but md5 differs"
    )
