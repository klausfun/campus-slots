import pytest

from domain import Booking, InvalidBooking, parse_booking, parse_day
from test_app import SLOT


@pytest.mark.parametrize(
    "value", ["2026-02-29", "20261214", "2026-1-01", "0000-01-01", None, 2026]
)
def test_invalid_day(value):
    with pytest.raises(InvalidBooking):
        parse_day(value)


@pytest.mark.parametrize(
    "changes",
    [
        {"start": "09:15"},
        {"start": "09:75"},
        {"end": "10:10"},
        {"start": "10:00"},
        {"end": "08:30"},
        {"title": "x" * 81},
        {"title": " "},
        {"title": 35},
        {"room": []},
        {"room": "X"},
    ],
)
def test_invalid_booking(changes):
    with pytest.raises(InvalidBooking):
        parse_booking(SLOT | changes)


def test_leap_day_and_trim():
    data = dict(SLOT, day="2028-02-29", title="  " + "т" * 80)
    assert parse_booking(data) == Booking(**dict(data, title="т" * 80))


def test_non_object():
    with pytest.raises(InvalidBooking):
        parse_booking([])
