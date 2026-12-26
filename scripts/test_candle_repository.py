from app.db.session import SessionLocal
from app.market_data.repository import CandleRepository
from app.market_data.schemas import Candle


def main():
    session = SessionLocal()

    try:
        repository = CandleRepository(session)

        sample = Candle(
            timestamp=1797975000,
            open=87000,
            high=87500,
            low=86800,
            close=87300,
            volume=12.5,
        )

        saved = repository.save_candles(
            symbol="BTCUSDT",
            resolution="60",
            candles=[sample],
        )

        print("Saved:", saved)

        candles = repository.get_candles(
            symbol="BTCUSDT",
            resolution="60",
            limit=5,
        )

        for candle in candles:
            print(candle.symbol, candle.timestamp, candle.close)

    finally:
        session.close()


if __name__ == "__main__":
    main()