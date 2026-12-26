import numpy as np
import pandas as pd
import pytest

from app.analytics.indicators import (
    sma,
    ema,
    rsi,
    macd,
    bollinger_bands,
    historical_volatility,
)


@pytest.fixture
def prices():
    return pd.Series(
        [100, 102, 101, 105, 107, 106, 110, 112, 111, 115] * 5,
        dtype=float,
    )


def test_sma(prices):
    result = sma(prices, 3)

    assert result.iloc[2] == pytest.approx(101)
    assert np.isnan(result.iloc[0])


def test_ema(prices):
    result = ema(prices, 3)

    assert result.iloc[0] == 100
    assert result.iloc[-1] > result.iloc[0]


def test_rsi_range(prices):
    result = rsi(prices, 5).dropna()

    assert not result.empty
    assert result.between(0, 100).all()


def test_rsi_constant_prices():
    result = rsi(pd.Series([100.0] * 20), 5).dropna()

    assert (result == 50).all()


def test_macd(prices):
    result = macd(prices)

    assert list(result.columns) == [
        "macd", "signal", "histogram"
    ]

    assert np.allclose(
        result["histogram"].dropna(),
        (result["macd"] - result["signal"]).dropna(),
    )


def test_bollinger_bands(prices):
    result = bollinger_bands(prices, 5)

    valid = result.dropna()

    assert not valid.empty
    assert (valid["upper"] >= valid["middle"]).all()
    assert (valid["middle"] >= valid["lower"]).all()


def test_historical_volatility(prices):
    result = historical_volatility(prices, 5)

    valid = result.dropna()

    assert not valid.empty
    assert (valid >= 0).all()


@pytest.mark.parametrize("period", [0, -1])
def test_invalid_period(prices, period):
    with pytest.raises(ValueError):
        sma(prices, period)


def test_invalid_macd_periods(prices):
    with pytest.raises(ValueError):
        macd(prices, fast=26, slow=12)