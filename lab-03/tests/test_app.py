import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as shop


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(shop, "DATABASE_URL", None)
    monkeypatch.setattr(shop, "COUNTER_FILE", tmp_path / "visits.txt")
    shop.app.testing = True
    return shop.app.test_client()


class FakeResponse:
    def __init__(self, body, status=200):
        self._body = body
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code}")

    def json(self):
        return self._body


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_data(as_text=True).strip() == "ok"


def test_ready_reports_file_store(client):
    body = client.get("/ready").get_json()
    assert body["ready"] is True
    assert body["store"].startswith("file:")


def test_visits_counts_up(client):
    first = client.get("/visits").get_json()["visits"]
    second = client.get("/visits").get_json()["visits"]
    assert first == 1
    assert second == first + 1


def test_unknown_route_is_404(client):
    assert client.get("/nope").status_code == 404


def test_price_returns_partner_data(client, monkeypatch):
    seen = {}

    def fake_get(url, timeout):
        seen["url"] = url
        return FakeResponse({"sku": "MK-II", "price": "1234.56", "currency": "UAH"})

    monkeypatch.setattr(shop.requests, "get", fake_get)
    r = client.get("/price/MK-II")
    assert r.status_code == 200
    assert r.get_json()["price"] == "1234.56"
    assert r.get_json()["currency"] == "UAH"
    assert seen["url"].endswith("/v1/catalog/MK-II")


def test_price_is_502_when_partner_is_down(client, monkeypatch):
    def boom(url, timeout):
        raise requests.ConnectionError("partner unreachable")

    monkeypatch.setattr(shop.requests, "get", boom)
    r = client.get("/price/MK-II")
    assert r.status_code == 502
    assert r.get_json()["error"] == "ConnectionError"


def test_price_is_502_when_partner_returns_error_status(client, monkeypatch):
    monkeypatch.setattr(shop.requests, "get", lambda url, timeout: FakeResponse({}, status=500))
    assert client.get("/price/MK-II").status_code == 502