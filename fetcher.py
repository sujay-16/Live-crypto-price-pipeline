import requests
import pandas as pd
from datetime import datetime

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

COINS = {
    "bitcoin": "BTC",
    "ethereum": "ETH",
    "solana": "SOL",
}


def fetch_prices() -> pd.DataFrame:
    """
    Fetch live prices for BTC, ETH, SOL from CoinGecko.
    Returns a DataFrame with columns: coin, price_usd, market_cap, change_24h, fetched_at
    No API key needed.
    """
    response = requests.get(
        COINGECKO_URL,
        params={
            "ids": ",".join(COINS.keys()),
            "vs_currencies": "usd",
            "include_market_cap": "true",
            "include_24hr_change": "true",
        },
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()

    rows = []
    fetched_at = datetime.utcnow()

    for coin_id, symbol in COINS.items():
        coin_data = data.get(coin_id, {})
        rows.append({
            "coin": symbol,
            "price_usd": coin_data.get("usd", 0),
            "market_cap": coin_data.get("usd_market_cap", 0),
            "change_24h": coin_data.get("usd_24h_change", 0),
            "fetched_at": fetched_at,
        })

    df = pd.DataFrame(rows)
    return df


if __name__ == "__main__":
    df = fetch_prices()
    print(df.to_string(index=False))