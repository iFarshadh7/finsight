import pandas as pd
import pytest

from app.analytics.performance import calculate_asset_performance


@pytest.fixture
def sample_prices():
    return pd.DataFrame(
        {
            "BTC": [100, 110, 105, 120],
            "ETH": [200, 210, 220, 230],
            "SOL": [50, 45, 55, 60],
        },
        index=pd.date_range(
            "2026-01-01",
            periods=4,
            freq="h",
        ),
    )


def test_asset_performance(sample_prices):
    result = calculate_asset_performance(sample_prices)

    assert len(result["assets"]) == 3
    assert result["periods"] == 4

    assert result["assets"]["BTC"]["total_return_pct"] == pytest.approx(20)
    assert result["assets"]["ETH"]["total_return_pct"] == pytest.approx(15)
    assert result["assets"]["SOL"]["total_return_pct"] == pytest.approx(20)


def test_performance_ranking(sample_prices):
    result = calculate_asset_performance(sample_prices)

    assert result["ranking"] == ["BTC", "SOL", "ETH"]
    assert result["best_performer"] == "BTC"
    assert result["worst_performer"] == "ETH"


def test_cumulative_returns(sample_prices):
    result = calculate_asset_performance(sample_prices)

    btc_returns = result["assets"]["BTC"]["cumulative_returns_pct"]

    assert btc_returns[0] == pytest.approx(0)
    assert btc_returns[-1] == pytest.approx(20)


def test_period_returns(sample_prices):
    result = calculate_asset_performance(sample_prices)

    btc_returns = result["assets"]["BTC"]["period_returns_pct"]

    assert btc_returns[0] is None
    assert btc_returns[1] == pytest.approx(10)
    assert btc_returns[2] == pytest.approx(-4.54545, abs=0.001)


def test_empty_prices():
    with pytest.raises(ValueError):
        calculate_asset_performance(pd.DataFrame())


def test_single_asset(sample_prices):
    prices = sample_prices[["BTC"]]

    result = calculate_asset_performance(prices)

    assert list(result["assets"].keys()) == ["BTC"]


def test_duplicate_columns():
    prices = pd.DataFrame(
        [[100, 200], [110, 210]],
        columns=["BTC", "BTC"],
    )

    with pytest.raises(ValueError, match="Duplicate"):
        calculate_asset_performance(prices)


def test_unsorted_index():
    prices = pd.DataFrame(
        {"BTC": [110, 100], "ETH": [210, 200]},
        index=[2, 1],
    )

    with pytest.raises(ValueError, match="chronologically"):
        calculate_asset_performance(prices)


def test_duplicate_timestamps():
    prices = pd.DataFrame(
        {"BTC": [100, 110], "ETH": [200, 210]},
        index=[1, 1],
    )

    with pytest.raises(ValueError, match="Duplicate timestamps"):
        calculate_asset_performance(prices)


def test_invalid_prices():
    prices = pd.DataFrame(
        {"BTC": [100, -10], "ETH": [200, 210]},
    )

    with pytest.raises(ValueError, match="positive"):
        calculate_asset_performance(prices)


def test_asset_with_insufficient_prices():
    prices = pd.DataFrame(
        {
            "BTC": [100, 110, 120],
            "ETH": [None, 200, None],
        }
    )

    with pytest.raises(ValueError, match="two prices"):
        calculate_asset_performance(prices)