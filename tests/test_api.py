import os

from fastapi.testclient import TestClient

from src.api import app

client = TestClient(app)
HEADERS = {"X-API-Key": os.getenv("API_KEY")}


def test_health():
    assert client.get("/health").status_code == 200


def test_search_without_key():
    r = client.post("/search", json={"query": "RTI"})
    assert r.status_code == 401


def test_search_works():
    r = client.post("/search", json={"query": "How to file an RTI request?"}, headers=HEADERS)
    assert r.status_code == 200
    assert "results" in r.json()


def test_top_k_too_big():
    r = client.post("/search", json={"query": "RTI", "top_k": 50}, headers=HEADERS)
    assert r.status_code == 422


def test_unsupported_file():
    r = client.post("/documents", files={"file": ("a.exe", b"abc")}, headers=HEADERS)
    assert r.status_code == 415


def test_empty_file():
    r = client.post("/documents", files={"file": ("a.txt", b"")}, headers=HEADERS)
    assert r.status_code == 400
