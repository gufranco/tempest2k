import struct

RLN_MAGIC = 0x0150
AOUT_OPTIONAL_HEADER_SIZE = 28
FILE_HEADER_SIZE = 20
SECTION_HEADER_SIZE = 40


def encode_coff(
    text: bytes,
    data: bytes,
    *,
    magic: int = RLN_MAGIC,
    optional_size: int = AOUT_OPTIONAL_HEADER_SIZE,
    text_name: bytes = b".text",
) -> bytes:
    names = (text_name, b".data", b".bss")
    headers_end = FILE_HEADER_SIZE + optional_size + SECTION_HEADER_SIZE * len(names)
    sizes = (len(text), len(data), 0)
    offsets = (headers_end, headers_end + len(text), headers_end + len(text) + len(data))
    file_header = struct.pack(">HHIIIHH", magic, len(names), 0, offsets[2], 0, optional_size, 3)
    sections = b"".join(
        struct.pack(">8sIIIIIIHHI", name, 0, 0, size, offset, 0, 0, 0, 0, 0)
        for name, size, offset in zip(names, sizes, offsets, strict=True)
    )
    return file_header + bytes(optional_size) + sections + text + data
