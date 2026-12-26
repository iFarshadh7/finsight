import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.market_data.repository import CandleRepository
from app.analytics.portfolio import (
    calculate_portfolio_returns,
    calculate_portfolio_metrics,
)

router = APIRouter(
    prefix="/portfolio",
    tags=["Portfolio"],
)


def get_db():
    with SessionLocal() as session:
        yield session


class PortfolioRequest(BaseModel):
    weights: dict[str, float] = Field(min_length=1)
    resolution: str = "60"
    limit: int = Field(default=200, ge=2, le=1000)


@router.post("/analyze")
def analyze_portfolio(
    request: PortfolioRequest,
    db: Session = Depends(get_db),
):
    try:
        repository = CandleRepository(db)
        prices = {}

        for symbol in request.weights:
            candles = repository.get_candles(
                symbol=symbol,
                resolution=request.resolution,
                limit=request.limit,
            )

            if len(candles) < 2:
                raise ValueError(f"Insufficient data for {symbol}")

            candles = sorted(candles, key=lambda c: c.timestamp)

            prices[symbol] = {
                candle.timestamp: candle.close
                for candle in candles
            }

        price_df = pd.DataFrame(prices).sort_index()

        returns = calculate_portfolio_returns(
            price_df,
            request.weights,
        )

        metrics = calculate_portfolio_metrics(returns)

        return {
            "symbols": list(request.weights),
            "weights": request.weights,
            "count": len(returns),
            "metrics": metrics,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc