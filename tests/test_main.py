import pytest
from fastapi.testclient import TestClient

import catalog
import main

client = TestClient(main.app)


def test_homepage() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "HackOrbit" in response.text


def test_events_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(catalog, "get_all_events", list)
    response = client.get("/events")
    assert response.status_code == 200
    assert response.json() == []


def test_events_unavailable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(catalog, "fetch_catalogue", lambda url: None)
    response = client.get("/events")
    assert response.status_code == 503
    assert response.json() == {"detail": "Event catalogue temporarily unavailable"}


def test_events_available(monkeypatch: pytest.MonkeyPatch) -> None:
    events = [{"name": "Orbit", "status": "ongoing", "end_date": None}]
    monkeypatch.setattr(catalog, "get_all_events", lambda: events)
    response = client.get("/events")
    assert response.status_code == 200
    assert response.json() == events
