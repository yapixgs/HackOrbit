from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from catalog import Event, get_catalogue

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def main_page() -> FileResponse:
    """Serve the main HTML page of the dashboard."""
    return FileResponse("index.html")


@app.get("/events")
def get_events() -> list[Event]:
    """Return the event catalogue or raise an HTTP 503 error if unavailable."""
    catalogue = get_catalogue()
    if catalogue is None:
        raise HTTPException(
            status_code=503, detail="Event catalogue temporarily unavailable"
        )
    return catalogue
