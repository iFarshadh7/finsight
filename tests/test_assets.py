import pytest

from app.market_data.assets import ASSETS, get_asset


def test_all_assets_registered():
    assert len(ASSETS) == 6


@pytest.mark.parametrize(
    "symbol, base",
    [
        ("BTCUSDT", "BTC"),
        ("ETHUSDT", "ETH"),
        ("SOLUSDT", "SOL"),
        ("BNBUSDT", "BNB"),
        ("XRPUSDT", "XRP"),
        ("ADAUSDT", "ADA"),
    ],
)
def test_get_asset(symbol, base):
    asset = get_asset(symbol)

    assert asset.symbol == symbol
    assert asset.base == base
    assert asset.quote == "USDT"


def test_symbol_is_case_insensitive():
    assert get_asset("btcusdt") == get_asset("BTCUSDT")


def test_unknown_asset():
    with pytest.raises(ValueError):
        get_asset("DOGEUSDT")