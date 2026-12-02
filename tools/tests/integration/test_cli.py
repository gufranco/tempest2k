import io
import json
from dataclasses import asdict
from pathlib import Path

import pytest
from faker import Faker

from t2kbuild.cli import main
from t2kbuild.digests import Digests
from tests.coff_image import encode_coff
from tests.manifest_document import entry_fields, write_manifest


def run(argv: list[str]) -> tuple[int, str, str]:
    stdout = io.StringIO()
    stderr = io.StringIO()
    exit_code = main(argv, stdout, stderr)
    return exit_code, stdout.getvalue(), stderr.getvalue()


def test_cartridge_writes_header_and_text_into_a_new_directory(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    header = tmp_path / "romheader.bin"
    header.write_bytes(fake.binary(length=8192))
    text = fake.binary(length=256)
    linked = tmp_path / "t2000.abs"
    linked.write_bytes(encode_coff(text, fake.binary(length=16)))
    output = tmp_path / "out" / "t2k.rom"
    argv = ["cartridge", "--header", str(header), "--linked", str(linked), "--output", str(output)]

    # Act
    result = run(argv)

    # Assert
    assert result == (0, f"{output}: wrote 8448 bytes\n", "")
    assert output.read_bytes() == header.read_bytes() + text


def test_verify_reports_a_match_and_exits_zero(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=64)
    image = tmp_path / "t2k.rom"
    image.write_bytes(data)
    manifest = write_manifest(tmp_path, {"cartridge": entry_fields("t2k.jag", data)})
    argv = ["verify", "--manifest", str(manifest), "--artifact", "cartridge", str(image)]

    # Act
    result = run(argv)

    # Assert
    sha256 = Digests.of(data).sha256
    assert result == (0, f"{image}: MATCH cartridge t2k.jag sha256 {sha256}\n", "")


def test_verify_reports_a_mismatch_and_exits_one(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    expected = fake.binary(length=64)
    image = tmp_path / "t2k.rom"
    image.write_bytes(expected[:32])
    manifest = write_manifest(tmp_path, {"cartridge": entry_fields("t2k.jag", expected)})
    argv = ["verify", "--manifest", str(manifest), "--artifact", "cartridge", str(image)]

    # Act
    exit_code, stdout, stderr = run(argv)

    # Assert
    assert (exit_code, stderr) == (1, "")
    assert stdout.splitlines()[:2] == [
        f"{image}: DIFFERS from cartridge t2k.jag",
        "  size: expected 64, got 32",
    ]


def test_verify_locates_the_first_difference_against_a_reference(
    tmp_path: Path, fake: Faker
) -> None:
    # Arrange
    reference = tmp_path / "t2k.jag"
    reference.write_bytes(fake.binary(length=0x30000))
    changed = bytearray(reference.read_bytes())
    changed[0xA1B2] ^= 0x01
    image = tmp_path / "t2k.rom"
    image.write_bytes(bytes(changed))
    manifest = write_manifest(
        tmp_path, {"cartridge": entry_fields("t2k.jag", reference.read_bytes())}
    )
    argv = ["verify", "--manifest", str(manifest), "--artifact", "cartridge"]

    # Act
    exit_code, stdout, stderr = run([*argv, "--reference", str(reference), str(image)])

    # Assert
    assert (exit_code, stderr) == (1, "")
    assert stdout.splitlines()[-2:] == [
        "  first difference at offset 0x00a1b2 in region code, address 0x80a1b2",
        "  1 byte differs in 1 range, run ./t2k diff to list them",
    ]


def test_verify_rejects_a_reference_that_is_not_the_declared_artifact(
    tmp_path: Path, fake: Faker
) -> None:
    # Arrange
    declared = fake.binary(length=64)
    reference = tmp_path / "t2k.jag"
    reference.write_bytes(declared[:32])
    image = tmp_path / "t2k.rom"
    image.write_bytes(declared[:16])
    manifest = write_manifest(tmp_path, {"cartridge": entry_fields("t2k.jag", declared)})
    argv = ["verify", "--manifest", str(manifest), "--artifact", "cartridge"]

    # Act
    exit_code, stdout, stderr = run([*argv, "--reference", str(reference), str(image)])

    # Assert
    actual = Digests.of(declared[:32]).sha256
    expected = Digests.of(declared).sha256
    assert (exit_code, stdout) == (1, "")
    assert stderr == (
        f"t2kbuild: {reference} is not the t2k.jag the manifest declares: "
        f"sha256 {actual}, expected {expected}\n"
    )


def test_diff_lists_every_differing_range_and_exits_one(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    reference = tmp_path / "t2k.jag"
    reference.write_bytes(fake.binary(length=0x30000))
    changed = bytearray(reference.read_bytes())
    changed[0x2000] ^= 0x01
    changed[0x20090] ^= 0x01
    image = tmp_path / "t2k.rom"
    image.write_bytes(bytes(changed))
    manifest = write_manifest(
        tmp_path, {"cartridge": entry_fields("t2k.jag", reference.read_bytes())}
    )
    argv = ["diff", "--manifest", str(manifest), "--artifact", "cartridge"]

    # Act
    result = run([*argv, "--reference", str(reference), str(image)])

    # Assert
    assert result == (
        1,
        (
            f"{image}: 2 bytes differ from t2k.jag in 2 ranges\n"
            "  0x002000..0x002001  address 0x802000  1 byte  code\n"
            "  0x020090..0x020091  address 0x820090  1 byte  beasty3\n"
        ),
        "",
    )


def test_diff_reports_an_identical_image_and_exits_zero(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=256)
    reference = tmp_path / "t2k.jag"
    reference.write_bytes(data)
    image = tmp_path / "t2k.rom"
    image.write_bytes(data)
    manifest = write_manifest(tmp_path, {"cartridge": entry_fields("t2k.jag", data)})
    argv = ["diff", "--manifest", str(manifest), "--artifact", "cartridge"]

    # Act
    result = run([*argv, "--reference", str(reference), str(image)])

    # Assert
    assert result == (0, f"{image}: no differences from t2k.jag\n", "")


def test_verify_names_the_missing_build_output(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    manifest = write_manifest(
        tmp_path, {"cartridge": entry_fields("t2k.jag", fake.binary(length=8))}
    )
    image = tmp_path / "build" / "t2k.rom"
    argv = ["verify", "--manifest", str(manifest), "--artifact", "cartridge", str(image)]

    # Act
    result = run(argv)

    # Assert
    assert result == (1, "", f"t2kbuild: {image} not found, run ./t2k build\n")


def test_cartridge_names_a_missing_rom_header(tmp_path: Path) -> None:
    # Arrange
    header = tmp_path / "romheader.bin"
    argv = ["cartridge", "--header", str(header), "--linked", "x", "--output", "y"]

    # Act
    result = run(argv)

    # Assert
    assert result == (1, "", f"t2kbuild: {header} not found\n")


def test_cartridge_names_the_linked_file_that_is_not_coff(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    header = tmp_path / "romheader.bin"
    header.write_bytes(fake.binary(length=8192))
    linked = tmp_path / "t2000.abs"
    linked.write_bytes(encode_coff(fake.binary(length=16), b"", magic=0x0107))
    output = tmp_path / "t2k.rom"
    argv = ["cartridge", "--header", str(header), "--linked", str(linked), "--output", str(output)]

    # Act
    result = run(argv)

    # Assert
    message = f"t2kbuild: {linked}: not an rln COFF file: magic 0x0107, expected 0x0150\n"
    assert result == (1, "", message)
    assert not output.exists()


def test_digests_prints_every_digest_as_json(tmp_path: Path, fake: Faker) -> None:
    # Arrange
    data = fake.binary(length=40)
    path = tmp_path / "blob.bin"
    path.write_bytes(data)

    # Act
    exit_code, stdout, stderr = run(["digests", str(path)])

    # Assert
    assert (exit_code, stderr) == (0, "")
    assert json.loads(stdout) == asdict(Digests.of(data))


def kcov_document(covered: str, total: str) -> str:
    entry = {"file": "/work/t2k", "covered_lines": covered, "total_lines": total}
    return json.dumps({"files": [entry]})


def test_kcov_gate_passes_full_line_coverage(tmp_path: Path) -> None:
    # Arrange
    report = tmp_path / "coverage.json"
    report.write_text(kcov_document("50", "50"), encoding="utf-8")

    # Act
    result = run(["kcov-gate", str(report)])

    # Assert
    assert result == (0, "/work/t2k: 50 of 50 lines covered\n", "")


def test_kcov_gate_fails_on_an_uncovered_line(tmp_path: Path) -> None:
    # Arrange
    report = tmp_path / "coverage.json"
    report.write_text(kcov_document("49", "50"), encoding="utf-8")

    # Act
    result = run(["kcov-gate", str(report)])

    # Assert
    assert result == (
        1,
        "/work/t2k: 49 of 50 lines covered\n",
        f"t2kbuild: {report}: line coverage is below 100 percent\n",
    )


def test_rejects_a_call_without_a_subcommand() -> None:
    # Arrange
    argv: list[str] = []

    # Act
    with pytest.raises(SystemExit) as attempt:
        run(argv)

    # Assert
    assert attempt.value.code == 2
