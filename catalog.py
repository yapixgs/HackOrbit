from datetime import *
import httpx

def get_catalogue():
    data = httpx.get("https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json").json()
    events_ongoing = []

    for event in data["limitedTime"]:
        if isinstance(event.get("deadline"), str):
            try :
                deadline = datetime.fromisoformat(event["deadline"])
                if deadline.tzinfo is not None and datetime.now(timezone.utc) <= deadline:
                    to_add = {"name" : event["name"], "website" : event["website"]}
                    events_ongoing.append(to_add)
            except ValueError:
                pass

    return events_ongoing