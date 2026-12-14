from fastapi import FastAPI
from catalog import get_catalogue

app = FastAPI()

@app.get("/ongoing_events")
def site_get_catalogue():
    return get_catalogue()