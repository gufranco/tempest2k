import io
from pathlib import Path

from faker import Faker

from t2kbuild.cli import main

REPOSITORY = Path(__file__).resolve().parents[3]
RETAIL = REPOSITORY / "orig" / "t2k.jag"
MANIFEST = REPOSITORY / "artifacts.manifest.json"
CODE_START = 0x2000
CODE_END = 0x20090
CARTRIDGE_BASE = 0x800000


def test_a_changed_code_byte_fails_with_its_offset_region_and_address(
    tmp_path: Path, fake: Faker
) -> None:
    # Arrange
    offset = fake.random_int(min=CODE_START, max=CODE_END - 1)
    changed = bytearray(RETAIL.read_bytes())
    changed[offset] ^= 0x01
    image = tmp_path / "t2k.rom"
    image.write_bytes(bytes(changed))
    stdout = io.StringIO()
    argv = ["verify", "--manifest", str(MANIFEST), "--artifact", "cartridge"]

    # Act
    exit_code = main([*argv, "--reference", str(RETAIL), str(image)], stdout, io.StringIO())

    # Assert
    address = CARTRIDGE_BASE + offset
    assert exit_code == 1
    assert stdout.getvalue().splitlines()[-2:] == [
        f"  first difference at offset {offset:#08x} in region code, address {address:#08x}",
        "  1 byte differs in 1 range, run ./t2k diff to list them",
    ]
