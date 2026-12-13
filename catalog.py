import httpx

data = httpx.get("https://raw.githubusercontent.com/hackclub/YSWS-Catalog/main/api.json").json()

for categories in data:
    print(categories,len(data[categories]))