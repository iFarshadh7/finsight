
import asyncio
import time

from app.market_data.assets import ASSETS, get_asset
from app.market_data.nobitex_client import NobitexClient
from app.market_data.schemas import Candle, parse_nobitex_candles


class MarketDataService:

    def __init__(self, client: NobitexClient):
        self.client = client

    async def get_candles(
        self,
        symbol: str,
        resolution: str = "60",
        days: int = 1,
    ) -> list[Candle]:

        asset = get_asset(symbol)

        if days < 1:
            raise ValueError("days must be at least 1")

        now = int(time.time())

        data = await self.client.get_klines(
            symbol=asset.symbol,
            resolution=resolution,
            from_time=now - days * 86400,
            to_time=now,
        )

        return parse_nobitex_candles(data)

    async def get_all_candles(
        self,
        resolution: str = "60",
        days: int = 1,
    ) -> dict:

        if days < 1:
            raise ValueError("days must be at least 1")

        symbols = list(ASSETS.keys())

        results = await asyncio.gather(
            *[
                self.get_candles(symbol, resolution, days)
                for symbol in symbols
            ],
            return_exceptions=True,
        )

        data = {}
        errors = {}

        for symbol, result in zip(symbols, results):
            if isinstance(result, Exception):
                errors[symbol] = str(result)
            else:
                data[symbol] = result

        return {
            "data": data,
            "errors": errors,
        }
