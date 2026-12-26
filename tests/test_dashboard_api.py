from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.routes.dashboard import get_db
from app.market_data.repository import CandleRepository


client = TestClient(app)


@pytest.fixture
def mock_database(monkeypatch):
    candles = [
        SimpleNamespace(
            timestamp=i * 3600,
            close=100 + i * 0.5,
        )
        for i in range(1, 101)
    ]

    def mock_get_candles(self, symbol, resolution, limit):
        return candles[-limit:]

    monkeypatch.setattr(
        CandleRepository,
        "get_candles",
        mock_get_candles,
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        lambda: None,
    )

    yield

    app.dependency_overrides.pop(get_db, None)


def test_dashboard_success(mock_database):
    response = client.get(
        "/api/v1/dashboard/overview",
        params={"resolution": "60", "limit": 100},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["assets_count"] == 6
    assert data["available_assets"] == 6
    assert len(data["assets"]) == 6


def test_dashboard_asset_data(mock_database):
    response = client.get("/api/v1/dashboard/overview")

    btc = response.json()["assets"]["BTCUSDT"]

    assert btc["status"] == "ok"
    assert btc["last_price"] > 0
    assert btc["count"] == 100
    assert btc["rsi_14"] is not None


def test_dashboard_invalid_limit():
    response = client.get(
        "/api/v1/dashboard/overview",
        params={"limit": 1},
    )

    assert response.status_code == 400


def test_dashboard_maximum_limit():
    response = client.get(
        "/api/v1/dashboard/overview",
        params={"limit": 1001},
    )

    assert response.status_code == 400