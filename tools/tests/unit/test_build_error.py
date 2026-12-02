from t2kbuild.build_error import BuildError


def test_carries_its_message_and_is_an_exception() -> None:
    # Arrange
    message = "rom header is 10 bytes, expected 8192"

    # Act
    error = BuildError(message)

    # Assert
    assert isinstance(error, Exception)
    assert str(error) == message
