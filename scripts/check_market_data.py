from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import CandleModel


def main():
    with SessionLocal() as session:
        statement = (
            select(
                CandleModel.symbol,
                func.count(CandleModel.id),
                func.min(CandleModel.timestamp),
                func.max(CandleModel.timestamp),
            )
            .group_by(CandleModel.symbol)
            .order_by(CandleModel.symbol)
        )

        for symbol, count, first, last in session.execute(statement):
            print(
                f"{symbol}: count={count}, "
                f"first={first}, last={last}"
            )


if __name__ == "__main__":
    main()