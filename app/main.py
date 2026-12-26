from fastapi import FastAPI
from app.api.routes.market import router as market_router
from app.api.routes.analytics import router as analytics_router
from app.api.routes.portfolio import router as portfolio_router
from app.api.routes.backtesting import router as backtesting_router
from app.api.routes.forecasting import router as forecasting_router
from app.api.routes.correlation import router as correlation_router
from app.api.routes.performance import router as performance_router 
from app.api.routes.dashboard import router as dashboard_router 
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="FinSight API",
    description="Open-source financial intelligence and forecasting platform",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}

app.include_router(market_router, prefix="/api/v1")
app.include_router(correlation_router, prefix="/api/v1")
app.include_router(performance_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(portfolio_router, prefix="/api/v1")
app.include_router(backtesting_router, prefix="/api/v1")
app.include_router(forecasting_router, prefix="/api/v1")