from pathlib import Path

from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.digests import Digests
from t2kbuild.report import describe
from t2kbuild.verdict import Verdict

ABC_SHA256 = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_describes_a_match_with_the_deciding_digest() -> None:
    # Arrange
    entry = ArtifactEntry(key="cartridge", filename="t2k.jag", digests=Digests.of(b"abc"))
    verdict = Verdict.of(entry, b"abc")

    # Act
    text = describe(verdict, Path("build/t2k.rom"))

    # Assert
    assert text == f"build/t2k.rom: MATCH cartridge t2k.jag sha256 {ABC_SHA256}\n"


def test_describes_a_mismatch_field_by_field() -> None:
    # Arrange
    entry = ArtifactEntry(key="cartridge", filename="t2k.jag", digests=Digests.of(b"abc"))
    verdict = Verdict.of(entry, b"ab")

    # Act
    text = describe(verdict, Path("build/t2k.rom"))

    # Assert
    assert text == (
        "build/t2k.rom: DIFFERS from cartridge t2k.jag\n"
        "  size: expected 3, got 2\n"
        "  crc32: expected 352441c2, got 9e83486d\n"
        "  md5: expected 900150983cd24fb0d6963f7d28e17f72, got 187ef4436122d1cc2f40dc2b92f0eba0\n"
        "  sha1: expected a9993e364706816aba3e25717850c26c9cd0d89d, "
        "got da23614e02469a0d7c7bd1bdab5c9c474b1904dc\n"
        f"  sha256: expected {ABC_SHA256}, "
        "got fb8e20fc2e4c3f248c60c39bd652f3c1347298bb977b8b4d5903b85055620603\n"
    )
