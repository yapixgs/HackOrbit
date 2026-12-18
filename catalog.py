from datetime import *

import httpx

ALLOWED_STATUSES = ("active", "upcoming")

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

def parse_deadline(deadline):
    try:
        format_date = datetime.fromisoformat(deadline)
    except ValueError:
        try:
            format_date = datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            return None
    if "T" not in deadline:
        format_date = format_date.replace(hour=23, minute=59, second=59)
    if format_date.tzinfo is None:
        final_date = format_date.replace(tzinfo=timezone.utc)
    else:
        final_date = format_date.astimezone(timezone.utc)
    return final_date

def get_catalogue():
    try :
        data = httpx.get("https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json").json()
    except httpx.RequestError :
        return None

    events = []
    events_without_deadline = []

    for event in data["limitedTime"]:
        if event.get("status") not in ALLOWED_STATUSES:
            continue
        if isinstance(event.get("deadline"), str) :
            deadline_parse = parse_deadline(event.get("deadline"))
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