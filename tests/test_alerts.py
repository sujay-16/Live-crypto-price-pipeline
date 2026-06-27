import sys
import os
import csv
import tempfile
import pandas as pd
import pytest
from unittest.mock import patch
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import alerts as alerts_module


@pytest.fixture(autouse=True)
def temp_alerts_csv(tmp_path, monkeypatch):
    """Redirect alerts CSV to a temp file for each test."""
    temp_file = str(tmp_path / "test_alerts.csv")
    monkeypatch.setattr(alerts_module, "ALERTS_FILE", temp_file)
    yield temp_file


def make_price_df(prices: list[float], coin: str = "BTC") -> pd.DataFrame:
    """Helper to create a mock price DataFrame."""
    now = datetime.utcnow()
    rows = []
    for i, price in enumerate(prices):
        rows.append({
            "coin": coin,
            "price_usd": price,
            "market_cap": 1000000000.0,
            "change_24h": 0.0,
            "fetched_at": now - timedelta(minutes=len(prices) - i),
        })
    return pd.DataFrame(rows)


def test_no_alert_when_price_stable():
    """Should return None when price change is below threshold."""
    stable_prices = [61000.0, 61010.0, 61005.0, 61008.0]
    df = make_price_df(stable_prices)
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert result is None


def test_alert_triggered_on_price_spike_up():
    """Should return an alert when price rises more than threshold."""
    prices = [60000.0, 60200.0, 60800.0, 61300.0]  # ~2.2% rise
    df = make_price_df(prices)
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert result is not None
    assert result["direction"] == "UP"


def test_alert_triggered_on_price_drop():
    """Should return an alert when price drops more than threshold."""
    prices = [61000.0, 60500.0, 59900.0, 59700.0]  # ~2.1% drop
    df = make_price_df(prices)
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert result is not None
    assert result["direction"] == "DOWN"


def test_alert_contains_required_fields():
    """Alert dict should contain all required fields."""
    prices = [60000.0, 61300.0]  # >2% rise
    df = make_price_df(prices)
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert result is not None
    for field in ["timestamp", "coin", "old_price", "new_price", "change_pct", "direction"]:
        assert field in result, f"Missing field: {field}"


def test_alert_coin_name_correct():
    """Alert should contain the correct coin name."""
    prices = [60000.0, 61300.0]
    df = make_price_df(prices, coin="ETH")
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("ETH", threshold=2.0)
    assert result is not None
    assert result["coin"] == "ETH"


def test_alert_logged_to_csv(temp_alerts_csv):
    """Alert should be written to the CSV file."""
    prices = [60000.0, 61300.0]
    df = make_price_df(prices)
    with patch("alerts.get_prices", return_value=df):
        alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert os.path.exists(temp_alerts_csv)
    with open(temp_alerts_csv) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["coin"] == "BTC"


def test_no_alert_when_insufficient_data():
    """Should return None when there's only one data point."""
    df = make_price_df([61000.0])
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert result is None


def test_no_alert_on_empty_data():
    """Should return None when DataFrame is empty."""
    df = pd.DataFrame()
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.detect_anomaly("BTC", threshold=2.0)
    assert result is None


def test_check_all_coins_returns_list():
    """check_all_coins should return a list."""
    df = make_price_df([61000.0, 61010.0])
    with patch("alerts.get_prices", return_value=df):
        result = alerts_module.check_all_coins(threshold=2.0)
    assert isinstance(result, list)