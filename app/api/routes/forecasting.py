
import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.market_data.assets import get_asset
from app.market_data.repository import CandleRepository
from app.analytics.forecasting import (
    train_forecasting_model,
    evaluate_forecasting_model,
)

router = APIRouter(
    prefix="/forecasting",
    tags=["Forecasting"],
)


def get_db():
    with SessionLocal() as session:
        yield session


def load_market_data(
    db: Session,
    symbol: str,
    resolution: str,
    limit: int,
) -> pd.DataFrame:

    candles = CandleRepository(db).get_candles(
        symbol=symbol,
        resolution=resolution,
        limit=limit,
    )

    candles.sort(key=lambda candle: candle.timestamp)

    return pd.DataFrame([
        {
            "timestamp": candle.timestamp,
            "close": candle.close,
            "volume": candle.volume,
        }
        for candle in candles
    ])


@router.get("/{symbol}")
def forecast(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=500, ge=100, le=5000),
    db: Session = Depends(get_db),
):
    try:
        asset = get_asset(symbol)

        df = load_market_data(
            db, asset.symbol, resolution, limit
        )

        if len(df) < 130:
            raise ValueError("At least 130 candles are required")

        result = train_forecasting_model(df)

        return {
            "symbol": asset.symbol,
            "resolution": resolution,
            "training_samples": result["training_samples"],
            "prediction": result["prediction"],
            "feature_importance": result["feature_importance"],
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get("/{symbol}/evaluate")
def evaluate(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=500, ge=150, le=5000),
    initial_train_size: int = Query(default=100, ge=50),
    test_size: int = Query(default=20, ge=1),
    step_size: int = Query(default=20, ge=1),
    db: Session = Depends(get_db),
):
    try:
        asset = get_asset(symbol)

        df = load_market_data(
            db, asset.symbol, resolution, limit
        )

        result = evaluate_forecasting_model(
            df,
            initial_train_size=initial_train_size,
            test_size=test_size,
            step_size=step_size,
        )

        return {
            "symbol": asset.symbol,
            "resolution": resolution,
            **result,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc
