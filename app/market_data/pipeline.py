from app.db.session import SessionLocal
from app.market_data.nobitex_client import NobitexClient
from app.market_data.repository import CandleRepository
from app.market_data.service import MarketDataService


async def run_pipeline(
    symbol: str = "BTCUSDT",
    resolution: str = "60",
    days: int = 1,
) -> int:

    client = NobitexClient()

    try:
        service = MarketDataService(client)

        candles = await service.get_candles(
            symbol=symbol,
            resolution=resolution,
            days=days,
        )

        with SessionLocal() as session:
            repository = CandleRepository(session)

            saved = repository.save_candles(
                symbol=symbol,
                resolution=resolution,
                candles=candles,
            )

        return saved

    finally:
        await client.close()