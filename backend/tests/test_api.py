"""Тесты FastAPI-бэкенда, парсера, графа знаний и RAG."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_list_recipes_and_filters():
    resp = client.get("/api/recipes")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 10
    first = data[0]
    assert "timeMinutes" in first
    assert "ingredients" in first
    assert "steps" in first

    italian = client.get("/api/recipes", params={"cuisine": "итальянская"}).json()
    assert {r["id"] for r in italian} == {"pasta-karbonara", "kapreze"}

    quick_veg = client.get(
        "/api/recipes", params={"diet": "вегетарианская", "max_time": 15}
    ).json()
    assert {r["id"] for r in quick_veg} == {"omelette", "kapreze", "guakamole"}


def test_get_recipe_and_related():
    resp = client.get("/api/recipes/pasta-karbonara")
    assert resp.status_code == 200
    recipe = resp.json()
    assert recipe["name"] == "Паста карбонара"
    assert recipe["timeMinutes"] == 25
    assert len(recipe["steps"]) >= 4

    rel = client.get("/api/recipes/pasta-karbonara/related")
    assert rel.status_code == 200
    assert len(rel.json()) > 0

    missing = client.get("/api/recipes/nonexistent-dish")
    assert missing.status_code == 404


def test_meta_endpoint():
    resp = client.get("/api/meta")
    assert resp.status_code == 200
    meta = resp.json()
    assert "итальянская" in meta["cuisines"]
    assert "вегетарианская" in meta["diets"]
    assert "яйца" in meta["ingredients"]


def test_ask_endpoint_fallback_and_validation(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    empty = client.post("/api/ask", json={"query": "   "})
    assert empty.status_code == 400

    resp = client.post("/api/ask", json={"query": "красный суп со свёклой и говядиной"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["answer"]
    assert len(body["sources"]) >= 1


def test_cors_headers():
    resp = client.options(
        "/api/recipes",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"
