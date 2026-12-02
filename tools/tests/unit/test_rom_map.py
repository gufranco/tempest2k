from itertools import pairwise

from t2kbuild.rom_map import CARTRIDGE_BASE, CARTRIDGE_SIZE, OUTSIDE_CARTRIDGE, ROM_REGIONS

TUNE_TABLE_BASE = 0x8D6800


def test_regions_cover_the_cartridge_without_gaps_or_overlaps() -> None:
    # Arrange
    spans = [region.span for region in ROM_REGIONS]

    # Act
    joins = [(left.end, right.start) for left, right in pairwise(spans)]

    # Assert
    assert (spans[0].start, spans[-1].end) == (0, 0x200000)
    assert all(end == start for end, start in joins)


def test_regions_name_every_part_of_the_retail_layout() -> None:
    # Arrange
    regions = ROM_REGIONS

    # Act
    names = [region.name for region in regions]

    # Assert
    assert names == [
        "header",
        "code",
        "beasty3",
        "beasty4",
        "beasty5",
        "beasty6",
        "beasty7",
        "beasty8",
        "tune table",
        "tune13",
        "tune7",
        "tune1",
        "tune3",
        "rave4",
        "tune5",
        "tune12",
        "padding before sample table",
        "sample table",
        "samples",
        "padding after samples",
    ]


def test_tunes_start_where_the_tune_table_in_images_sounds_points() -> None:
    # Arrange
    pointers = {
        "tune13": TUNE_TABLE_BASE + 0x100,
        "tune7": TUNE_TABLE_BASE + 0x18D2C,
        "tune1": TUNE_TABLE_BASE + 0x37A04,
        "tune3": TUNE_TABLE_BASE + 0x5BD7C,
        "rave4": TUNE_TABLE_BASE + 0x80B22,
        "tune5": TUNE_TABLE_BASE + 0x99D72,
        "tune12": TUNE_TABLE_BASE + 0xB0A50,
    }

    # Act
    starts = {
        region.name: CARTRIDGE_BASE + region.span.start
        for region in ROM_REGIONS
        if region.name in pointers
    }

    # Assert
    assert starts == pointers


def test_outside_region_starts_where_the_cartridge_ends() -> None:
    # Arrange
    region = OUTSIDE_CARTRIDGE

    # Act
    start = region.span.start

    # Assert
    assert (region.name, start, CARTRIDGE_SIZE) == ("outside the cartridge", 0x200000, 0x200000)
