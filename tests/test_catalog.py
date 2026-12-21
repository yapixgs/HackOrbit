from datetime import UTC, datetime
from typing import Any

import pytest

from catalog import (
    filter_events,
    format_date,
    format_legacy_event,
    format_official_event,
    remove_duplicate_events,
)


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


@pytest.fixture
def sample_official_event() -> dict[str, Any]:
    event = {
        "id": 1,
        "slug": "test-event",
        "name": "Test event",
        "description": "A test event",
        "url": "https://example.com",
        "startDate": "2026-01-01",
        "endDate": "2026-12-31",
        "status": "ongoing",
        "format": "online",
        "projectTypes": ["website", "game"],
        "slackUrl": "https://example.com/slack",
        "slackChannel": "test-event",
        "logoUrl": "https://example.com/logo.png",
    }
    return event


def test_format_official_event(sample_official_event: dict[str, Any]) -> None:
    event = format_official_event(sample_official_event)
    assert event["name"] == "Test event"
    assert event["source"] == "official"
    assert event["project_types"] == ["website", "game"]


@pytest.fixture
def sample_legacy_event() -> dict[str, Any]:
    event = {
        "name": "Legacy event",
        "description": "A legacy event",
        "website": "https://example.com",
        "deadline": "2026-12-31",
        "status": "active",
        "slack": "https://example.com/slack",
        "slackChannel": "#legacy-event",
    }
    return event


def test_format_legacy_event(sample_legacy_event: dict[str, Any]) -> None:
    event = format_legacy_event(sample_legacy_event)
    assert event["name"] == "Legacy event"
    assert event["source"] == "legacy"
    assert event["status"] == "ongoing"
    assert event["slack_channel"] == "legacy-event"
    assert event["url"] == "https://example.com"
    assert event["logo_url"] is None


def test_remove_duplicate_events(
    sample_official_event: dict[str, Any], sample_legacy_event: dict[str, Any]
) -> None:
    official_event = format_official_event(sample_official_event)
    legacy_event = format_legacy_event(sample_legacy_event)
    legacy_event["name"] = " TEST EVENT "
    events = remove_duplicate_events([official_event, legacy_event])
    assert len(events) == 1
    assert events[0]["source"] == "official"


@pytest.mark.parametrize(
    "status,end_date,expected",
    [
        ("ongoing", None, 1),
        ("upcoming", None, 1),
        ("ended", None, 0),
        ("unknown", None, 0),
        ("ongoing", datetime(2020, 1, 1, tzinfo=UTC), 0),
    ],
)
def test_filter_events(
    status: str,
    end_date: datetime | None,
    expected: int,
    sample_official_event: dict[str, Any],
) -> None:
    event = format_official_event(sample_official_event)
    event["status"] = status
    event["end_date"] = end_date
    events = filter_events([event])
    assert len(events) == expected
