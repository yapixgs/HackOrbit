from datetime import *

import httpx

ALLOWED_STATUSES = ("active", "upcoming")
YSWS_CATALOG_URL = "https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json"
HACKCLUB_EVENT_URL = "https://hackclub.com/api/v1/events"
STATUS_MAPPING = {
    "active" : "ongoing",
    "upcoming" : "upcoming",
    "ended" : "ended",
}

def format_date(date_to_parse, end_of_day=True):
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
        final_date = formatted_date.replace(tzinfo=timezone.utc)
    else:
        final_date = formatted_date.astimezone(timezone.utc)
    return final_date

def fetch_catalogue(url):
    try:
        response = httpx.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError):
        return None

def format_official_event(event):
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

def format_legacy_event(event):
    formatted_legacy_event = {
        "id": None,
        "slug": None,
        "name": event.get("name"),
        "description": event.get("description"),
        "url": event.get("website"),
        "start_date": None,
        "end_date": format_date(event.get("deadline")),
        "status": STATUS_MAPPING.get(event.get("status"), "unknown"),
        "format": None,
        "project_types": [],
        "slack_url": event.get("slack"),
        "slack_channel": event.get("slackChannel").removeprefix("#") if event.get("slackChannel") else None,
        "logo_url": None,
        "source": "legacy",
    }
    return formatted_legacy_event

def format_event(event, category, end_date=None):
    event_info = {"name" : event["name"],
                  "description" : event.get("description"),
                  "website" : event.get("website"),
                  "deadline" : end_date,
                  "status" : event.get("status"),
                  "category" : category,
                  "slack" : event.get("slack"),
                  "slackChannel" : event.get("slackChannel")
    }
    return event_info

def remove_duplicate_events(events):
    seen = set()
    unique_events = []
    for event in events:
        normalized_event_name = event["name"].strip().casefold()
        if normalized_event_name in seen:
            continue
        seen.add(normalized_event_name)
        unique_events.append(event)
    return unique_events

def get_all_events():
    official_data = fetch_catalogue(HACKCLUB_EVENT_URL)
    legacy_data = fetch_catalogue(YSWS_CATALOG_URL)
    if official_data is None and legacy_data is None:
        return None
    events = []
    if official_data is not None:
        official_data = [format_official_event(event) for event in official_data["data"]]
        events.extend(official_data)
    if legacy_data is not None:
        limited_time_events = [format_legacy_event(event) for event in legacy_data["limitedTime"]]
        indefinite_events = [format_legacy_event(event) for event in legacy_data["indefinite"]]
        events.extend(limited_time_events)
        events.extend(indefinite_events)
    return events

def get_catalogue():
    data = fetch_catalogue(YSWS_CATALOG_URL)
    if data is None:
        return None

    events = []
    events_without_deadline = []

    for event in data["limitedTime"]:
        if event.get("status") not in ALLOWED_STATUSES:
            continue
        if isinstance(event.get("deadline"), str) :
            deadline_parse = format_date(event.get("deadline"))
            if deadline_parse is not None and datetime.now(timezone.utc) <= deadline_parse:
                events.append(format_event(event, "limitedTime", deadline_parse))
        elif event.get("deadline") is None :
            events_without_deadline.append(format_event(event, "limitedTime"))

    def date_events(sort_event):
        return sort_event["deadline"]
    events.sort(key=date_events)

    events.extend(events_without_deadline)

    for event in data["indefinite"]:
        if event.get("status") not in ALLOWED_STATUSES:
            continue
        events.append(format_event(event, "indefinite"))


    return events