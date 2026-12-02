import pytest

from t2kbuild.plural import count_of


@pytest.mark.parametrize(
    ("amount", "expected"), [(0, "0 bytes"), (1, "1 byte"), (2, "2 bytes"), (33, "33 bytes")]
)
def test_picks_the_singular_only_for_one(amount: int, expected: str) -> None:
    # Arrange
    words = ("byte", "bytes")

    # Act
    text = count_of(amount, *words)

    # Assert
    assert text == expected
