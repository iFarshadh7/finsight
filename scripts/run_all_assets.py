import asyncio

from app.market_data.service import MarketDataService
from app.market_data.nobitex_client import NobitexClient
from app.market_data.repository import CandleRepository
from app.market_data.assets import ASSETS
from app.db.session import SessionLocal


async def main():
    client = NobitexClient()

    try:
        service = MarketDataService(client)

        with SessionLocal() as session:
            repository = CandleRepository(session)

            for symbol in ASSETS:
                try:
                    candles = await service.get_candles(
                        symbol=symbol,
                        resolution="60",
                        days=1,
                    )

                    saved = repository.save_candles(
                        symbol=symbol,
                        resolution="60",
                        candles=candles,
                    )

                    print(f"{symbol}: {saved} candles saved")

                except Exception as exc:
                    print(f"{symbol}: FAILED - {exc}")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())