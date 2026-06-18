# Blinker

Blinker monitors Facebook Marketplace for car listings, scores them against historical price and mileage data, and sends Telegram alerts when it finds a good deal.

## How it works

1. **Scrape** — Playwright opens Facebook Marketplace with a persistent browser profile, scrolls search results, and extracts listing details.
2. **Store** — New listings are saved to a local SQLite database (`data/blinker.db`).
3. **Score** — Each listing is compared to median price/mileage stats for its make and model. Higher scores mean better value.
4. **Alert** — Listings with a score of 25+ trigger a Telegram message.

Score labels:


| Score | Label              |
| ----- | ------------------ |
| ≥ 40  | 🔥 INCREDIBLE DEAL |
| ≥ 25  | 💎 GOOD DEAL       |
| ≥ 10  | OK                 |
| < 10  | ❌ OVERPRICED       |


## Requirements

- Python 3.10+
- A Facebook account (logged in via the browser profile)
- A Telegram bot token and chat ID

## Setup

```bash
# Clone and enter the repo
git clone https://github.com/seggieval/Blinker.git
cd Blinker

# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install playwright requests
playwright install chromium
```

Create a `.env` file in the project root:

```env
# Required for alerts
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Marketplace search (optional — defaults shown)
MARKETPLACE_QUERY=cars for sale
MARKETPLACE_LOCATION=boston

# Scraper tuning (optional)
MARKETPLACE_MAX_STEPS=40
MARKETPLACE_DELAY=1.0

# Loop tuning (optional)
CYCLE_INTERVAL_SECONDS=1800
RESCORE_EVERY=3
CYCLE_JITTER_RATIO=0.15

# Scoring (optional)
STATS_WINDOW_DAYS=90
RESCORE_LIMIT=400
```

### Facebook login

On first run, Blinker opens a Chromium window using the `profile/` directory. Log in to Facebook manually — the session is saved for future runs. If login is not detected, the cycle is skipped and retried after the sleep interval.

## Usage

**Run the continuous monitor** (scrape → score → alert on a loop):

```bash
python run.py
```

**Run a single scrape cycle:**

```bash
python -m core.main
```

**Rescore existing listings** (useful after the stats database grows):

```bash
python rescore.py
```

## Project structure

```
Blinker/
├── run.py                  # Main loop (scrape + periodic rescore)
├── rescore.py              # Re-score stored listings and send missed alerts
├── core/
│   ├── main.py             # Single scrape/score/alert cycle
│   ├── scraper/            # Playwright marketplace scraper
│   ├── scoring/            # Stats builder and deal scorer
│   ├── database/           # SQLite storage
│   ├── notifier/           # Telegram alerts
│   └── utils/              # Config, parsing, normalization
├── debug/                  # DB inspection utilities
├── data/                   # SQLite database (gitignored)
└── profile/                # Browser session (gitignored)
```

## Debug tools

```bash
python debug/db_viewer.py    # Browse stored listings
python debug/db_stats.py       # View make/model price stats
python debug/debug_db.py       # Quick DB queries
```

## Notes

- Listings under $800 and dealership postings are filtered out before scoring.
- Alerts are sent once per listing (`alerted` flag in the database).
- The scraper runs with a visible browser (`headless=False`) to reduce detection risk.
- Use responsibly — respect Facebook's terms of service and rate limits.

