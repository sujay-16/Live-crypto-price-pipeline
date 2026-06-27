import streamlit as st
import plotly.graph_objects as go
import time
from storage import get_prices, get_latest_prices
import csv
import os

st.set_page_config(
    page_title="Crypto Pipeline Dashboard",
    page_icon="",
    layout="wide",
)

st.title("Live Crypto Price Dashboard")
st.caption("Auto-refreshes every 60 seconds · Data from CoinGecko")

# --- Latest prices ---
latest = get_latest_prices()

if latest.empty:
    st.warning("No data yet. Run `python scheduler.py` first to start collecting prices.")
    st.stop()

col1, col2, col3 = st.columns(3)
cols = {"BTC": col1, "ETH": col2, "SOL": col3}

for _, row in latest.iterrows():
    coin = row["coin"]
    price = row["price_usd"]
    change = row["change_24h"]
    with cols.get(coin, col1):
        st.metric(
            label=f"{coin} / USD",
            value=f"${price:,.2f}",
            delta=f"{change:.2f}% (24h)",
        )

st.divider()

# --- Price history charts ---
st.subheader("Price History")

tab1, tab2, tab3 = st.tabs(["Bitcoin (BTC)", "Ethereum (ETH)", "Solana (SOL)"])

for tab, coin in zip([tab1, tab2, tab3], ["BTC", "ETH", "SOL"]):
    with tab:
        df = get_prices(coin, limit=100)
        if df.empty:
            st.info(f"No history yet for {coin}")
        else:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["fetched_at"],
                y=df["price_usd"],
                mode="lines+markers",
                name=coin,
                line=dict(color="#534AB7", width=2),
                marker=dict(size=4),
            ))
            fig.update_layout(
                xaxis_title="Time (UTC)",
                yaxis_title="Price (USD)",
                height=350,
                margin=dict(l=0, r=0, t=20, b=0),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
            )
            st.plotly_chart(fig, use_container_width=True)

# --- Alerts ---
st.divider()
st.subheader("Recent Alerts")

if os.path.exists("alerts.csv"):
    with open("alerts.csv", "r") as f:
        rows = list(csv.DictReader(f))
    if rows:
        for alert in reversed(rows[-5:]):
            direction = alert["direction"]
            emoji = "🔺" if direction == "UP" else "🔻"
            st.warning(
                f"{emoji} **{alert['coin']}** moved **{alert['change_pct']}%** {direction} "
                f"(${alert['old_price']} → ${alert['new_price']}) at {alert['timestamp']}"
            )
    else:
        st.info("No alerts triggered yet.")
else:
    st.info("No alerts triggered yet.")

# --- Auto refresh ---
st.divider()
st.caption("Next refresh in 60 seconds...")
time.sleep(60)
st.rerun()