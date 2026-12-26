import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.market_data.assets import ASSETS
from app.market_data.nobitex_client import NobitexClient
from app.market_data.repository import CandleRepository
from app.market_data.service import MarketDataService

router = APIRouter(prefix="/market", tags=["Market"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/assets")
def get_assets():
    return [
        {
            "symbol": asset.symbol,
            "base": asset.base,
            "quote": asset.quote,
        }
        for asset in ASSETS.values()
    ]


@router.get("/candles/{symbol}")
def get_candles(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    symbol = symbol.upper()

    if symbol not in ASSETS:
        raise HTTPException(status_code=404, detail="Unsupported asset")

    candles = CandleRepository(db).get_candles(
        symbol=symbol,
        resolution=resolution,
        limit=limit,
    )

    return {
        "symbol": symbol,
        "resolution": resolution,
        "count": len(candles),
        "data": [
            {
                "timestamp": candle.timestamp,
                "open": candle.open,
                "high": candle.high,
                "low": candle.low,
                "close": candle.close,
                "volume": candle.volume,
            }
            for candle in reversed(candles)
        ],
    }


@router.post("/sync")
async def sync_market(
    resolution: str = Query(default="60"),
    days: int = Query(default=1, ge=1, le=30),
    db: Session = Depends(get_db),
):
    client = NobitexClient()

    try:
        service = MarketDataService(client)
        results = await asyncio.gather(
            *[
                service.get_candles(symbol, resolution, days)
                for symbol in ASSETS
            ],
            return_exceptions=True,
        )

        repository = CandleRepository(db)
        synced = {}
        errors = {}

        for symbol, result in zip(ASSETS, results):
            if isinstance(result, Exception):
                errors[symbol] = str(result)
                continue

            try:
                synced[symbol] = repository.save_candles(
                    symbol=symbol,
                    resolution=resolution,
                    candles=result,
                )
            except Exception as exc:
                db.rollback()
                errors[symbol] = str(exc)

        return {
            "status": "completed" if not errors else "partial",
            "synced": synced,
            "errors": errors,
        }

    finally:
        await client.close()