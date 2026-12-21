from datetime import UTC, datetime
from typing import Any

import httpx

type Event = dict[str, Any]

ALLOWED_STATUSES = ("ongoing", "upcoming")
YSWS_CATALOG_URL = (
    "https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json"
)
HACKCLUB_EVENT_URL = "https://hackclub.com/api/v1/events"
STATUS_MAPPING = {
    "active": "ongoing",
    "upcoming": "upcoming",
    "ended": "ended",
}


def format_date(date_to_parse: str | None, end_of_day: bool = True) -> datetime | None:
    """Convert a date string to a UTC datetime or return None if invalid."""
    if not isinstance(date_to_parse, str):
        return None
    try:
        formatted_date = datetime.fromisoformat(date_to_parse)
    except ValueError:
        try:
            formatted_date = datetime.strptime(date_to_parse, "%Y-%m-%d")
        except ValueError:
            return None
    if "T" not in date_to_parse and end_of_day:
        formatted_date = formatted_date.replace(hour=23, minute=59, second=59)
    if formatted_date.tzinfo is None:
        final_date = formatted_date.replace(tzinfo=UTC)
    else:
        final_date = formatted_date.astimezone(UTC)
    return final_date


def fetch_catalogue(url: str) -> dict[str, Any] | None:
    """Fetch JSON data from the given URL or return None on failure."""
    try:
        response = httpx.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError, ValueError:
        return None


def format_official_event(event: dict[str, Any]) -> Event:
    """Normalize an official event to the common event format."""
    formatted_official_event = {
        "id": event.get("id"),
        "slug": event.get("slug"),
        "name": event.get("name"),
        "description": event.get("description"),
        "url": event.get("url"),
        "start_date": format_date(event.get("startDate"), end_of_day=False),
        "end_date": format_date(event.get("endDate")),
        "status": event.get("status"),
        "format": event.get("format"),
        "project_types": event.get("projectTypes"),
        "slack_url": event.get("slackUrl"),
        "slack_channel": event.get("slackChannel"),
        "logo_url": event.get("logoUrl"),
        "source": "official",
    }
    return formatted_official_event


def format_legacy_event(event: dict[str, Any]) -> Event:
    """Normalize a legacy event to the common event format."""
    status = event.get("status")
    status = (
        STATUS_MAPPING.get(status, "unknown") if isinstance(status, str) else "unknown"
    )
    slack_channel = event.get("slackChannel")
    slack_channel = (
        slack_channel.removeprefix("#")
        if isinstance(slack_channel, str) and slack_channel
        else None
    )
    formatted_legacy_event = {
        "id": None,
        "slug": None,
        "name": event.get("name"),
        "description": event.get("description"),
        "url": event.get("website"),
        "start_date": None,
        "end_date": format_date(event.get("deadline")),
        "status": status,
        "format": None,
        "project_types": [],
        "slack_url": event.get("slack"),
        "slack_channel": slack_channel,
        "logo_url": None,
        "source": "legacy",
    }
    return formatted_legacy_event


def remove_duplicate_events(events: list[Event]) -> list[Event]:
    """Remove duplicate events and keep the first occurrence of each name."""
    seen = set()
    unique_events = []
    for event in events:
        normalized_event_name = event["name"].strip().casefold()
        if normalized_event_name in seen:
            continue
        seen.add(normalized_event_name)
        unique_events.append(event)
    return unique_events


def filter_events(events: list[Event]) -> list[Event]:
    """Keep ongoing and upcoming events that have not expired."""
    filtered_events = []
    now = datetime.now(UTC)
    for event in events:
        if event["status"] in ALLOWED_STATUSES and (
            event["end_date"] is None or now <= event["end_date"]
        ):
            filtered_events.append(event)
    return filtered_events


def get_all_events() -> list[Event] | None:
    """Fetch and merge events from both sources, returning None if both fail."""
    official_data = fetch_catalogue(HACKCLUB_EVENT_URL)
    legacy_data = fetch_catalogue(YSWS_CATALOG_URL)
    if official_data is None and legacy_data is None:
        return None
    events = []
    if official_data is not None:
        official_data = [
            format_official_event(event) for event in official_data["data"]
        ]
        events.extend(official_data)
    if legacy_data is not None:
        limited_time_events = [
            format_legacy_event(event) for event in legacy_data["limitedTime"]
        ]
        indefinite_events = [
            format_legacy_event(event) for event in legacy_data["indefinite"]
        ]
        events.extend(limited_time_events)
        events.extend(indefinite_events)
    return events


def get_catalogue() -> list[Event] | None:
    """Remove duplicates, filter events and sort them by deadline.

    Official events take precedence over legacy events with the same name.
    Events without a deadline are placed last.
    Return None if both sources are unavailable.
    """
    data = get_all_events()
    if data is None:
        return None
    data = remove_duplicate_events(data)
    events = filter_events(data)

    def date_events(sort_event: Event) -> datetime:
        """Return the sorting key based on the event deadline."""
        if sort_event["end_date"] is None:
            return datetime.max.replace(tzinfo=UTC)
        return sort_event["end_date"]

    events.sort(key=date_events)
    return events
