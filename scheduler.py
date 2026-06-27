from apscheduler.schedulers.blocking import BlockingScheduler
from fetcher import fetch_prices
from storage import save_prices, needs_backfill
from alerts import check_all_coins
from datetime import datetime


def run_pipeline():
    """Fetch prices, save to DB, and check for alerts."""
    try:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching prices...")
        df = fetch_prices()
        save_prices(df)
        print(df[["coin", "price_usd", "change_24h"]].to_string(index=False))
        check_all_coins()
    except Exception as e:
        print(f"Pipeline error: {e}")


if __name__ == "__main__":
    print("Starting crypto pipeline...")

    # Backfill immediately if data is stale
    if needs_backfill():
        print("Backfilling stale data...")
        run_pipeline()

    scheduler = BlockingScheduler()
    scheduler.add_job(run_pipeline, "interval", seconds=60)
    print("Scheduler running — fetching every 60 seconds. Press Ctrl+C to stop.")

    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("Scheduler stopped.")