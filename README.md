# FinSight

<p align="center">
  <strong>Open-Source Crypto Market Intelligence, Forecasting & Risk Analytics</strong>
</p>

<p align="center">
  <em>Understand the market. Test the assumptions. Measure the risk.</em>
</p>

<p align="center">
  <a href="https://github.com/iFarshadh7/finsight/releases/tag/v0.1.0"><img src="https://img.shields.io/badge/release-v0.1.0-blue" alt="Release v0.1.0"></a>
  <a href="https://github.com/iFarshadh7/finsight"><img src="https://img.shields.io/badge/status-active%20development-orange" alt="Active development"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.12-blue" alt="Python 3.12"></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/API-FastAPI-009688" alt="FastAPI"></a>
  <a href="https://github.com/iFarshadh7/finsight/stargazers"><img src="https://img.shields.io/github/stars/iFarshadh7/finsight?style=social" alt="GitHub stars"></a>
</p>

**FinSight** is a free, open-source, local-first financial intelligence platform for cryptocurrency market analysis. It brings market data ingestion, technical indicators, machine-learning experiments, walk-forward evaluation, backtesting, and portfolio risk analytics into one application.

> **Persian dashboard:** The current FinSight dashboard interface is in **Persian (فارسی)**. Market analytics, forecasting results, and backtesting information are presented through a local web interface.

FinSight is built around one principle: **a forecast is only meaningful when its assumptions, limitations, and historical performance can also be examined.**

---

## At a glance

| | |
|---|---|
| Product | Cryptocurrency market analysis and research platform |
| Market data provider | Nobitex public market-data API |
| Market type | Spot |
| Initial assets | BTC, ETH, SOL, BNB, XRP, ADA (USDT pairs) |
| Main interval | 1-hour candles; daily data is also supported |
| Backend | Python 3.12, FastAPI |
| Database | PostgreSQL, SQLAlchemy 2, Alembic |
| Analytics & ML | NumPy, Pandas, scikit-learn |
| Dashboard | Persian UI, HTML, CSS, JavaScript, Chart.js |
| Execution | Local-first; Docker is not required |

## Explore FinSight

### Market data
- Retrieve public OHLCV market candles from Nobitex.
- Validate, normalize, deduplicate, and store historical market data.
- Work with six initial markets: `BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `BNBUSDT`, `XRPUSDT`, and `ADAUSDT`.
- Backfill historical candles and inspect locally stored data.

### Technical and statistical analytics
- Returns and moving averages.
- RSI and MACD.
- Volatility and drawdown.
- Correlation and portfolio performance metrics.

### Machine-learning research
- Experimental forecasting workflows for returns and market direction.
- Chronological and walk-forward model evaluation.
- Comparison against simple baselines.
- Prediction and evaluation metrics designed to make model limitations visible.

### Backtesting and risk analytics
- Historical strategy simulation with transaction fees and slippage.
- Buy-and-hold benchmark comparison.
- Trade statistics, equity curves, and drawdown analysis.
- Portfolio and correlation analytics.

### API and Persian dashboard
- FastAPI backend with interactive API documentation.
- Persian-language dashboard for market analytics, forecasts, and backtesting results.
- PostgreSQL persistence for historical market data.

---

## Forecasting model: continuously evolving

FinSight's machine-learning model is **under active development and continuous improvement**. The forecasting pipeline is being iteratively updated: features, model configurations, training procedures, and evaluation methods are reviewed and refined as development progresses.

Improving prediction quality is an ongoing objective. **The model is continuously being developed and updated with the aim of improving forecasting accuracy; however, no increase in accuracy or future performance is guaranteed.**

Every new model iteration should be evaluated on chronological data and compared with appropriate baselines. A newer model is not automatically a better model: measured performance can improve, remain unchanged, or deteriorate as methods and datasets change.

**Current status:** forecasting is experimental and not production-grade. In the current recorded backtest, the tested strategy underperformed the buy-and-hold benchmark and incurred substantial simulated trading costs. This result is disclosed deliberately: FinSight is a research and development project, not a promise of profitable predictions.

Do not interpret forecasts as certainty or use them as the sole basis for financial decisions.

---

## Dashboard

The current dashboard is presented in **Persian (فارسی)**. It brings market information, analytics, forecasts, and backtesting results together in one local interface.

<!-- Add a real dashboard screenshot here when it has been committed to the repository. -->
<!-- Example: ![FinSight Persian Dashboard](assets/finsight-dashboard.png) -->

## Architecture

FinSight follows a modular, local-first architecture:

```text
Nobitex Public Market API
          |
          v
   Market Data Adapter
          |
          v
 Validation & Normalization
          |
          v
       PostgreSQL
          |
    +-----+------+
    |            |
    v            v
 Analytics    ML / Evaluation
    |            |
    +-----+------+
          |
          v
       FastAPI
          |
          v
 Persian Web Dashboard
