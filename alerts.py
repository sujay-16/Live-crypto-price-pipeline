import csv
import os
from datetime import datetime
from storage import get_prices

ALERTS_FILE = "alerts.csv"
FIELDNAMES = ["timestamp", "coin", "old_price", "new_price", "change_pct", "direction"]


def _ensure_csv():
    if not os.path.exists(ALERTS_FILE):
        with open(ALERTS_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()


def detect_anomaly(coin: str, threshold: float = 2.0) -> dict | None:
    """
    Check if price moved more than `threshold` % in the last 5 minutes.
    Returns alert dict if triggered, None otherwise.
    """
    df = get_prices(coin, limit=10)
    if df.empty or len(df) < 2:
        return None

    latest = df.iloc[-1]["price_usd"]
    oldest = df.iloc[0]["price_usd"]

    if oldest == 0:
        return None

    change_pct = ((latest - oldest) / oldest) * 100

    if abs(change_pct) >= threshold:
        direction = "UP" if change_pct > 0 else "DOWN"
        alert = {
            "timestamp": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "coin": coin,
            "old_price": round(oldest, 2),
            "new_price": round(latest, 2),
            "change_pct": round(change_pct, 2),
            "direction": direction,
        }
        _log_alert(alert)
        return alert

    return None


def _log_alert(alert: dict):
    _ensure_csv()
    with open(ALERTS_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow(alert)


def check_all_coins(threshold: float = 2.0) -> list[dict]:
    """Check all tracked coins for anomalies."""
    alerts = []
    for coin in ["BTC", "ETH", "SOL"]:
        alert = detect_anomaly(coin, threshold)
        if alert:
            alerts.append(alert)
            print(f"ALERT: {coin} moved {alert['change_pct']}% {alert['direction']} "
                  f"(${alert['old_price']} → ${alert['new_price']})")
    return alerts