from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_btc_risk_metrics():
    response = client.get("/api/v1/analytics/BTCUSDT/risk")

    assert response.status_code == 200

    data = response.json()

    assert data["symbol"] == "BTCUSDT"
    assert data["count"] >= 2

    metrics = data["risk_metrics"]

    assert "total_return_pct" in metrics
    assert "max_drawdown_pct" in metrics
    assert "current_drawdown_pct" in metrics
    assert "average_return_pct" in metrics
    assert "return_std_pct" in metrics
    assert "historical_volatility_pct" in metrics


def test_unknown_asset_risk():
    response = client.get("/api/v1/analytics/INVALID/risk")

    assert response.status_code == 400