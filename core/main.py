import os

from core.scraper.marketplace import scrape_marketplace
from core.database.storage import store_new_listings
from core.database.db import init_db, upsert_listing, mark_alerted
from core.scoring.stats_builder import build_stats
from core.scoring.scorer import score_listings
from core.utils.model_normalizer import normalize_listing_title
from core.utils.config import load_env

from core.notifier.telegram import send_telegram_message
from core.notifier.formatter import format_listing_for_telegram

load_env()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
ALERT_THRESHOLD = 25

def start_blinker(query: str | None = None, location: str | None = None,
                  max_steps: int | None = None, delay: float | None = None):
    print("⚡ Blinker starting...")
    init_db()

    query = query or os.getenv("MARKETPLACE_QUERY", "cars for sale")
    location = location or os.getenv("MARKETPLACE_LOCATION", "boston")
    if max_steps is None:
        max_steps = int(os.getenv("MARKETPLACE_MAX_STEPS", "40"))
    if delay is None:
        delay = float(os.getenv("MARKETPLACE_DELAY", "1.0"))

    raw = scrape_marketplace(query, location, max_steps=max_steps, delay=delay)
    new_items = store_new_listings(raw)

    clean = []
    for item in new_items:
        price_num = item.get("price_num")
        if price_num is not None:
            try:
                if float(price_num) < 800:
                    continue
            except (TypeError, ValueError):
                pass

        raw_mileage = item.get("raw_mileage") or ""
        if "dealership" in str(raw_mileage).lower():
            continue

        norm = normalize_listing_title(item["title"])

        if not norm:
            continue

        combined = {**item, **norm}
        clean.append(combined)

    stats = build_stats()
    scored = score_listings(clean, stats)

    for item in scored:
        upserted = upsert_listing(item)
        if not upserted:
            continue
        score = item.get("score")
        if score is not None and score >= ALERT_THRESHOLD:
            sent = send_telegram_message(
                TOKEN, CHAT_ID, format_listing_for_telegram(item)
            )
            if sent:
                mark_alerted(item.get("url"))

    print(f"✓ Done. Clean scored listings: {len(scored)}")
    return len(scored)
