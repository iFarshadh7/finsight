from dataclasses import dataclass


@dataclass(frozen=True)
class Asset:
    symbol: str
    base: str
    quote: str


ASSETS = {
    "BTCUSDT": Asset("BTCUSDT", "BTC", "USDT"),
    "ETHUSDT": Asset("ETHUSDT", "ETH", "USDT"),
    "SOLUSDT": Asset("SOLUSDT", "SOL", "USDT"),
    "BNBUSDT": Asset("BNBUSDT", "BNB", "USDT"),
    "XRPUSDT": Asset("XRPUSDT", "XRP", "USDT"),
    "ADAUSDT": Asset("ADAUSDT", "ADA", "USDT"),
}


def get_asset(symbol: str) -> Asset:
    normalized = symbol.upper()

    if normalized not in ASSETS:
        raise ValueError(f"Unsupported asset: {symbol}")

    return ASSETS[normalized]