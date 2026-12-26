# Problem Definition

## 1. Product summary

FinSight is an open-source, local-first financial intelligence platform focused initially on cryptocurrency spot markets. It collects public market data, converts it into consistent time-series records, computes analytical features, evaluates forecasting models, and presents market and model-performance information through an API and a lightweight web dashboard.

FinSight is a research and decision-support tool. It is not an investment adviser and does not execute trades.

## 2. Problem

Market data is fragmented across endpoints and historical files. A user who wants to study several assets often has to write separate scripts for ingestion, cleaning, indicator calculation, model training, backtesting, and visualization. Results can be difficult to reproduce, and careless time-series validation can create misleading performance claims.

FinSight aims to bring these workflows into one maintainable application with explicit data contracts, repeatable experiments, and transparent evaluation.

## 3. Target users

- Developers learning or demonstrating production-oriented Python, backend, and ML engineering.
- Quantitative-research learners who need a reproducible local research workflow.
- Users who want to inspect public crypto market history and experiment with forecasting and risk metrics.

## 4. MVP market universe

| Symbol | Asset |
|---|---|
| BTCUSDT | Bitcoin |
| ETHUSDT | Ethereum |
| SOLUSDT | Solana |
| BNBUSDT | BNB |
| XRPUSDT | XRP |
| ADAUSDT | Cardano |

Market: Binance Spot. Quote asset: USDT. Initial candle intervals: 1h and 1d.

The symbol list must be configurable through an Asset Registry rather than duplicated throughout application code. The ingestion layer must verify that a configured symbol is currently available and trading before collecting it.

## 5. Core user outcomes

1. Retrieve recent public OHLCV candles for supported symbols.
2. Import historical candles and update them incrementally.
3. Detect malformed, duplicated, missing, or out-of-order records.
4. Inspect price, volume, return, volatility, and technical features.
5. Train simple forecasting baselines and compare them with stronger models.
6. Evaluate predictions chronologically and with walk-forward procedures.
7. Run backtests with explicit fees and slippage assumptions.
8. Inspect model performance and data-quality status in a dashboard.

## 6. Functional requirements

### Data
- Public, read-only Binance Spot market-data integration.
- Historical and incremental ingestion.
- Normalized candle schema with UTC timestamps.
- Idempotent writes: re-ingesting the same candle must not create duplicates.
- Retry and rate-limit-aware behavior.
- Data-quality reports and ingestion logs.

### Analytics
- OHLCV charts.
- Returns and rolling returns.
- Moving averages, RSI, MACD, and realized volatility.
- Drawdown and asset-correlation analysis.

### Machine learning
- Establish a naive baseline before complex models.
- Predict a clearly defined target, initially next-period return or direction.
- Prevent target leakage and look-ahead bias.
- Use chronological train/validation/test splits and walk-forward evaluation.
- Report metrics and model limitations, not just a single accuracy score.
- Persist model metadata and evaluation results.

### Risk and backtesting
- Historical simulation only; no live orders.
- Include configurable transaction fees and slippage.
- Compare strategy results with buy-and-hold.
- Report equity curve, total return, volatility, and maximum drawdown.
- Clearly document assumptions and limitations.

### API and UI
- FastAPI endpoints for assets, candles, analytics, forecasts, and backtests.
- Request validation and consistent error responses.
- Lightweight dashboard with charts and clear data timestamps.
- Pagination or bounded date ranges for potentially large responses.

## 7. Non-functional requirements

- Runs locally on Windows without Docker.
- No paid API or subscription is required for the MVP.
- Modular providers and services.
- Automated unit and integration tests.
- Secure configuration; no secrets committed to Git.
- Efficient bounded queries and database indexes.
- Reproducible model experiments.
- Clear setup instructions and graceful handling of external API failures.

## 8. Out of scope

- Automated trading, portfolio execution, or exchange account access.
- Futures, margin, leverage, and derivatives in the first release.
- Gold and other non-crypto markets in the MVP.
- Mandatory cloud hosting.
- Paid data vendors.
- Deep learning until classical baselines are validated.

## 9. Success criteria

The MVP is considered usable when a new user can install the project locally, configure PostgreSQL, ingest and view candles for the six configured symbols, run the test suite, calculate core analytics, train and evaluate at least one baseline model without temporal leakage, and execute a documented historical backtest.

No profitability or prediction-accuracy guarantee is part of the success criteria.
