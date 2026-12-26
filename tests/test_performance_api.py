from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.routes.performance import get_db
from app.market_data.repository import CandleRepository


client = TestClient(app)


@pytest.fixture
def mock_database(monkeypatch):
    candles = [
        SimpleNamespace(
            timestamp=i,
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


def test_performance_success(mock_database):
    response = client.get(
        "/api/v1/analytics/performance",
        params={
            "symbols": "BTCUSDT,ETHUSDT,SOLUSDT",
            "resolution": "60",
            "limit": 100,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["assets"]) == 3
    assert data["periods"] == 100
    assert data["best_performer"] == "BTCUSDT"
    assert data["worst_performer"] == "SOLUSDT"


def test_invalid_asset(mock_database):
    response = client.get(
        "/api/v1/analytics/performance",
        params={"symbols": "BTCUSDT,INVALID"},
    )

    assert response.status_code == 400


def test_empty_symbols(mock_database):
    response = client.get(
        "/api/v1/analytics/performance",
        params={"symbols": ""},
    )

    assert response.status_code == 400


def test_too_many_assets(mock_database):
    response = client.get(
        "/api/v1/analytics/performance",
        params={
            "symbols": (
                "BTCUSDT,ETHUSDT,SOLUSDT,"
                "BNBUSDT,XRPUSDT,ADAUSDT,BTCUSDT"
            ),
        },
    )

    # تکراری‌ها حذف می‌شوند؛ بنابراین ۶ دارایی معتبر است.
    assert response.status_code == 200


def test_invalid_limit():
    response = client.get(
        "/api/v1/analytics/performance",
        params={
            "symbols": "BTCUSDT,ETHUSDT",
            "limit": 1,
        },
    )

    assert response.status_code == 422