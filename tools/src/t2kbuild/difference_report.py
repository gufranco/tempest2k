from collections.abc import Sequence

from t2kbuild.located_range import LocatedRange
from t2kbuild.plural import count_of


def summarize(located: Sequence[LocatedRange]) -> str:
    if not located:
        return ""
    first = located[0]
    total = sum(item.span.size for item in located)
    verb = "differs" if total == 1 else "differ"
    return (
        f"  first difference at offset {first.span.start:#08x} in region {first.region.name}, "
        f"address {first.address:#08x}\n"
        f"  {count_of(total, 'byte', 'bytes')} {verb} in "
        f"{count_of(len(located), 'range', 'ranges')}, run ./t2k diff to list them\n"
    )
