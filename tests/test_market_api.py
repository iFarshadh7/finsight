from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_assets():
    response = client.get("/api/v1/market/assets")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 6
    assert "BTCUSDT" in [asset["symbol"] for asset in data]


def test_get_btc_candles():
    response = client.get(
        "/api/v1/market/candles/BTCUSDT"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["symbol"] == "BTCUSDT"
    assert data["count"] > 0
    assert len(data["data"]) == data["count"]


def test_unknown_asset():
    response = client.get(
        "/api/v1/market/candles/UNKNOWN"
    )

    assert response.status_code == 404