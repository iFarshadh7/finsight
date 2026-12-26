import pandas as pd


def calculate_portfolio_returns(
    prices: pd.DataFrame,
    weights: dict[str, float],
) -> pd.Series:
    if prices.empty:
        raise ValueError("Prices cannot be empty")

    if not weights:
        raise ValueError("Weights cannot be empty")

    if set(weights) != set(prices.columns):
        raise ValueError("Weights must match price columns")

    if any(weight < 0 for weight in weights.values()):
        raise ValueError("Weights cannot be negative")

    total_weight = sum(weights.values())

    if total_weight <= 0:
        raise ValueError("Total weight must be positive")

    normalized = {
        symbol: weight / total_weight
        for symbol, weight in weights.items()
    }

    asset_returns = prices.pct_change(fill_method=None)

    weight_series = pd.Series(normalized)

    portfolio_returns = asset_returns.mul(
        weight_series,
        axis=1,
    ).sum(axis=1, min_count=len(weights))

    return portfolio_returns.dropna()


def calculate_portfolio_metrics(
    portfolio_returns: pd.Series,
) -> dict:
    if portfolio_returns.empty:
        raise ValueError("Portfolio returns cannot be empty")

    equity = (1 + portfolio_returns).cumprod()
    peak = equity.cummax()
    drawdowns = (equity / peak) - 1

    return {
        "total_return_pct": float((equity.iloc[-1] - 1) * 100),
        "max_drawdown_pct": float(drawdowns.min() * 100),
        "average_return_pct": float(portfolio_returns.mean() * 100),
        "return_std_pct": float(portfolio_returns.std() * 100),
    }