from unittest.mock import AsyncMock

import pytest

from app.market_data.nobitex_client import NobitexClient
from app.market_data.service import MarketDataService

pytestmark = pytest.mark.asyncio
@pytest.mark.asyncio

async def test_get_candles():
    client = NobitexClient()
    client.get_klines = AsyncMock(return_value={
        "s": "ok",
        "t": [1000, 4600],
        "o": [100.0, 110.0],
        "h": [120.0, 130.0],
        "l": [90.0, 105.0],
        "c": [110.0, 120.0],
        "v": [10.0, 20.0],
    })

    service = MarketDataService(client)

    candles = await service.get_candles(
        symbol="BTCUSDT",
        resolution="60",
        days=1,
    )

    assert len(candles) == 2
    assert candles[0].close == 110.0
    assert candles[1].volume == 20.0

    client.get_klines.assert_awaited_once()
    await client.close()


@pytest.mark.asyncio
async def test_unknown_asset():
    client = NobitexClient()
    service = MarketDataService(client)

    with pytest.raises(ValueError):
        await service.get_candles("DOGEUSDT")

    await client.close()


@pytest.mark.asyncio
async def test_invalid_days():
    client = NobitexClient()
    service = MarketDataService(client)

    with pytest.raises(ValueError):
        await service.get_candles("BTCUSDT", days=0)

    await client.close()
    
@pytest.mark.asyncio
async def test_get_all_candles():
    client = NobitexClient()

    client.get_klines = AsyncMock(return_value={
        "s": "ok",
        "t": [1000],
        "o": [100.0],
        "h": [120.0],
        "l": [90.0],
        "c": [110.0],
        "v": [10.0],
    })

    service = MarketDataService(client)

    result = await service.get_all_candles(
        resolution="60",
        days=1,
    )

    assert len(result["data"]) == 6
    assert len(result["errors"]) == 0
    assert "BTCUSDT" in result["data"]
    assert "ETHUSDT" in result["data"]

    assert all(
        len(candles) == 1
        for candles in result["data"].values()
    )

    assert client.get_klines.await_count == 6

    await client.close()
    

@pytest.mark.asyncio
async def test_get_all_candles_with_errors():
    client = NobitexClient()

    async def mock_get_klines(symbol, **kwargs):
        if symbol == "BTCUSDT":
            raise RuntimeError("API unavailable")

        return {
            "s": "ok",
            "t": [1000],
            "o": [100.0],
            "h": [120.0],
            "l": [90.0],
            "c": [110.0],
            "v": [10.0],
        }

    client.get_klines = AsyncMock(side_effect=mock_get_klines)

    service = MarketDataService(client)
    result = await service.get_all_candles()

    assert len(result["data"]) == 5
    assert "BTCUSDT" in result["errors"]
    assert "API unavailable" in result["errors"]["BTCUSDT"]

    await client.close()


@pytest.mark.asyncio
async def test_get_all_candles_invalid_days():
    client = NobitexClient()
    service = MarketDataService(client)

    with pytest.raises(ValueError):
        await service.get_all_candles(days=0)

    await client.close()
