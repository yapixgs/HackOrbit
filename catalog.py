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
            try :
                deadline = datetime.fromisoformat(event["deadline"])
                if deadline.tzinfo is not None and datetime.now(timezone.utc) <= deadline:
                    events.append(format_event(event, "limitedTime", deadline))
            except ValueError:
                pass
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