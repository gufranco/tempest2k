from pathlib import Path

import pytest
from faker import Faker

from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.build_error import BuildError
from t2kbuild.digests import Digests
from t2kbuild.manifest import Manifest
from tests.manifest_document import entry_fields, write_manifest


def test_loads_each_artifact_with_its_digests(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=64)
    path = write_manifest(tmp_path, {"cartridge": entry_fields("t2k.jag", data)})

    # Act
    manifest = Manifest.load(path)

    # Assert
    assert manifest.entry("cartridge") == ArtifactEntry(
        key="cartridge", filename="t2k.jag", digests=Digests.of(data)
    )


def test_names_the_known_artifacts_when_one_is_missing(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    path = write_manifest(
        tmp_path,
        {
            "linked": entry_fields("t2000.abs", fake.binary(length=8)),
            "cartridge": entry_fields("t2k.jag", fake.binary(length=8)),
        },
    )
    manifest = Manifest.load(path)

    # Act
    with pytest.raises(BuildError) as attempt:
        manifest.entry("rom")

    # Assert
    assert str(attempt.value) == f"{path} has no artifact 'rom'; known: cartridge, linked"


def test_reports_a_missing_manifest_file(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "absent.json"

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"manifest {path} not found"


def test_reports_invalid_json_with_its_line(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "broken.json"
    path.write_text('{\n  "artifacts": \n}', encoding="utf-8")

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"{path} is not valid JSON: Expecting value at line 3"


def test_rejects_a_document_that_is_not_an_object(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "list.json"
    path.write_text("[]", encoding="utf-8")

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"{path}: the document must be a JSON object"


def test_rejects_an_empty_artifact_table(tmp_path: Path) -> None:
    # Arrange
    path = write_manifest(tmp_path, {})

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"{path}: artifacts must declare at least one artifact"


def test_rejects_an_entry_that_is_not_an_object(tmp_path: Path) -> None:
    # Arrange
    path = write_manifest(tmp_path, {"cartridge": "t2k.jag"})

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"{path}: artifacts.cartridge must be a JSON object"


def test_rejects_a_missing_string_field(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    fields = {
        name: value
        for name, value in entry_fields("t2k.jag", fake.binary(length=8)).items()
        if name != "md5"
    }
    path = write_manifest(tmp_path, {"cartridge": fields})

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"{path}: artifacts.cartridge.md5 must be a string"


def test_rejects_a_digest_of_the_wrong_shape(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    fields = {**entry_fields("t2k.jag", fake.binary(length=8)), "sha256": "F82B8077"}
    path = write_manifest(tmp_path, {"cartridge": fields})

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == (
        f"{path}: artifacts.cartridge.sha256 must be 64 lowercase hex digits"
    )


@pytest.mark.parametrize("size", [0, -1, True, "2097152"])
def test_rejects_a_size_that_is_not_a_positive_integer(
    tmp_path: Path, fake: Faker, size: object
) -> None:
    # Arrange
    fields = {**entry_fields("t2k.jag", fake.binary(length=8)), "size": size}
    path = write_manifest(tmp_path, {"cartridge": fields})

    # Act
    with pytest.raises(BuildError) as attempt:
        Manifest.load(path)

    # Assert
    assert str(attempt.value) == f"{path}: artifacts.cartridge.size must be a positive integer"
