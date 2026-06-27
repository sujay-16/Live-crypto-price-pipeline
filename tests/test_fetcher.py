import sys
import os
from unittest.mock import patch, MagicMock
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fetcher import fetch_prices, COINS


def make_mock_response(data: dict):
    """Helper to create a mock requests response."""
    mock = MagicMock()
    mock.json.return_value = data
    mock.raise_for_status.return_value = None
    return mock


MOCK_API_RESPONSE = {
    "bitcoin": {
        "usd": 61000.0,
        "usd_market_cap": 1200000000000.0,
        "usd_24h_change": -1.5,
    },
    "ethereum": {
        "usd": 1600.0,
        "usd_market_cap": 190000000000.0,
        "usd_24h_change": -2.1,
    },
    "solana": {
        "usd": 68.0,
        "usd_market_cap": 30000000000.0,
        "usd_24h_change": -0.8,
    },
}


def test_fetch_prices_returns_dataframe():
    """fetch_prices should return a pandas DataFrame."""
    import pandas as pd
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    assert isinstance(df, pd.DataFrame)


def test_fetch_prices_has_correct_columns():
    """DataFrame should have all required columns."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    for col in ["coin", "price_usd", "market_cap", "change_24h", "fetched_at"]:
        assert col in df.columns, f"Missing column: {col}"


def test_fetch_prices_returns_three_coins():
    """Should return one row per coin — BTC, ETH, SOL."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    assert len(df) == 3


def test_fetch_prices_correct_symbols():
    """Coin symbols should be BTC, ETH, SOL."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    symbols = set(df["coin"].tolist())
    assert symbols == {"BTC", "ETH", "SOL"}


def test_fetch_prices_correct_btc_price():
    """BTC price should match the mocked API response."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    btc_row = df[df["coin"] == "BTC"].iloc[0]
    assert btc_row["price_usd"] == 61000.0


def test_fetch_prices_correct_eth_price():
    """ETH price should match the mocked API response."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    eth_row = df[df["coin"] == "ETH"].iloc[0]
    assert eth_row["price_usd"] == 1600.0


def test_fetch_prices_has_fetched_at_timestamp():
    """Each row should have a fetched_at timestamp."""
    from datetime import datetime
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)):
        df = fetch_prices()
    for val in df["fetched_at"]:
        assert isinstance(val, datetime)


def test_fetch_prices_calls_coingecko():
    """Should make a request to CoinGecko API."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)) as mock_get:
        fetch_prices()
    call_url = mock_get.call_args[0][0]
    assert "coingecko.com" in call_url


def test_fetch_prices_requests_all_coins():
    """API request should include all coin IDs."""
    with patch("fetcher.requests.get", return_value=make_mock_response(MOCK_API_RESPONSE)) as mock_get:
        fetch_prices()
    params = mock_get.call_args[1]["params"]
    for coin_id in COINS.keys():
        assert coin_id in params["ids"]