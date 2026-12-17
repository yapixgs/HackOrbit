from fastapi import FastAPI, HTTPException
from catalog import get_catalogue
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()


app.mount("/static", StaticFiles(directory="static"), name="static")
@app.get("/")
def main_page():
    return FileResponse("index.html")

@app.get("/events")
def get_events():
    catalogue = get_catalogue()

    if catalogue is None:
        raise HTTPException(
            status_code=503,
            detail="Event catalogue temporarily unavailable"
        )

    return catalogue