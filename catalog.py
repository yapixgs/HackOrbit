from datetime import *
import httpx

data = httpx.get("https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json").json()

for categorie in data:
    print(categorie, len(data[categorie]))

for event in data["limitedTime"]:
    if isinstance(event.get("deadline"), str):
        print(event["name"],event["deadline"])
        try :
            print(datetime.fromisoformat(event["deadline"]))
        except ValueError :
            print("Error datetime format")
    else :
        print(event["name"])