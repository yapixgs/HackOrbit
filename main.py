from fastapi import FastAPI, HTTPException
from catalog import get_catalogue
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
def main_page():
    return FileResponse("index.html")

@app.get("/ongoing_events")
def site_get_catalogue():
    catalogue = get_catalogue()

    if catalogue is None:
        raise HTTPException(
            status_code=503,
            detail="Event catalogue temporarily unavailable"
        )

    return catalogue