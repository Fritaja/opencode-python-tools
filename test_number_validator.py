import pytest

from number_validator import classify_number


@pytest.mark.parametrize(
    "number, expected",
    [
        (15, "positive"),
        (-8, "negative"),
        (0, "zero"),
        (3.5, "positive"),
        (-2.7, "negative"),
    ],
)
def test_classify_number(number, expected):
    assert classify_number(number) == expected
