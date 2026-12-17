from datetime import *
import httpx

def get_catalogue():
    try :
        data = httpx.get("https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json").json()
    except httpx.RequestError :
        return None
    events_ongoing = []

    for event in data["limitedTime"]:
        if isinstance(event.get("deadline"), str):
            try :
                deadline = datetime.fromisoformat(event["deadline"])
                if deadline.tzinfo is not None and datetime.now(timezone.utc) <= deadline:
                    to_add = {"name" : event["name"], "website" : event["website"], "deadline" : deadline}
                    events_ongoing.append(to_add)
            except ValueError:
                pass

    def date_events(event):
        return event["deadline"]
    events_ongoing.sort(key=date_events)

    for event in data["indefinite"]:
        if event["status"] == "active":
            to_add = {"name" : event["name"], "website" : event["website"], "deadline" : None}
            events_ongoing.append(to_add)


    return events_ongoing