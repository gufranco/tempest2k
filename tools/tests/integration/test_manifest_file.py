from pathlib import Path

from t2kbuild.manifest import Manifest

REPOSITORY_MANIFEST = Path(__file__).resolve().parents[3] / "artifacts.manifest.json"


def test_repository_manifest_declares_the_retail_cartridge_and_the_linked_file() -> None:
    # Arrange
    path = REPOSITORY_MANIFEST

    # Act
    manifest = Manifest.load(path)

    # Assert
    assert {key: entry.digests.sha256 for key, entry in manifest.entries.items()} == {
        "cartridge": "f82b80771f410b4f4cda4726f7926b07bcada728ee2c75ef4d3e8c3b20ca34ce",
        "linked": "ee21234bf63850a4b3158d78a051dcbe49a05a0de1a516860476901854b885b6",
    }
