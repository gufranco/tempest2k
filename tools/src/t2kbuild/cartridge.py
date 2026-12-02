from t2kbuild.build_error import BuildError

ROM_HEADER_SIZE = 0x2000


def build_cartridge(header: bytes, text: bytes) -> bytes:
    if len(header) != ROM_HEADER_SIZE:
        message = f"rom header is {len(header)} bytes, expected {ROM_HEADER_SIZE}"
        raise BuildError(message)
    return header + text
