# Live Crypto Price Pipeline + Dashboard 📈

A real-time data pipeline that fetches Bitcoin, Ethereum, and Solana prices every 60 seconds, stores them in a local database, detects price anomalies, and displays everything on a live auto-refreshing dashboard.

---

## Dashboard Preview

![Live Crypto Dashboard](screenshot1.png)
![Live Crypto Dashboard](screenshot2.png)
---

## Features

- Fetches **live BTC, ETH, SOL prices** from CoinGecko API — no API key needed
- Stores every snapshot in **SQLite via SQLAlchemy** — persistent across runs
- **Auto-refreshes every 60 seconds** — dashboard always shows latest data
- **Price spike detection** — alerts when a coin moves more than 2% in 5 minutes
- **Backfill on startup** — fetches immediately if data is stale
- **Tabbed price history charts** per coin using Plotly
- Logs all alerts to `alerts.csv` with timestamp and direction

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.10 | Core language |
| CoinGecko API | Free real-time crypto prices |
| SQLAlchemy | ORM + database abstraction |
| SQLite | Local persistent storage |
| Pandas | Data transformation |
| APScheduler | Background job scheduling |
| Streamlit | Live web dashboard |
| Plotly | Interactive price charts |
| pytest | Automated testing |

---

## Project Structure

```
Live-crypto-price-pipeline/
├── fetcher.py       # CoinGecko API integration → Pandas DataFrame
├── storage.py       # SQLAlchemy read/write + backfill logic
├── models.py        # PriceSnapshot table definition
├── scheduler.py     # Runs pipeline every 60 seconds
├── alerts.py        # Price spike detection + CSV logging
├── dashboard.py     # Streamlit live dashboard
├── crypto.db
├── tests/
│   ├── test_fetcher.py
│   └── test_alerts.py
├── .env             # Database URL (gitignored)
├── .env.example     # Template
└── requirements.txt
```

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/sujay-16/Live-crypto-price-pipeline.git
cd Live-crypto-price-pipeline
```

### 2. Create a virtual environment with Python 3.10
```bash
python3.10 -m venv venv
source venv/bin/activate   # Mac/Linux
# venv\Scripts\activate    # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
```

Default `.env` uses SQLite — no setup needed:
```env
DATABASE_URL=sqlite:///crypto.db
```

---

## Usage

### Step 1 — Test the fetcher (no database needed)
```bash
python fetcher.py
```
Expected output:
```
coin  price_usd   market_cap  change_24h           fetched_at
 BTC   61215.00 1.22e+12      -1.84      2026-06-25 11:02:53
 ETH    1634.91 1.97e+11      -1.62      2026-06-25 11:02:53
 SOL      68.23 3.96e+10      -1.06      2026-06-25 11:02:53
```

### Step 2 — Start the pipeline
```bash
python scheduler.py
```
Fetches and stores prices every 60 seconds. Let it run in the background.

### Step 3 — Launch the dashboard (new terminal tab)
```bash
source venv/bin/activate
streamlit run dashboard.py
```
Opens at `http://localhost:8501` — auto-refreshes every 60 seconds.

---

## How It Works

```
CoinGecko API (free, no key)
       ↓
fetcher.py → Pandas DataFrame
       ↓
storage.py → SQLite (via SQLAlchemy)
       ↓
alerts.py → checks for 2%+ price spike in last 5 min
       ↓
dashboard.py → Streamlit + Plotly live charts
```

---

## Price Alerts

Alerts trigger when any coin moves more than **2%** in 5 minutes. They appear as:
- A warning banner on the dashboard
- A logged row in `alerts.csv`
- A terminal print from the scheduler

Adjust the threshold in `alerts.py`:
```python
check_all_coins(threshold=2.0)  # change to 1.0 for more sensitive alerts
```

---

## Running Tests

```bash
pytest tests/ -v
```

---


## Author

**Sujay R** — [github.com/sujay-16](https://github.com/sujay-16)
