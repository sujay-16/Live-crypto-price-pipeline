from sqlalchemy import Column, Integer, String, Float, DateTime, create_engine
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class PriceSnapshot(Base):
    __tablename__ = "price_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    coin = Column(String(20), nullable=False)
    price_usd = Column(Float, nullable=False)
    market_cap = Column(Float, nullable=True)
    change_24h = Column(Float, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<PriceSnapshot {self.coin} ${self.price_usd} @ {self.fetched_at}>"


def get_engine(database_url: str):
    return create_engine(database_url)


def create_tables(engine):
    Base.metadata.create_all(engine)