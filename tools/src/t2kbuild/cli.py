import argparse
import json
from collections.abc import Callable, Sequence
from dataclasses import asdict
from pathlib import Path
from typing import TextIO

from t2kbuild.build_error import BuildError
from t2kbuild.cartridge import build_cartridge
from t2kbuild.coff import read_text_section
from t2kbuild.digests import Digests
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


def _verify(args: argparse.Namespace, stdout: TextIO) -> int:
    entry = Manifest.load(Path(args.manifest)).entry(args.artifact)
    path = Path(args.file)
    verdict = Verdict.of(entry, _read(path, BUILD_HINT))
    stdout.write(describe(verdict, path))
    return EXIT_OK if verdict.matched else EXIT_FAILURE


def _digests(args: argparse.Namespace, stdout: TextIO) -> int:
    digests = Digests.of(_read(Path(args.file), ""))
    stdout.write(json.dumps(asdict(digests), indent=2) + "\n")
    return EXIT_OK


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="t2kbuild")
    commands = parser.add_subparsers(required=True)
    cartridge = commands.add_parser("cartridge", help="prepend the rom header to the text section")
    cartridge.add_argument("--header", required=True)
    cartridge.add_argument("--linked", required=True)
    cartridge.add_argument("--output", required=True)
    cartridge.set_defaults(handler=_cartridge)
    verify = commands.add_parser("verify", help="compare a file with a manifest artifact")
    verify.add_argument("--manifest", required=True)
    verify.add_argument("--artifact", required=True)
    verify.add_argument("file")
    verify.set_defaults(handler=_verify)
    digests = commands.add_parser("digests", help="print size, crc32, md5, sha1 and sha256")
    digests.add_argument("file")
    digests.set_defaults(handler=_digests)
    return parser


def main(argv: Sequence[str], stdout: TextIO, stderr: TextIO) -> int:
    args = _parser().parse_args(argv)
    handler: Handler = args.handler
    try:
        return handler(args, stdout)
    except BuildError as error:
        stderr.write(f"t2kbuild: {error}\n")
        return EXIT_FAILURE
