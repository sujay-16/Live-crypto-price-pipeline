import os
import pandas as pd
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from dotenv import load_dotenv
from models import PriceSnapshot, get_engine, create_tables

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://localhost/crypto_db")
engine = get_engine(DATABASE_URL)
create_tables(engine)


def save_prices(df: pd.DataFrame):
    """Insert a DataFrame of price snapshots into the database."""
    with Session(engine) as session:
        for _, row in df.iterrows():
            snapshot = PriceSnapshot(
                coin=row["coin"],
                price_usd=row["price_usd"],
                market_cap=row["market_cap"],
                change_24h=row["change_24h"],
                fetched_at=row["fetched_at"],
            )
            session.add(snapshot)
        session.commit()


def get_prices(coin: str, limit: int = 100) -> pd.DataFrame:
    """Retrieve the most recent price snapshots for a given coin."""
    with Session(engine) as session:
        rows = (
            session.query(PriceSnapshot)
            .filter(PriceSnapshot.coin == coin)
            .order_by(PriceSnapshot.fetched_at.desc())
            .limit(limit)
            .all()
        )
    if not rows:
        return pd.DataFrame()

    return pd.DataFrame([{
        "coin": r.coin,
        "price_usd": r.price_usd,
        "market_cap": r.market_cap,
        "change_24h": r.change_24h,
        "fetched_at": r.fetched_at,
    } for r in rows]).sort_values("fetched_at")


def get_latest_prices() -> pd.DataFrame:
    """Get the single most recent price for each coin."""
    with Session(engine) as session:
        results = []
        for coin in ["BTC", "ETH", "SOL"]:
            row = (
                session.query(PriceSnapshot)
                .filter(PriceSnapshot.coin == coin)
                .order_by(PriceSnapshot.fetched_at.desc())
                .first()
            )
            if row:
                results.append({
                    "coin": row.coin,
                    "price_usd": row.price_usd,
                    "market_cap": row.market_cap,
                    "change_24h": row.change_24h,
                    "fetched_at": row.fetched_at,
                })
    return pd.DataFrame(results)


def needs_backfill(threshold_minutes: int = 5) -> bool:
    """Return True if last saved price is older than threshold."""
    with Session(engine) as session:
        last = (
            session.query(PriceSnapshot)
            .order_by(PriceSnapshot.fetched_at.desc())
            .first()
        )
    if not last:
        return True
    return datetime.utcnow() - last.fetched_at > timedelta(minutes=threshold_minutes)