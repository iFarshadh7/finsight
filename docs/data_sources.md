# Data Sources

## Primary provider: Binance Spot public market data

The MVP uses Binance public market-data endpoints only. No account API key, trading permission, or account connection is required for these public endpoints.

### REST base URL

Prefer the market-data-only host:

`https://data-api.binance.vision`

Relevant endpoints:

- `GET /api/v3/exchangeInfo` — inspect available symbols and trading status.
- `GET /api/v3/klines` — retrieve OHLCV candles.
- `GET /api/v3/ticker/24hr` — retrieve 24-hour ticker statistics when needed.
- `GET /api/v3/ticker/price` — retrieve current symbol prices when needed.
- `GET /api/v3/time` — compare with exchange server time.

Official market-data-only endpoint documentation:
https://github.com/binance/binance-spot-api-docs/blob/master/faqs/market_data_only.md

General REST API documentation:
https://developers.binance.com/en/docs/products/spot/rest-api

### Configured symbols

- `BTCUSDT`
- `ETHUSDT`
- `SOLUSDT`
- `BNBUSDT`
- `XRPUSDT`
- `ADAUSDT`

These are configuration defaults, not an assumption that a symbol will always remain tradable. At runtime, verify symbol availability and status using `exchangeInfo`.

### Initial intervals

- `1h`
- `1d`

The provider supports many additional intervals, but they are intentionally excluded from the first milestone.

### Candle fields

Binance kline responses contain open time, open, high, low, close, volume, close time, quote asset volume, trade count, taker-buy volumes, and an unused field. The adapter should parse only documented fields and map them into FinSight's canonical candle contract.

### Pagination and incremental updates

- Respect the endpoint's maximum page size and request-weight limits as documented by Binance.
- Use time boundaries to fetch older pages.
- For updates, request candles after the most recently stored open time, while safely reprocessing the latest candle if needed.
- Do not treat the currently forming candle as final. Mark or exclude it from finalized historical analytics until its close time has passed.
- Use UTC consistently.
- Implement timeout, bounded retry, exponential backoff, and explicit handling for rate-limit responses.

## Historical archive

Binance also publishes historical public market data through:

https://data.binance.vision/

Official repository and format details:
https://github.com/binance/binance-public-data

The archive provides daily and monthly files. Spot kline archives can be useful for bootstrapping history without repeatedly paging the REST API. Verify file format, timestamps, and checksums where supplied. The archive documentation notes a timestamp-unit change for Spot data from 2025 onward; the importer must handle this carefully rather than assuming every archive timestamp has the same unit.

## Data limitations

- Public market data availability and access can vary by region, network, or policy.
- Binance data represents Binance Spot markets, not a universal consolidated market price.
- USDT is a quote asset and may not equal one US dollar at every moment.
- Historical archives may be corrected or updated.
- API responses can be delayed or temporarily unavailable.
- No data source guarantees future market behavior.

## Provider abstraction

The rest of the application must depend on an internal provider interface, not Binance-specific response structures. This makes it possible to add another provider or a CSV import source later without rewriting analytics or ML code.

## Source terms

Before publishing, redistributing, or using the data in a commercial deployment, review the current Binance terms and applicable data-use conditions. This project should link to the relevant terms rather than claim unrestricted rights to redistribute raw exchange data.
