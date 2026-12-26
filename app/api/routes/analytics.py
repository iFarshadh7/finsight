from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.analytics.service import AnalyticsService

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


def get_db():
    with SessionLocal() as session:
        yield session

@router.get("/{symbol}/risk")
def get_risk_metrics(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    try:
        service = AnalyticsService(db)
        return service.get_risk_metrics(
            symbol=symbol,
            resolution=resolution,
            limit=limit,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc



@router.get("/{symbol}")
def get_indicators(
    symbol: str,
    resolution: str = Query(default="60"),
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    try:
        service = AnalyticsService(db)

        return service.get_indicators(
            symbol=symbol,
            resolution=resolution,
            limit=limit,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc