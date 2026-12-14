from datetime import *
import httpx

data = httpx.get("https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json").json()
events_actually = []

for categorie in data:
    print(categorie, len(data[categorie]))
print()

for event in data["limitedTime"]:
    if isinstance(event.get("deadline"), str):
        try :
            deadline = datetime.fromisoformat(event["deadline"])
            if deadline.tzinfo is not None and datetime.now(timezone.utc) <= deadline:
                events_actually.append(event["name"])
        except ValueError:
            pass

print(events_actually)