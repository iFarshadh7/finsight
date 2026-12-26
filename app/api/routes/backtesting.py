import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.market_data.assets import get_asset
from app.market_data.repository import CandleRepository
from app.analytics.backtesting import (
    backtest_sma_crossover,
    backtest_forecasting_model,
)


router = APIRouter(
    prefix="/backtesting",
    tags=["Backtesting"],
)


def get_db():
    with SessionLocal() as session:
        yield session


def load_market_data(
    db: Session,
    symbol: str,
    resolution: str,
    limit: int,
) -> tuple[pd.Series, pd.Series]:
    asset = get_asset(symbol)

    repository = CandleRepository(db)

    candles = repository.get_candles(
        symbol=asset.symbol,
        resolution=resolution,
        limit=limit,
    )

    candles.sort(key=lambda candle: candle.timestamp)

    if not candles:
        raise ValueError(
            f"No market data found for {asset.symbol}"
        )

    timestamps = [c.timestamp for c in candles]

    prices = pd.Series(
        [c.close for c in candles],
        index=timestamps,
        dtype="float64",
    )

    volumes = pd.Series(
        [c.volume for c in candles],
        index=timestamps,
        dtype="float64",
    )

    return prices, volumes


@router.get("/{symbol}")
def run_backtest(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=500, ge=2, le=5000),
    fast: int = Query(default=20, ge=1),
    slow: int = Query(default=50, ge=2),
    fee_rate: float = Query(default=0.001, ge=0, lt=1),
    slippage_rate: float = Query(default=0.0005, ge=0, lt=1),
    periods_per_year: int = Query(default=8760, ge=1),
    db: Session = Depends(get_db),
):
    try:
        if fast >= slow:
            raise ValueError("fast must be smaller than slow")

        prices, _ = load_market_data(
            db=db,
            symbol=symbol,
            resolution=resolution,
            limit=limit,
        )

        if len(prices) <= slow:
            raise ValueError(
                f"At least {slow + 1} candles are required"
            )

        return backtest_sma_crossover(
            prices=prices,
            fast=fast,
            slow=slow,
            fee_rate=fee_rate,
            slippage_rate=slippage_rate,
            periods_per_year=periods_per_year,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get("/{symbol}/forecasting")
def run_forecasting_backtest(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=2160, ge=100, le=5000),
    initial_train_size: int = Query(default=500, ge=30),
    step_size: int = Query(default=24, ge=1),
    max_train_samples: int = Query(default=1000, ge=30, le=3000),
    prediction_threshold: float = Query(default=0.0, ge=0),
    fee_rate: float = Query(default=0.001, ge=0, lt=1),
    slippage_rate: float = Query(default=0.0005, ge=0, lt=1),
    periods_per_year: int = Query(default=8760, ge=1),
    n_estimators: int = Query(default=100, ge=1, le=200),
    db: Session = Depends(get_db),
):
    try:
        if max_train_samples < initial_train_size:
            raise ValueError(
                "max_train_samples must be >= initial_train_size"
            )

        prices, volumes = load_market_data(
            db=db,
            symbol=symbol,
            resolution=resolution,
            limit=limit,
        )

        return backtest_forecasting_model(
            prices=prices,
            volume=volumes,
            initial_train_size=initial_train_size,
            step_size=step_size,
            max_train_samples=max_train_samples,
            prediction_threshold=prediction_threshold,
            fee_rate=fee_rate,
            slippage_rate=slippage_rate,
            periods_per_year=periods_per_year,
            n_estimators=n_estimators,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc