from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.routes.correlation import get_db
from app.market_data.repository import CandleRepository


client = TestClient(app)


@pytest.fixture
def mock_database(monkeypatch):
    candles = [
        SimpleNamespace(
            timestamp=i,
            close=100 + i * (1 + i % 3 * 0.01),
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

def test_correlation_success(mock_database):
    response = client.get(
        "/api/v1/analytics/correlation",
        params={
            "symbols": "BTCUSDT,ETHUSDT,SOLUSDT",
            "resolution": "60",
            "limit": 100,
            "method": "pearson",
            "min_periods": 20,
        },
    )

    print("\nSTATUS:", response.status_code)
    print("BODY:", response.text)

    assert response.status_code == 200, (
    f"Status: {response.status_code} | Response: {response.text}"
    )


def test_invalid_asset(mock_database):
    response = client.get(
        "/api/v1/analytics/correlation",
        params={"symbols": "BTCUSDT,INVALID"},
    )

    assert response.status_code == 400


def test_insufficient_assets(mock_database):
    response = client.get(
        "/api/v1/analytics/correlation",
        params={"symbols": "BTCUSDT"},
    )

    assert response.status_code == 400


def test_invalid_method(mock_database):
    response = client.get(
        "/api/v1/analytics/correlation",
        params={
            "symbols": "BTCUSDT,ETHUSDT",
            "method": "invalid",
        },
    )

    assert response.status_code == 400