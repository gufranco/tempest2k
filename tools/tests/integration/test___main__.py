import runpy
import sys
from pathlib import Path

import pytest
from faker import Faker


def test_module_entry_point_runs_the_cli_and_exits_with_its_code(
    tmp_path: Path, fake: Faker, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Arrange
    path = tmp_path / "blob.bin"
    path.write_bytes(fake.binary(length=4))
    monkeypatch.setattr(sys, "argv", ["t2kbuild", "digests", str(path)])

    # Act
    with pytest.raises(SystemExit) as attempt:
        runpy.run_module("t2kbuild", run_name="__main__")

    # Assert
    assert (attempt.value.code, '"size": 4' in capsys.readouterr().out) == (0, True)
