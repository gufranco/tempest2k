from t2kbuild.build_error import BuildError

COFF_MAGIC = 0x0150
TEXT_SECTION_NAME = b".text"
FILE_HEADER_SIZE = 20
SECTION_HEADER_SIZE = 40
SECTION_NAME_SIZE = 8
SECTION_COUNT_OFFSET = 2
OPTIONAL_SIZE_OFFSET = 16
SECTION_SIZE_OFFSET = 16
SECTION_DATA_OFFSET = 20


def _require(image: bytes, offset: int, size: int, what: str) -> None:
    end = offset + size
    if end > len(image):
        message = (
            f"truncated {what} at offset {offset:#x}: needs {end} bytes, file has {len(image)}"
        )
        raise BuildError(message)


def _u16(image: bytes, offset: int) -> int:
    return int.from_bytes(image[offset : offset + 2], "big")


def _u32(image: bytes, offset: int) -> int:
    return int.from_bytes(image[offset : offset + 4], "big")


def _section_bytes(image: bytes, offset: int, size: int) -> bytes:
    _require(image, offset, size, f"{TEXT_SECTION_NAME.decode()} section")
    return image[offset : offset + size]


def _check_magic(image: bytes) -> None:
    _require(image, 0, FILE_HEADER_SIZE, "file header")
    magic = _u16(image, 0)
    if magic != COFF_MAGIC:
        message = f"not an rln COFF file: magic {magic:#06x}, expected {COFF_MAGIC:#06x}"
        raise BuildError(message)


def read_text_section(image: bytes) -> bytes:
    _check_magic(image)
    sections = _u16(image, SECTION_COUNT_OFFSET)
    first = FILE_HEADER_SIZE + _u16(image, OPTIONAL_SIZE_OFFSET)
    for index in range(sections):
        header = first + index * SECTION_HEADER_SIZE
        _require(image, header, SECTION_HEADER_SIZE, f"section header {index}")
        name = image[header : header + SECTION_NAME_SIZE].rstrip(b"\0")
        if name == TEXT_SECTION_NAME:
            size = _u32(image, header + SECTION_SIZE_OFFSET)
            return _section_bytes(image, _u32(image, header + SECTION_DATA_OFFSET), size)
    message = f"no {TEXT_SECTION_NAME.decode()} section among {sections} sections"
    raise BuildError(message)
