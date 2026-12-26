import pandas as pd
import pytest

from app.analytics.portfolio import (
    calculate_portfolio_returns,
    calculate_portfolio_metrics,
)


def test_portfolio_returns():
    prices = pd.DataFrame({
        "BTCUSDT": [100, 110, 121],
        "ETHUSDT": [100, 105, 110.25],
    })

    weights = {"BTCUSDT": 0.5, "ETHUSDT": 0.5}

    result = calculate_portfolio_returns(prices, weights)

    assert len(result) == 2
    assert result.iloc[0] == pytest.approx(0.075)


def test_portfolio_metrics():
    returns = pd.Series([0.1, -0.05, 0.1])

    metrics = calculate_portfolio_metrics(returns)

    assert metrics["total_return_pct"] == pytest.approx(14.95)
    assert metrics["max_drawdown_pct"] < 0


def test_invalid_weights():
    prices = pd.DataFrame({
        "BTCUSDT": [100, 110],
    })

    with pytest.raises(ValueError):
        calculate_portfolio_returns(
            prices,
            {"BTCUSDT": -1},
        )


def test_weights_must_match_columns():
    prices = pd.DataFrame({
        "BTCUSDT": [100, 110],
    })

    with pytest.raises(ValueError):
        calculate_portfolio_returns(
            prices,
            {"ETHUSDT": 1},
        )