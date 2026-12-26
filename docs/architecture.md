# Architecture

## 1. Architectural style

A modular monolith is the right starting point for the MVP. It keeps deployment and debugging simple on a 4 GB RAM Windows machine while preserving clear boundaries between data ingestion, analytics, ML, API, and presentation.

Do not split into microservices in the MVP. Do not introduce Docker, Redis, message brokers, or always-on background infrastructure at this stage.

## 2. High-level flow

```text
Binance Public REST API / Historical Archive
                    |
                    v
          Data Provider Adapter
                    |
                    v
       Ingestion + Validation Layer
                    |
                    v
       Normalized OHLCV Data Contract
                    |
                    v
             PostgreSQL
                    |
          +---------+----------+
          |                    |
          v                    v
   Analytics / Features    ML Pipeline
          |                    |
          +---------+----------+
                    |
                    v
          FastAPI Application
                    |
                    v
       HTML / CSS / JavaScript UI
```

Backtesting and risk analytics consume validated historical candles and generated signals. They must not access future observations when calculating a decision at time `t`.

## 3. Main modules

### `app/core`
Application settings, logging configuration, shared exceptions, and security utilities.

### `app/api`
FastAPI routers and dependency wiring. Routers should remain thin and delegate business logic to services.

### `app/db`
SQLAlchemy engine/session setup and database dependencies.

### `app/models`
SQLAlchemy ORM models.

### `app/schemas`
Pydantic request and response schemas.

### `app/services`
Application use cases such as asset listing, candle retrieval, ingestion orchestration, and analytics access.

### `app/providers`
External data-source adapters. Provider-specific response formats must not leak into the rest of the application.

### `ml/features`
Feature calculations with explicit input/output contracts.

### `ml/training`
Training entry points and model configuration.

### `ml/evaluation`
Chronological evaluation, walk-forward validation, and metrics.

### `ml/inference`
Loading a registered model and producing validated predictions.

### `ml/backtesting`
Historical simulation and performance metrics.

### `frontend`
Static dashboard assets served separately during development or mounted by FastAPI later.

## 4. Data contract: candle

The canonical candle record should contain:

- `symbol`: normalized market symbol, e.g. `BTCUSDT`
- `interval`: candle interval, initially `1h` or `1d`
- `open_time`: UTC timestamp identifying the candle
- `close_time`: UTC timestamp identifying the candle close
- `open`, `high`, `low`, `close`: decimal price values
- `volume`: base-asset volume
- `quote_volume`: quote-asset volume, when available
- `trade_count`: number of trades, when available
- `source`: provider identifier

Recommended uniqueness constraint: `(symbol, interval, open_time)`.

Store timestamps consistently in UTC. Preserve source precision and avoid converting price/volume values to binary floating-point before persistence if exact decimal storage is required. ML feature frames may use numeric floating-point values after extraction.

## 5. Initial database entities

Keep the first schema small:

- `assets`: supported symbols and metadata.
- `candles`: normalized OHLCV time series.
- `ingestion_runs`: start/end, symbol, interval, status, records inserted/updated, and error summary.
- `model_runs`: model name/version, target, training window, parameters, metrics, and artifact reference.
- `backtest_runs`: strategy configuration, assumptions, date range, and summary metrics.

Add tables only when a concrete use case requires them.

## 6. Runtime model

- PostgreSQL runs as a locally installed service.
- FastAPI runs as a normal Python process.
- Ingestion and model training run as explicit CLI scripts initially.
- MLflow may be started locally when experiment tracking is introduced; it is not required for the first data-ingestion milestone.
- Avoid running every component simultaneously on the 4 GB RAM machine.

## 7. API boundaries

Initial resource groups:

- `/api/v1/health`
- `/api/v1/assets`
- `/api/v1/market/candles`
- `/api/v1/market/ingestion-runs`
- `/api/v1/analytics`
- `/api/v1/forecasts`
- `/api/v1/backtests`

Do not expose arbitrary provider URLs or unrestricted database query parameters to clients.

## 8. Security

- Keep configuration in environment variables and `.env` (ignored by Git).
- Validate all external and user-supplied input.
- Use SQLAlchemy parameterized operations.
- Restrict CORS to configured origins.
- Use bounded pagination/date ranges.
- Do not log credentials or sensitive headers.
- Authentication can be added when user-specific features are introduced; avoid adding an unnecessary login system before the MVP has users or private resources.
- Public market data integration must remain read-only.

## 9. Performance and reliability

- Add indexes for `(symbol, interval, open_time)` and common date-range access.
- Use upserts or equivalent idempotent writes.
- Apply request timeouts, bounded retries, and backoff for provider calls.
- Respect provider rate limits.
- Keep training out of latency-sensitive API request handlers.
- Benchmark with measured results; do not claim performance targets before testing.

## 10. Testing strategy

- Unit tests for parsing, validation, indicators, and metrics.
- Provider tests using mocked HTTP responses.
- Database integration tests against a test database.
- API tests for validation, pagination, and error handling.
- ML tests for chronological splitting and leakage prevention.
- Backtesting tests using small deterministic synthetic price series.
