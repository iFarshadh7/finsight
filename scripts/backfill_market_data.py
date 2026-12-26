import asyncio
import time

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.market_data.assets import ASSETS
from app.market_data.nobitex_client import NobitexClient
from app.market_data.repository import CandleRepository
from app.market_data.schemas import parse_nobitex_candles
from app.models import CandleModel


# =========================
# Configuration
# =========================

RESOLUTION = "60"

TOTAL_DAYS = 90

BATCH_DAYS = 14

SECONDS_PER_DAY = 86400

CANDLE_SECONDS = 3600

MAX_RETRIES = 3

REQUEST_DELAY = 0.5


# =========================
# Database helpers
# =========================

def count_candles(symbol: str) -> int:
    with SessionLocal() as db:
        statement = (
            select(func.count())
            .select_from(CandleModel)
            .where(
                CandleModel.symbol == symbol,
                CandleModel.resolution == RESOLUTION,
            )
        )

        return db.scalar(statement) or 0


def save_candles(
    symbol: str,
    candles: list,
) -> int:

    if not candles:
        return 0

    with SessionLocal() as db:
        repository = CandleRepository(db)

        try:
            return repository.save_candles(
                symbol=symbol,
                resolution=RESOLUTION,
                candles=candles,
            )

        except Exception:
            db.rollback()
            raise


# =========================
# Request with retry
# =========================

async def fetch_with_retry(
    client: NobitexClient,
    symbol: str,
    from_time: int,
    to_time: int,
) -> dict:

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            return await client.get_klines(
                symbol=symbol,
                resolution=RESOLUTION,
                from_time=from_time,
                to_time=to_time,
            )

        except RuntimeError as exc:

            print(
                f"    Request error "
                f"({attempt}/{MAX_RETRIES}): {exc}"
            )

            if attempt == MAX_RETRIES:
                raise

            await asyncio.sleep(attempt * 2)

    raise RuntimeError("Request failed")


# =========================
# Historical backfill
# =========================

async def backfill_symbol(
    client: NobitexClient,
    symbol: str,
    now: int,
) -> dict:

    start_time = now - TOTAL_DAYS * SECONDS_PER_DAY

    batch_seconds = BATCH_DAYS * SECONDS_PER_DAY

    initial_count = count_candles(symbol)

    received_total = 0
    failed_batches = 0
    batch_number = 0

    print("\n" + "=" * 50)
    print(f"Asset: {symbol}")
    print(f"Existing candles: {initial_count}")
    print("=" * 50)

    current_start = start_time

    while current_start < now:

        current_end = min(
            current_start + batch_seconds,
            now,
        )

        batch_number += 1

        print(
            f"\n[{symbol}] Batch {batch_number}"
        )

        try:
            data = await fetch_with_retry(
                client=client,
                symbol=symbol,
                from_time=current_start,
                to_time=current_end,
            )

            parsed_candles = parse_nobitex_candles(data)

            # Remove duplicate timestamps within response.
            # Keep candles inside the requested interval.
            # Exclude candles that are still open.

            unique_candles = {
                candle.timestamp: candle
                for candle in parsed_candles
                if current_start <= candle.timestamp < current_end
                and candle.timestamp + CANDLE_SECONDS <= now
            }

            candles = sorted(
                unique_candles.values(),
                key=lambda candle: candle.timestamp,
            )

            processed = save_candles(
                symbol=symbol,
                candles=candles,
            )

            received_total += processed

            print(
                f"    Received: {len(parsed_candles)} | "
                f"Processed: {processed}"
            )

        except Exception as exc:

            failed_batches += 1

            print(f"    FAILED: {exc}")

        # Move to the next independent time interval.
        current_start = current_end

        await asyncio.sleep(REQUEST_DELAY)

    final_count = count_candles(symbol)

    added_count = final_count - initial_count

    print(f"\n{symbol} finished")
    print(f"    Before: {initial_count}")
    print(f"    After:  {final_count}")
    print(f"    New:    {added_count}")
    print(f"    Failed batches: {failed_batches}")

    return {
        "symbol": symbol,
        "before": initial_count,
        "after": final_count,
        "added": added_count,
        "processed": received_total,
        "failed_batches": failed_batches,
    }


# =========================
# Main pipeline
# =========================

async def main():

    if TOTAL_DAYS < 1:
        raise ValueError("TOTAL_DAYS must be positive")

    if BATCH_DAYS < 1:
        raise ValueError("BATCH_DAYS must be positive")

    now = int(time.time())

    client = NobitexClient(timeout=30.0)

    results = []

    print("\nFinSight Historical Data Backfill")
    print(f"Assets: {len(ASSETS)}")
    print(f"History: {TOTAL_DAYS} days")
    print(f"Batch size: {BATCH_DAYS} days")
    print(f"Resolution: {RESOLUTION}")
    print("Execution mode: Sequential")

    try:

        for symbol in ASSETS:

            try:
                result = await backfill_symbol(
                    client=client,
                    symbol=symbol,
                    now=now,
                )

                results.append(result)

            except Exception as exc:

                print(
                    f"\nCould not complete {symbol}: {exc}"
                )

                results.append({
                    "symbol": symbol,
                    "before": None,
                    "after": None,
                    "added": 0,
                    "processed": 0,
                    "failed_batches": 1,
                })

    finally:
        await client.close()

    # =========================
    # Final report
    # =========================

    print("\n" + "=" * 70)
    print("BACKFILL SUMMARY")
    print("=" * 70)

    total_added = 0
    total_failed = 0

    for result in results:

        total_added += result["added"]
        total_failed += result["failed_batches"]

        print(
            f"{result['symbol']:10} | "
            f"Before: {result['before']} | "
            f"After: {result['after']} | "
            f"New: {result['added']} | "
            f"Errors: {result['failed_batches']}"
        )

    print("=" * 70)

    print(f"Total new candles: {total_added}")
    print(f"Total failed batches: {total_failed}")

    if total_failed == 0:
        print("Status: COMPLETED WITHOUT REPORTED ERRORS")
    else:
        print("Status: COMPLETED WITH ERRORS")

    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())