```

The application is intentionally structured as a modular monolith to keep local development, deployment, and debugging manageable. Docker, Redis, paid data services, and automated trading are not required.

## Quick start

### 1. Prerequisites

- Windows 10/11.
- Python 3.12.
- PostgreSQL installed and running.
- Git.

### 2. Clone the repository

```powershell
git clone https://github.com/iFarshadh7/finsight.git
cd finsight
```

### 3. Create and activate a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
```

Confirm that Python 3.12 is active.

### 4. Install dependencies

```powershell
python -m pip install -r requirements-lock.txt
```

### 5. Configure PostgreSQL

Create a PostgreSQL database named `finsight`, then copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set your local database connection string:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/finsight
```

Replace the placeholder with your own local PostgreSQL password. **Never commit your real `.env` file or credentials.**

### 6. Apply database migrations

```powershell
alembic upgrade head
```

### 7. Start the API

From the project root:

```powershell
python -m uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

### 8. Start the Persian dashboard

Open a second PowerShell window and run:

```powershell
cd frontend
python -m http.server 5500
```

Open the dashboard at http://127.0.0.1:5500.

### 9. Populate historical market data

From the project root:

```powershell
python -m scripts.backfill_market_data
python -m scripts.check_market_data
```

The backfill script retrieves historical candles for the configured markets. Review its date range and interval settings before starting a large backfill.

---

## Run tests

With the virtual environment active, run this command from the project root:

```powershell
python -m pytest -q
```

The automated test suite covers core application behavior, analytics, validation, and backtesting. Test results may change as the codebase evolves; run the suite against the exact revision you use.

## API

The backend provides API routes for market data, analytics, correlation, performance, dashboard overview, portfolio analysis, forecasting, and backtesting.

For the authoritative list of available routes and request schemas, start the application and visit:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`
- Health check: `http://127.0.0.1:8000/health`

## Project structure

```text
finsight/
├── app/
│   ├── api/routes/       # FastAPI route handlers
│   ├── analytics/        # Indicators, portfolio, risk and backtesting
│   ├── core/             # Application configuration
│   ├── db/               # Database setup
│   ├── market_data/      # Market-data provider and schemas
│   └── models/           # Data models
├── alembic/              # Database migrations
├── frontend/             # Persian web dashboard
├── ml/                   # Machine-learning code and experiments
├── notebooks/            # Research notebooks
├── scripts/              # Data backfill and maintenance scripts
├── tests/                # Automated tests
├── .env.example          # Example local configuration
├── requirements.txt
└── requirements-lock.txt
```

## Roadmap

FinSight is actively evolving. Ongoing and planned work includes:

- Improving data-quality checks and ingestion reliability.
- Iterating on forecasting features, model training, and evaluation.
- Comparing models with stronger baselines and robust walk-forward tests.
- Expanding backtesting realism and risk analytics.
- Improving dashboard usability and visual explanations.
- Introducing experiment tracking and model-monitoring capabilities as the architecture matures.

Roadmap items are development goals, not promises of a release date or model performance.

## Responsible use

- FinSight is an educational, analytical, and research tool.
- Forecasts are experimental and may be inaccurate or fail under changing market conditions.
- Historical backtest results do not predict future performance.
- Backtests depend on assumptions about fees, slippage, execution, data quality, and timing.
- The current project does not execute trades or connect to user exchange accounts.
- Nothing in this repository is financial, investment, or trading advice.

**Never use experimental forecasts as a substitute for independent research and risk management.**

## Contributing

Issues, bug reports, testing feedback, and thoughtful pull requests are welcome.

If you propose a forecasting change, include the evaluation method and baseline comparison—not just a headline accuracy number.

1. Fork the repository.
2. Create a focused feature branch.
3. Add or update tests.
4. Run `python -m pytest -q`.
5. Open a pull request describing the change and how it was validated.

## License

A license has not yet been selected for this repository. Until a license file is added, do not assume that the code is available for unrestricted reuse, redistribution, or commercial use.

---

<p align="center">
  <strong>FinSight — Measure first. Forecast responsibly.</strong>
</p>
