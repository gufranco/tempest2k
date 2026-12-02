from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.digests import Digests


def test_keeps_key_filename_and_digests() -> None:
    # Arrange
    digests = Digests.of(b"abc")

    # Act
    entry = ArtifactEntry(key="cartridge", filename="t2k.jag", digests=digests)

    # Assert
    assert (entry.key, entry.filename, entry.digests) == ("cartridge", "t2k.jag", digests)
