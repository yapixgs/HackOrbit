from fastapi import FastAPI
from catalog import get_catalogue
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
def main_page():
    return FileResponse("index.html")

@app.get("/ongoing_events")
def site_get_catalogue():
    return get_catalogue()