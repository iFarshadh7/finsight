import asyncio

from app.market_data.pipeline import run_pipeline


async def main():
    saved = await run_pipeline(
        symbol="BTCUSDT",
        resolution="60",
        days=1,
    )

    print(f"Pipeline completed. Saved/updated: {saved} candles.")


if __name__ == "__main__":
    asyncio.run(main())