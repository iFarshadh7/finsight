import pytest
from pydantic import ValidationError

from app.market_data.schemas import (
    Candle,
    parse_nobitex_candles,
)


def test_parse_nobitex_candles():
    data = {
        "s": "ok",
        "t": [1000, 4600],
        "o": [100.0, 110.0],
        "h": [120.0, 130.0],
        "l": [90.0, 105.0],
        "c": [110.0, 120.0],
        "v": [10.0, 20.0],
    }

    candles = parse_nobitex_candles(data)

    assert len(candles) == 2
    assert isinstance(candles[0], Candle)
    assert candles[0].close == 110.0
    assert candles[1].volume == 20.0


def test_invalid_status():
    with pytest.raises(ValueError):
        parse_nobitex_candles({"s": "error"})


def test_inconsistent_lengths():
    data = {
        "s": "ok",
        "t": [1000, 4600],
        "o": [100.0],
        "h": [120.0, 130.0],
        "l": [90.0, 105.0],
        "c": [110.0, 120.0],
        "v": [10.0, 20.0],
    }

    with pytest.raises(ValueError):
        parse_nobitex_candles(data)


def test_invalid_candle_price():
    with pytest.raises(ValidationError):
        Candle(
            timestamp=1000,
            open=-100,
            high=120,
            low=90,
            close=110,
            volume=10,
        )