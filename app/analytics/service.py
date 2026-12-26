import pandas as pd
from sqlalchemy.orm import Session

from app.market_data.assets import get_asset
from app.market_data.repository import CandleRepository
from app.analytics.indicators import (
    sma,
    ema,
    rsi,
    macd,
    bollinger_bands,
    historical_volatility,
    simple_returns,
    risk_metrics,
)


class AnalyticsService:

    def __init__(self, session: Session):
        self.repository = CandleRepository(session)

    def get_indicators(
        self,
        symbol: str,
        resolution: str = "60",
        limit: int = 200,
    ) -> dict:

        asset = get_asset(symbol)

        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")

        candles = self.repository.get_candles(
            symbol=asset.symbol,
            resolution=resolution,
            limit=limit,
        )

        if not candles:
            return {
                "symbol": asset.symbol,
                "resolution": resolution,
                "count": 0,
                "data": [],
            }

        candles = sorted(
            candles,
            key=lambda candle: candle.timestamp,
        )

        df = pd.DataFrame([
            {
                "timestamp": candle.timestamp,
                "open": candle.open,
                "high": candle.high,
                "low": candle.low,
                "close": candle.close,
                "volume": candle.volume,
            }
            for candle in candles
        ])

        close = df["close"]

        df["sma_20"] = sma(close, 20)
        df["ema_20"] = ema(close, 20)
        df["rsi_14"] = rsi(close, 14)

        macd_data = macd(close)

        df["macd"] = macd_data["macd"]
        df["macd_signal"] = macd_data["signal"]
        df["macd_histogram"] = macd_data["histogram"]

        bands = bollinger_bands(close)

        df["bb_middle"] = bands["middle"]
        df["bb_upper"] = bands["upper"]
        df["bb_lower"] = bands["lower"]

        df["historical_volatility"] = historical_volatility(close)

        df["returns_pct"] = simple_returns(close)

        df["drawdown_pct"] = (
            (1 + df["returns_pct"].fillna(0) / 100).cumprod()
            / (1 + df["returns_pct"].fillna(0) / 100).cumprod().cummax()
            - 1
        ) * 100

        metrics = risk_metrics(close)

        df = df.astype(object).where(pd.notna(df), None)

        return {
            "symbol": asset.symbol,
            "resolution": resolution,
            "count": len(df),
            "risk_metrics": metrics,
            "data": df.to_dict(orient="records"),
        }

    def get_risk_metrics(
        self,
        symbol: str,
        resolution: str = "60",
        limit: int = 200,
    ) -> dict:

        asset = get_asset(symbol)

        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")

        candles = self.repository.get_candles(
            symbol=asset.symbol,
            resolution=resolution,
            limit=limit,
        )

        candles = sorted(
            candles,
            key=lambda candle: candle.timestamp,
        )

        if len(candles) < 2:
            raise ValueError("At least 2 candles are required")

        close = pd.Series(
            [c.close for c in candles],
            dtype="float64",
        )

        returns = simple_returns(close).dropna()
        metrics = risk_metrics(close)
        volatility = historical_volatility(close).dropna()

        return {
            "symbol": asset.symbol,
            "resolution": resolution,
            "count": len(candles),
            "risk_metrics": {
                **metrics,
                "average_return_pct": float(returns.mean()),
                "return_std_pct": float(returns.std()),
                "historical_volatility_pct": (
                    float(volatility.iloc[-1])
                    if not volatility.empty else None
                ),
            },
        }