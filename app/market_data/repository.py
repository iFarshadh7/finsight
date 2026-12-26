from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import CandleModel
from app.market_data.schemas import Candle


class CandleRepository:

    def __init__(self, session: Session):
        self.session = session

    def save_candles(
        self,
        symbol: str,
        resolution: str,
        candles: list[Candle],
    ) -> int:
        if not candles:
            return 0

        values = [
            {
                "symbol": symbol.upper(),
                "resolution": resolution,
                "timestamp": candle.timestamp,
                "open": candle.open,
                "high": candle.high,
                "low": candle.low,
                "close": candle.close,
                "volume": candle.volume,
            }
            for candle in candles
        ]

        statement = insert(CandleModel).values(values)

        statement = statement.on_conflict_do_update(
            constraint="uq_candle_symbol_resolution_timestamp",
            set_={
                "open": statement.excluded.open,
                "high": statement.excluded.high,
                "low": statement.excluded.low,
                "close": statement.excluded.close,
                "volume": statement.excluded.volume,
            },
        )

        self.session.execute(statement)
        self.session.commit()

        return len(values)

    def get_candles(
        self,
        symbol: str,
        resolution: str,
        limit: int = 100,
    ) -> list[CandleModel]:

        if limit < 1:
            raise ValueError("limit must be positive")

        statement = (
            select(CandleModel)
            .where(
                CandleModel.symbol == symbol.upper(),
                CandleModel.resolution == resolution,
            )
            .order_by(CandleModel.timestamp.desc())
            .limit(limit)
        )

        return list(self.session.scalars(statement).all())