# core/database/db.py

import sqlite3
from pathlib import Path
from contextlib import contextmanager

from core.utils.url import normalize_fb_url
from core.utils.model_normalizer import normalize_listing_title

DATA_DIR = Path("data")
DB_PATH = DATA_DIR / "blinker.db"


# --------------------------------------------------
# DB INIT
# --------------------------------------------------

def init_db():
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE,

            title TEXT,
            price TEXT,
            price_num INTEGER,
            location TEXT,
            mileage INTEGER,
            raw_mileage TEXT,
            posted_time TEXT,

            condition TEXT,
            drivetrain TEXT,
            engine TEXT,
            transmission TEXT,
            body_style TEXT,

            year INTEGER,
            make TEXT,
            model TEXT,
            model_key TEXT,

            score REAL,
            alerted INTEGER DEFAULT 0,   -- 🔒 prevents duplicate Telegram alerts

            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# --------------------------------------------------
# CONNECTION HELPER
# --------------------------------------------------

@contextmanager
def get_conn():
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


# --------------------------------------------------
# UPSERT LISTING
# --------------------------------------------------

def upsert_listing(listing: dict) -> bool:
    url = normalize_fb_url(listing.get("url"))
    if not url:
        return False

    price_num = listing.get("price_num")
    if price_num is not None:
        try:
            if float(price_num) < 800:
                return False
        except (TypeError, ValueError):
            pass

    raw_mileage = listing.get("raw_mileage") or ""
    if "dealership" in str(raw_mileage).lower():
        return False

    norm = normalize_listing_title(listing.get("title", ""))
    if not norm:
        return False

    listing["year"] = norm["year"]
    listing["make"] = norm["make"]
    listing["model"] = norm["model"]
    listing["model_key"] = norm["model_key"]

    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO listings (
                url, title, price, price_num, location,
                mileage, raw_mileage, posted_time,
                condition, drivetrain, engine, transmission, body_style,
                year, make, model, model_key,
                score
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(url) DO UPDATE SET
                title = excluded.title,
                price = excluded.price,
                price_num = excluded.price_num,
                location = excluded.location,
                mileage = excluded.mileage,
                raw_mileage = excluded.raw_mileage,
                posted_time = excluded.posted_time,
                condition = excluded.condition,
                drivetrain = excluded.drivetrain,
                engine = excluded.engine,
                transmission = excluded.transmission,
                body_style = excluded.body_style,
                year = excluded.year,
                make = excluded.make,
                model = excluded.model,
                model_key = excluded.model_key,
                score = excluded.score
                -- ⚠️ alerted intentionally NOT touched
            """,
            (
                url,
                listing.get("title"),
                listing.get("price"),
                listing.get("price_num"),
                listing.get("location"),
                listing.get("mileage"),
                listing.get("raw_mileage"),
                listing.get("posted_time"),
                listing.get("condition"),
                listing.get("drivetrain"),
                listing.get("engine"),
                listing.get("transmission"),
                listing.get("body_style"),
                listing["year"],
                listing["make"],
                listing["model"],
                listing["model_key"],
                listing.get("score"),
            )
        )
        conn.commit()
        return True


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def is_known_url(url: str) -> bool:
    url = normalize_fb_url(url)
    if not url:
        return False

    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM listings WHERE url = ?", (url,))
        return cur.fetchone() is not None


def fetch_all_listings():
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                id, url, title, price, price_num, location,
                mileage, raw_mileage, posted_time,
                condition, drivetrain, engine, transmission, body_style,
                year, make, model, model_key,
                score, alerted
            FROM listings
        """)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def fetch_recent_listings(limit: int):
    if limit <= 0:
        return []

    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                id, url, title, price, price_num, location,
                mileage, raw_mileage, posted_time,
                condition, drivetrain, engine, transmission, body_style,
                year, make, model, model_key,
                score, alerted
            FROM listings
            ORDER BY id DESC
            LIMIT ?
        """, (limit,))
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, row)) for row in cur.fetchall()]


def mark_alerted(url: str) -> bool:
    url = normalize_fb_url(url)
    if not url:
        return False

    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE listings SET alerted = 1 WHERE url = ?", (url,))
        conn.commit()
        return cur.rowcount > 0
