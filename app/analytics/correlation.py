
import pandas as pd


def calculate_correlation(
    prices: pd.DataFrame,
    method: str = "pearson",
    min_periods: int = 20,
) -> dict:

    if prices.empty:
        raise ValueError("Prices cannot be empty")

    if prices.shape[1] < 2:
        raise ValueError("At least two assets are required")

    if method not in {"pearson", "spearman", "kendall"}:
        raise ValueError("Unsupported correlation method")

    if min_periods < 2:
        raise ValueError("min_periods must be at least 2")

    if prices.columns.duplicated().any():
        raise ValueError("Duplicate asset columns")

    if prices.isna().all().any():
        raise ValueError("An asset has no valid prices")

    if (prices.dropna() <= 0).any().any():
        raise ValueError("Prices must be positive")

    returns = prices.pct_change(fill_method=None)

    correlation = returns.corr(
        method=method,
        min_periods=min_periods,
    )

    return {
        "method": method,
        "assets": list(correlation.columns),
        "correlation_matrix": {
            asset: {
                other: (
                    float(value) if pd.notna(value) else None
                )
                for other, value in row.items()
            }
            for asset, row in correlation.iterrows()
        },
        "observations": int(returns.dropna(how="all").shape[0]),
    }
