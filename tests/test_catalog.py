from datetime import UTC, datetime

import pytest

from catalog import format_date


def test_format_date_invalid() -> None:
    assert format_date("invalid-date") is None


def test_format_date_none() -> None:
    assert format_date(None) is None


def test_format_date_end_of_day() -> None:
    assert format_date("2026-12-25") == datetime(2026, 12, 25, 23, 59, 59, tzinfo=UTC)


def test_format_date_start_of_day() -> None:
    assert format_date("2026-12-25", end_of_day=False) == datetime(
        2026, 12, 25, 00, 00, 00, tzinfo=UTC
    )


@pytest.mark.parametrize(
    "date_string,expected",
    [
        ("2026-12-25T14:00:00+02:00", datetime(2026, 12, 25, 12, 0, tzinfo=UTC)),
        ("2026-12-25T10:00:00-05:00", datetime(2026, 12, 25, 15, 0, tzinfo=UTC)),
        ("2026-12-25T12:00:00Z", datetime(2026, 12, 25, 12, 0, tzinfo=UTC)),
    ],
)
def test_format_date_timezone(date_string: str, expected: datetime) -> None:
    assert format_date(date_string) == expected
