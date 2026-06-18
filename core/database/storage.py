# core/database/storage.py

import json
import sqlite3
from pathlib import Path
from core.database.db import upsert_listing, DB_PATH
from core.utils.url import normalize_fb_url

DATA_DIR = Path("data")
RESULTS_JSON = DATA_DIR / "results.json"
MIN_PRICE_FLOOR = 800


def _is_blocked_listing(item: dict) -> bool:
    price_num = item.get("price_num")
    if price_num is not None:
        try:
            if float(price_num) < MIN_PRICE_FLOOR:
                return True
        except (TypeError, ValueError):
            pass

    raw_mileage = item.get("raw_mileage") or ""
    return "dealership" in str(raw_mileage).lower()


def store_new_listings(items):
    """
    Return only NEW listings by URL.
    Does NOT write full data, just filters new ones based on URL presence.
    """
    DATA_DIR.mkdir(exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    new_items = []

    for item in items:
        if _is_blocked_listing(item):
            continue

        url = normalize_fb_url(item.get("url"))
        if not url:
            continue

        cur.execute("SELECT 1 FROM listings WHERE url = ?", (url,))
        exists = cur.fetchone()

        if not exists:
            new_items.append(item)

    conn.close()
    return new_items


def save_results_to_json(listings: list[dict]):
    """
    For debugging / inspection in results.json.
    """
    DATA_DIR.mkdir(exist_ok=True)
    with open(RESULTS_JSON, "w") as f:
        json.dump(listings, f, indent=4)


def save_listings_to_db(listings: list[dict]):
    """
    Persist full listing objects (with normalized fields) into SQLite.
    """
    for listing in listings:
        upsert_listing(listing)
