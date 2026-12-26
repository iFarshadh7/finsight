import pandas as pd
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.market_data.assets import ASSETS
from app.market_data.repository import CandleRepository
from app.analytics.indicators import (
    rsi,
    historical_volatility,
    simple_returns,
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/overview")
def get_dashboard_overview(
    resolution: str = "60",
    limit: int = 100,
    db: Session = Depends(get_db),
):
    if not 2 <= limit <= 1000:
        raise HTTPException(
            status_code=400,
            detail="limit must be between 2 and 1000",
        )

    repository = CandleRepository(db)
    assets = {}

    for symbol in ASSETS:
        candles = repository.get_candles(
            symbol=symbol,
            resolution=resolution,
            limit=limit,
        )

        candles = sorted(
            candles,
            key=lambda candle: candle.timestamp,
        )

        if len(candles) < 2:
            assets[symbol] = {
                "status": "insufficient_data",
                "count": len(candles),
            }
            continue

        close = pd.Series(
            [c.close for c in candles],
            dtype="float64",
        )

        returns = simple_returns(close).dropna()
        volatility = historical_volatility(close).dropna()

        latest_return = (
            float(returns.iloc[-1])
            if not returns.empty else None
        )

        latest_volatility = (
            float(volatility.iloc[-1])
            if not volatility.empty else None
        )

        latest_rsi = rsi(close).iloc[-1]

        assets[symbol] = {
            "status": "ok",
            "last_price": float(close.iloc[-1]),
            "change_pct": float(
                (close.iloc[-1] / close.iloc[0] - 1) * 100
            ),
            "latest_period_return_pct": latest_return,
            "rsi_14": (
                float(latest_rsi)
                if pd.notna(latest_rsi) else None
            ),
            "historical_volatility_pct": latest_volatility,
            "last_timestamp": candles[-1].timestamp,
            "count": len(candles),
        }

    successful_assets = {
        symbol: data
        for symbol, data in assets.items()
        if data["status"] == "ok"
    }

    return {
        "resolution": resolution,
        "assets_count": len(ASSETS),
        "available_assets": len(successful_assets),
        "assets": assets,
    }