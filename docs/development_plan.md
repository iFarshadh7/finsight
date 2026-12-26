# Development Plan

The project is built in small, verifiable milestones. Each milestone ends with tests, a review, and a logical Git commit.

## Milestone 0 — Foundation (first coding session)

- Confirm Python installation and architecture.
- Create and activate a virtual environment.
- Initialize Git and repository structure.
- Add project metadata, ignore rules, and basic documentation.
- Verify imports and run a minimal pytest test.

**Exit criteria:** clean local environment and first successful test.

## Milestone 1 — Market data provider

- Define provider interface.
- Implement Binance public REST client.
- Retrieve exchange information.
- Validate the six configured symbols.
- Retrieve a small sample of 1h and 1d klines.
- Add parsing, timeout, retry, and mocked provider tests.

**Exit criteria:** reliable sample retrieval and normalized candle records.

## Milestone 2 — Data quality and persistence

- Define SQLAlchemy models.
- Configure PostgreSQL and Alembic.
- Add unique constraints and indexes.
- Implement idempotent candle upsert.
- Add ingestion-run records and data-quality checks.

**Exit criteria:** repeated ingestion does not create duplicates and records survive restart.

## Milestone 3 — Analytics and features

- Returns, moving averages, RSI, MACD, volatility, drawdown.
- Validate indicator calculations against deterministic examples.
- Add bounded analytics queries.

**Exit criteria:** reproducible features for stored candles.

## Milestone 4 — ML baseline

- Define prediction target and horizon.
- Establish naive baseline.
- Build chronological splits and walk-forward evaluation.
- Train initial scikit-learn model.
- Record metrics and model metadata.

**Exit criteria:** reproducible evaluation without leakage.

## Milestone 5 — Backtesting and risk

- Define strategy and signal contracts.
- Add fees and slippage.
- Compare against buy-and-hold.
- Add deterministic backtesting tests.

**Exit criteria:** documented, reproducible backtest results.

## Milestone 6 — API and dashboard

- Build versioned FastAPI endpoints.
- Add validation, pagination, and error handling.
- Build dashboard charts with Chart.js.

**Exit criteria:** user can explore assets, candles, analytics, and model results locally.

## Milestone 7 — Hardening and release

- Security review and tests.
- Performance profiling and load tests.
- CI workflow and dependency checks.
- Installation guide, screenshots, changelog, and release notes.

## Working rules

- Do not add a dependency without a clear need.
- Do not add Docker, Redis, or microservices to the MVP.
- Do not train deep learning models before a trustworthy baseline exists.
- Do not claim model profitability.
- Never use random train/test splitting for time-series forecasting.
- Keep each pull request or commit focused and reviewable.
