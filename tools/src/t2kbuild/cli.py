import argparse
import json
from collections.abc import Callable, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import TextIO

from t2kbuild.artifact_entry import ArtifactEntry
from t2kbuild.build_error import BuildError
from t2kbuild.cartridge import build_cartridge
from t2kbuild.coff import read_text_section
from t2kbuild.difference_listing import list_differences
from t2kbuild.difference_report import summarize
from t2kbuild.differences import find_differences
from t2kbuild.digests import Digests
from t2kbuild.kcov_report import load_kcov_report
from t2kbuild.locate import locate
from t2kbuild.manifest import Manifest
from t2kbuild.report import describe
from t2kbuild.verdict import Verdict

EXIT_OK = 0
EXIT_FAILURE = 1
BUILD_HINT = ", run ./t2k build"

type Handler = Callable[[argparse.Namespace, TextIO], int]


def _read(path: Path, hint: str) -> bytes:
    try:
        return path.read_bytes()
    except FileNotFoundError as error:
        message = f"{path} not found{hint}"
        raise BuildError(message) from error


def _text_section(path: Path) -> bytes:
    image = _read(path, BUILD_HINT)
    try:
        return read_text_section(image)
    except BuildError as error:
        message = f"{path}: {error}"
        raise BuildError(message) from error


def _cartridge(args: argparse.Namespace, stdout: TextIO) -> int:
    header = _read(Path(args.header), "")
    image = build_cartridge(header, _text_section(Path(args.linked)))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(image)
    stdout.write(f"{output}: wrote {len(image)} bytes\n")
    return EXIT_OK


def _reference(path: Path, entry: ArtifactEntry) -> bytes:
    data = _read(path, "")
    actual = Digests.of(data).sha256
    if actual != entry.digests.sha256:
        message = (
            f"{path} is not the {entry.filename} the manifest declares: "
            f"sha256 {actual}, expected {entry.digests.sha256}"
        )
        raise BuildError(message)
    return data


def _entry(args: argparse.Namespace) -> ArtifactEntry:
    return Manifest.load(Path(args.manifest)).entry(args.artifact)


def _verify(args: argparse.Namespace, stdout: TextIO) -> int:
    entry = _entry(args)
    reference = None if args.reference is None else _reference(Path(args.reference), entry)
    path = Path(args.file)
    data = _read(path, BUILD_HINT)
    verdict = Verdict.of(entry, data)
    stdout.write(describe(verdict, path))
    if verdict.matched:
        return EXIT_OK
    if reference is not None:
        stdout.write(summarize(locate(find_differences(reference, data))))
    return EXIT_FAILURE


def _diff(args: argparse.Namespace, stdout: TextIO) -> int:
    entry = _entry(args)
    reference = _reference(Path(args.reference), entry)
    path = Path(args.file)
    located = locate(find_differences(reference, _read(path, BUILD_HINT)))
    stdout.write(list_differences(path, entry.filename, located))
    return EXIT_FAILURE if located else EXIT_OK


def _digests(args: argparse.Namespace, stdout: TextIO) -> int:
    digests = Digests.of(_read(Path(args.file), ""))
    stdout.write(json.dumps(asdict(digests), indent=2) + "\n")
    return EXIT_OK


def _kcov_gate(args: argparse.Namespace, stdout: TextIO) -> int:
    path = Path(args.report)
    report = load_kcov_report(path)
    stdout.writelines(
        f"{item.file}: {item.covered} of {item.total} lines covered\n" for item in report
    )
    if not all(item.complete for item in report):
        message = f"{path}: line coverage is below 100 percent"
        raise BuildError(message)
    return EXIT_OK


def _add_target(parser: argparse.ArgumentParser, *, reference_required: bool) -> None:
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--artifact", required=True)
    parser.add_argument("--reference", required=reference_required)
    parser.add_argument("file")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="t2kbuild")
    commands = parser.add_subparsers(required=True)
    cartridge = commands.add_parser("cartridge", help="prepend the rom header to the text section")
    cartridge.add_argument("--header", required=True)
    cartridge.add_argument("--linked", required=True)
    cartridge.add_argument("--output", required=True)
    cartridge.set_defaults(handler=_cartridge)
    verify = commands.add_parser("verify", help="compare a file with a manifest artifact")
    _add_target(verify, reference_required=False)
    verify.set_defaults(handler=_verify)
    diff = commands.add_parser("diff", help="list every byte range that differs from a reference")
    _add_target(diff, reference_required=True)
    diff.set_defaults(handler=_diff)
    digests = commands.add_parser("digests", help="print size, crc32, md5, sha1 and sha256")
    digests.add_argument("file")
    digests.set_defaults(handler=_digests)
    kcov_gate = commands.add_parser("kcov-gate", help="fail unless kcov covered every line")
    kcov_gate.add_argument("report")
    kcov_gate.set_defaults(handler=_kcov_gate)
    return parser


def main(argv: Sequence[str], stdout: TextIO, stderr: TextIO) -> int:
    args = _parser().parse_args(argv)
    handler: Handler = args.handler
    try:
        return handler(args, stdout)
    except BuildError as error:
        stderr.write(f"t2kbuild: {error}\n")
        return EXIT_FAILURE
