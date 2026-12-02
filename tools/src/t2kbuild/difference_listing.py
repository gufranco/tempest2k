from collections.abc import Sequence
from pathlib import Path

from t2kbuild.located_range import LocatedRange
from t2kbuild.plural import count_of


def _line(item: LocatedRange) -> str:
    return (
        f"  {item.span.start:#08x}..{item.span.end:#08x}  address {item.address:#08x}  "
        f"{count_of(item.span.size, 'byte', 'bytes')}  {item.region.name}\n"
    )


def list_differences(path: Path, filename: str, located: Sequence[LocatedRange]) -> str:
    if not located:
        return f"{path}: no differences from {filename}\n"
    total = sum(item.span.size for item in located)
    verb = "differs" if total == 1 else "differ"
    header = (
        f"{path}: {count_of(total, 'byte', 'bytes')} {verb} from {filename} in "
        f"{count_of(len(located), 'range', 'ranges')}\n"
    )
    return header + "".join(_line(item) for item in located)
