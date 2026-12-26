import pandas as pd
import pytest

from app.analytics.correlation import calculate_correlation


def test_correlation_matrix():
    prices = pd.DataFrame({
        "BTC": range(100, 130),
        "ETH": range(200, 230),
    })

    result = calculate_correlation(prices)

    assert result["assets"] == ["BTC", "ETH"]
    assert result["correlation_matrix"]["BTC"]["BTC"] == 1.0
    assert result["correlation_matrix"]["BTC"]["ETH"] == pytest.approx(1.0, abs=0.001)


def test_invalid_method():
    prices = pd.DataFrame({
        "BTC": range(100, 130),
        "ETH": range(200, 230),
    })

    with pytest.raises(ValueError):
        calculate_correlation(prices, method="invalid")


def test_single_asset():
    prices = pd.DataFrame({"BTC": range(100, 130)})

    with pytest.raises(ValueError):
        calculate_correlation(prices)


def test_empty_prices():
    with pytest.raises(ValueError):
        calculate_correlation(pd.DataFrame())