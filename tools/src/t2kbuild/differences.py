from collections.abc import Iterator
from itertools import groupby

from t2kbuild.byte_range import ByteRange

CHUNK_SIZE = 4096


def _differing_offsets(expected: bytes, actual: bytes) -> Iterator[int]:
    common = min(len(expected), len(actual))
    for chunk in range(0, common, CHUNK_SIZE):
        end = min(chunk + CHUNK_SIZE, common)
        if expected[chunk:end] != actual[chunk:end]:
            yield from (
                offset for offset in range(chunk, end) if expected[offset] != actual[offset]
            )
    yield from range(common, max(len(expected), len(actual)))


def find_differences(expected: bytes, actual: bytes) -> tuple[ByteRange, ...]:
    runs = groupby(
        enumerate(_differing_offsets(expected, actual)),
        key=lambda pair: pair[1] - pair[0],
    )
    return tuple(
        ByteRange(start=run[0][1], end=run[-1][1] + 1) for run in (list(group) for _, group in runs)
    )
