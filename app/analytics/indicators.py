import numpy as np
import pandas as pd


def sma(series: pd.Series, period: int = 20) -> pd.Series:
    if period < 1:
        raise ValueError("period must be positive")

    return series.rolling(period).mean()


def ema(series: pd.Series, period: int = 20) -> pd.Series:
    if period < 1:
        raise ValueError("period must be positive")

    return series.ewm(span=period, adjust=False).mean()


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    if period < 1:
        raise ValueError("period must be positive")

    delta = series.diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False,
    ).mean()

    avg_loss = losses.ewm(
        alpha=1 / period,
        min_periods=period,
        adjust=False,
    ).mean()

    rs = avg_gain / avg_loss

    result = 100 - (100 / (1 + rs))

    result = result.mask((avg_loss == 0) & (avg_gain > 0), 100)
    result = result.mask((avg_gain == 0) & (avg_loss > 0), 0)
    result = result.mask((avg_gain == 0) & (avg_loss == 0), 50)

    return result


def macd(
    series: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> pd.DataFrame:
    if min(fast, slow, signal) < 1 or fast >= slow:
        raise ValueError("Invalid MACD periods")

    fast_ema = ema(series, fast)
    slow_ema = ema(series, slow)

    macd_line = fast_ema - slow_ema
    signal_line = macd_line.ewm(
        span=signal,
        adjust=False,
    ).mean()

    return pd.DataFrame({
        "macd": macd_line,
        "signal": signal_line,
        "histogram": macd_line - signal_line,
    })


def bollinger_bands(
    series: pd.Series,
    period: int = 20,
    std_dev: float = 2.0,
) -> pd.DataFrame:
    if period < 1 or std_dev <= 0:
        raise ValueError("Invalid Bollinger parameters")

    middle = sma(series, period)
    std = series.rolling(period).std()

    return pd.DataFrame({
        "middle": middle,
        "upper": middle + std_dev * std,
        "lower": middle - std_dev * std,
    })


def historical_volatility(
    series: pd.Series,
    period: int = 20,
    annualization: int = 365 * 24,
) -> pd.Series:
    if period < 2 or annualization < 1:
        raise ValueError("Invalid volatility parameters")

    log_returns = np.log(series / series.shift(1))

    return (
        log_returns.rolling(period).std()
        * np.sqrt(annualization)
        * 100
    )

def simple_returns(series: pd.Series) -> pd.Series:
    """Calculate percentage returns."""
    return series.pct_change(fill_method=None) * 100


def drawdown(series: pd.Series) -> pd.Series:
    """Calculate percentage drawdown from the previous peak."""
    returns = simple_returns(series).fillna(0)

    equity = (1 + returns / 100).cumprod()
    peak = equity.cummax()

    return (equity / peak - 1) * 100


def risk_metrics(series: pd.Series) -> dict:
    """Calculate basic performance and risk metrics."""
    if len(series) < 2:
        return {
            "total_return_pct": None,
            "max_drawdown_pct": None,
            "current_drawdown_pct": None,
        }

    returns = simple_returns(series)
    drawdowns = drawdown(series)

    return {
        "total_return_pct": float(
            (series.iloc[-1] / series.iloc[0] - 1) * 100
        ),
        "max_drawdown_pct": float(drawdowns.min()),
        "current_drawdown_pct": float(drawdowns.iloc[-1]),
    }