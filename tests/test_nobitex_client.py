import httpx
import pytest

from app.market_data.nobitex_client import NobitexClient


@pytest.mark.asyncio
async def test_invalid_symbol():
    client = NobitexClient()

    with pytest.raises(ValueError):
        await client.get_klines(
            symbol="BTC/USDT",
            from_time=1000,
            to_time=2000,
        )

    await client.close()


@pytest.mark.asyncio
async def test_invalid_time_range():
    client = NobitexClient()

    with pytest.raises(ValueError):
        await client.get_klines(
            symbol="BTCUSDT",
            from_time=2000,
            to_time=1000,
        )

    await client.close()


@pytest.mark.asyncio
async def test_api_error_response():
    client = NobitexClient()

    async def mock_get(*args, **kwargs):
        request = httpx.Request("GET", "https://apiv2.nobitex.ir")
        return httpx.Response(
            200,
            json={"s": "error"},
            request=request,
        )

    client.client.get = mock_get

    with pytest.raises(RuntimeError, match="Nobitex API error"):
        await client.get_klines(
            symbol="BTCUSDT",
            from_time=1000,
            to_time=2000,
        )

    await client.close()