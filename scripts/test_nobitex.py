import asyncio
import time
from app.market_data.schemas import parse_nobitex_candles
from app.market_data.nobitex_client import NobitexClient


async def main():
    client = NobitexClient()

    try:
        now = int(time.time())

        data = await client.get_klines(
            symbol="BTCUSDT",
            resolution="60",
            from_time=now - 86400,
            to_time=now,
        )
        candles = parse_nobitex_candles(data)

        print("Parsed candles:", len(candles))
        print("First candle:", candles[0])
        print("Last candle:", candles[-1])

        print("Status:", data["s"])
        print("Candles:", len(data["t"]))

        if data["t"]:
            print("Latest candle:")
            print({
                "time": data["t"][-1],
                "open": data["o"][-1],
                "high": data["h"][-1],
                "low": data["l"][-1],
                "close": data["c"][-1],
                "volume": data["v"][-1],
            })

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())

