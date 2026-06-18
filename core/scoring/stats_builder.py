# core/scoring/stats_builder.py

import os
import sqlite3
import math
from collections import defaultdict
from statistics import median

# Absolute hard floor — nothing below this ever enters stats
ABSOLUTE_PRICE_FLOOR = 800

# Make-based realistic minimums
PRICE_FLOOR = {
    "audi": 4000,
    "bmw": 4000,
    "mercedes": 4000,
    "mercedesbenz": 4000,
    "lexus": 3500,
    "toyota": 2500,
    "honda": 2500,
    "nissan": 2500,
    "mazda": 2000,
    "volkswagen": 2500,
    "kia": 2000,
    "hyundai": 2000,
    "subaru": 2500,
    "ford": 2000,
    "chevrolet": 2000,
}


def _percentile(sorted_list, pct):
    if not sorted_list:
        return None

    k = (len(sorted_list) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)

    if f == c:
        return sorted_list[int(k)]

    return sorted_list[f] * (c - k) + sorted_list[c] * (k - f)


def build_stats(db_path="data/blinker.db", min_samples=6) -> dict:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    window_days = int(os.getenv("STATS_WINDOW_DAYS", "90"))
    if window_days > 0:
        cur.execute("""
            SELECT make, model, price_num, mileage
            FROM listings
            WHERE
                make IS NOT NULL
                AND model IS NOT NULL
                AND price_num IS NOT NULL
                AND mileage IS NOT NULL
                AND price_num > 0
                AND mileage > 0
                AND timestamp >= datetime('now', ?)
        """, (f"-{window_days} days",))
    else:
        cur.execute("""
        SELECT make, model, price_num, mileage
        FROM listings
        WHERE
            make IS NOT NULL
            AND model IS NOT NULL
            AND price_num IS NOT NULL
            AND mileage IS NOT NULL
            AND price_num > 0
            AND mileage > 0
        """)

    buckets = defaultdict(list)

    for make, model, price, mileage in cur.fetchall():
        price = float(price)
        mileage = float(mileage)

        # --- HARD PRICE FILTERS ---
        if price < ABSOLUTE_PRICE_FLOOR:
            continue

        floor = PRICE_FLOOR.get(make)
        if floor and price < floor:
            continue

        key = f"{make}_{model}"
        buckets[key].append((price, mileage))

    conn.close()

    stats = {}

    for key, pts in buckets.items():
        if len(pts) < min_samples:
            continue

        prices = sorted(p for p, _ in pts)
        miles = sorted(m for _, m in pts)

        med_price = median(prices)
        p25 = _percentile(prices, 25)
        p10 = _percentile(prices, 10)

        # --- SANITY CLAMP (last defense) ---
        # If p10 is unrealistically low, discard it
        if p10 is not None and p10 < 0.4 * med_price:
            p10 = None

        if p25 is not None and p25 < 0.5 * med_price:
            p25 = None

        stats[key] = {
            "n": len(pts),
            "median_price": round(med_price, 2),
            "p25_price": round(p25, 2) if p25 else None,
            "p10_price": round(p10, 2) if p10 else None,
            "median_mileage": round(median(miles), 0),
        }

    return stats
