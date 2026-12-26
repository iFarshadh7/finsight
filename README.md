# FinSight

**Open-Source Financial Intelligence & Forecasting Platform**

FinSight is a local-first platform for collecting public cryptocurrency market data, validating and storing it, calculating market features, evaluating forecasting models, and exploring risk and backtesting results.

## MVP scope

- Binance Spot public market data only (no API key and no trading permissions).
- Initial symbols: `BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `BNBUSDT`, `XRPUSDT`, `ADAUSDT`.
- Initial intervals: `1h` and `1d`.
- Local execution on Windows; no Docker or Docker Compose.
- Backend: Python + FastAPI.
- Database: PostgreSQL + SQLAlchemy 2 + Alembic.
- ML: scikit-learn first; XGBoost only after a baseline is established.
- Frontend: HTML, CSS, vanilla JavaScript, Chart.js.
- Tests: pytest.

## Non-goals for MVP

- Automated trading or exchange account connections.
- Paid APIs or mandatory external AI services.
- Gold/XAU data.
- Deep learning models before reliable baselines and evaluation exist.

## Project status

Planning and foundation stage. Implementation will be developed incrementally, with tests and review at each milestone.

## Documentation

- [Problem definition](docs/problem_definition.md)
- [Architecture](docs/architecture.md)
- [Data sources](docs/data_sources.md)
- [Development plan](docs/development_plan.md)

## Local-first principles

1. Core functionality must run locally without paid services.
2. Public market data is read-only; FinSight does not place orders.
3. No secrets are required for public Binance market data.
4. Data quality, reproducibility, and honest model evaluation take priority over flashy predictions.
5. Models must be evaluated using chronological or walk-forward splits, never random shuffling of time series.

## License

License selection is intentionally pending until the repository owner chooses and verifies the intended open-source license.
