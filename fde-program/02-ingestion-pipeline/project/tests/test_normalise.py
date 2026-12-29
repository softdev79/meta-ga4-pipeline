from datetime import datetime

import pytest
from hypothesis import given
from hypothesis import strategies as st

from meridian_ingest.normalise import DATE_FORMATS, parse_date, parse_paise, parse_status


@pytest.mark.parametrize("text, expected", [
    ("2026-11-02 14:05:00", datetime(2026, 11, 2, 14, 5)),
    ("02/11/2026 14:05", datetime(2026, 11, 2, 14, 5)),   # Indian order: day first, not month first
    ("02-NOV-2026 14:05", datetime(2026, 11, 2, 14, 5)),
    ("20261102140500", datetime(2026, 11, 2, 14, 5)),
    ("  2026-11-02 14:05:00 ", datetime(2026, 11, 2, 14, 5)),
])
def test_all_four_legacy_date_styles(text, expected):
    assert parse_date(text) == expected


@pytest.mark.parametrize("text", ["00/00/0000", "", "31/02/2026 10:00", None, "yesterday"])
def test_impossible_dates_are_refused_not_guessed(text):
    with pytest.raises(ValueError, match="unreadable date"):
        parse_date(text)


@pytest.mark.parametrize("text, paise", [
    ("1299.00", 129900), ("Rs. 1,299.00", 129900), ("₹1,299.00", 129900), ("   1299.00 ", 129900),
    ("0", 0), ("4.35", 435), (1299, 129900), ("Rs 12,34,567.50", 123456750),
])
def test_money_styles(text, paise):
    assert parse_paise(text) == paise


@pytest.mark.parametrize("text", ["", None, "free", "12.345", "1.2.3"])
def test_bad_money_is_refused(text):
    with pytest.raises(ValueError):
        parse_paise(text)


@pytest.mark.parametrize("text, status", [("New ", "placed"), ("shp", "shipped"), ("CXL", "cancelled"), ("R", "returned")])
def test_status_codes(text, status):
    assert parse_status(text) == status


def test_unknown_status_names_the_value():
    with pytest.raises(ValueError, match="'XX'"):
        parse_status("XX")


# Property tests: instead of a few examples, state a rule and let Hypothesis try to break it with hundreds of inputs.
@given(st.integers(min_value=0, max_value=10**11))
def test_money_survives_a_round_trip_in_every_style(paise):
    rupees = f"{paise // 100}.{paise % 100:02d}"
    grouped = f"{paise // 100:,}.{paise % 100:02d}"
    assert parse_paise(rupees) == parse_paise(f"Rs. {grouped}") == parse_paise(f"₹{grouped}") == paise


@given(st.datetimes(min_value=datetime(2000, 1, 1), max_value=datetime(2099, 12, 31)), st.sampled_from(DATE_FORMATS))
def test_dates_survive_a_round_trip_in_every_style(moment, style):
    moment = moment.replace(second=0, microsecond=0)
    assert parse_date(moment.strftime(style).upper()) == moment
