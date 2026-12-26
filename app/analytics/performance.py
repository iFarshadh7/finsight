import pandas as pd


def calculate_asset_performance(
    prices: pd.DataFrame,
) -> dict:
    if prices.empty:
        raise ValueError("Prices cannot be empty")

    if prices.shape[1] < 1:
        raise ValueError("At least one asset is required")

    if prices.columns.duplicated().any():
        raise ValueError("Duplicate asset columns")

    if not prices.index.is_monotonic_increasing:
        raise ValueError("Prices must be chronologically sorted")

    if prices.index.has_duplicates:
        raise ValueError("Duplicate timestamps are not allowed")

    if prices.isna().all().any():
        raise ValueError("An asset has no valid prices")

    if (prices.dropna() <= 0).any().any():
        raise ValueError("Prices must be positive")

    results = {}
    returns = prices.pct_change(fill_method=None) * 100

    for symbol in prices.columns:
        series = prices[symbol].dropna()

        if len(series) < 2:
            raise ValueError(
                f"At least two prices are required for {symbol}"
            )

        total_return = (
            (series.iloc[-1] / series.iloc[0]) - 1
        ) * 100

        asset_returns = returns[symbol].dropna()

        cumulative_returns = (
            series / series.iloc[0] - 1
        ) * 100

        results[symbol] = {
            "first_price": float(series.iloc[0]),
            "last_price": float(series.iloc[-1]),
            "total_return_pct": float(total_return),
            "average_period_return_pct": float(
                asset_returns.mean()
            ),
            "return_std_pct": float(
                asset_returns.std()
            ),
            "best_period_return_pct": float(
                asset_returns.max()
            ),
            "worst_period_return_pct": float(
                asset_returns.min()
            ),
            "cumulative_returns_pct": [
                float(value)
                for value in cumulative_returns
            ],
            "period_returns_pct": [
                None if pd.isna(value) else float(value)
                for value in returns[symbol]
            ],
        }

    ranking = sorted(
        results,
        key=lambda symbol: results[symbol]["total_return_pct"],
        reverse=True,
    )

    return {
        "assets": results,
        "ranking": ranking,
        "best_performer": ranking[0],
        "worst_performer": ranking[-1],
        "periods": len(prices),
    }