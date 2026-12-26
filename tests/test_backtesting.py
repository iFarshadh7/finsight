import pandas as pd
import pytest

from app.analytics.backtesting import backtest_sma_crossover


def test_backtest_result_structure():
    prices = pd.Series(range(100, 201))

    result = backtest_sma_crossover(prices)

    assert "metrics" in result
    assert "data" in result
    assert len(result["data"]) == len(prices)


def test_buy_hold_return():
    prices = pd.Series([100 + i for i in range(60)])

    result = backtest_sma_crossover(prices)

    assert result["metrics"]["buy_hold_return_pct"] == pytest.approx(59)


def test_invalid_periods():
    with pytest.raises(ValueError):
        backtest_sma_crossover(
            pd.Series(range(100, 200)),
            fast=50,
            slow=20,
        )


def test_insufficient_history():
    with pytest.raises(ValueError):
        backtest_sma_crossover(
            pd.Series(range(100, 130))
        )


def test_invalid_fee():
    with pytest.raises(ValueError):
        backtest_sma_crossover(
            pd.Series(range(100, 200)),
            fee_rate=1.5,
        )