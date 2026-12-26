import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.market_data.assets import get_asset
from app.market_data.repository import CandleRepository
from app.analytics.correlation import calculate_correlation

router = APIRouter(
    prefix="/analytics",
    tags=["Correlation"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/correlation")
def get_correlation(
    symbols: str = Query(...),
    resolution: str = "60",
    limit: int = Query(200, ge=2, le=1000),
    method: str = Query("pearson"),
    min_periods: int = Query(20, ge=2),
    db: Session = Depends(get_db),
):
    try:
        symbol_list = list(dict.fromkeys(
            item.strip().upper()
            for item in symbols.split(",")
            if item.strip()
        ))

        if len(symbol_list) < 2:
            raise ValueError("At least two assets are required")

        if len(symbol_list) > 6:
            raise ValueError("Maximum six assets are supported")

        price_data = {}
        repository = CandleRepository(db)

        for symbol in symbol_list:
            asset = get_asset(symbol)

            candles = repository.get_candles(
                symbol=asset.symbol,
                resolution=resolution,
                limit=limit,
            )

            price_data[asset.symbol] = pd.Series(
                {c.timestamp: c.close for c in candles}
            )

        prices = pd.DataFrame(price_data).sort_index()

        return calculate_correlation(
            prices=prices,
            method=method,
            min_periods=min_periods,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc