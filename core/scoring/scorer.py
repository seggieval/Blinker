# core/scoring/scorer.py

import re
from datetime import datetime

CURRENT_YEAR = datetime.now().year


def parse_engine(engine) -> float | None:
    """
    Accepts:
    - float (already parsed) -> return as-is
    - str ('3.0t', 'v6', etc.) -> parse
    - None -> None
    """
    if engine is None:
        return None

    # Already numeric
    if isinstance(engine, (int, float)):
        return float(engine)

    # Legacy string fallback
    if isinstance(engine, str):
        t = engine.lower()

        m = re.search(r"(\d\.\d)", t)
        if m:
            return float(m.group(1))

        if "v8" in t:
            return 4.0
        if "v6" in t:
            return 3.0

    return None


def score_listing(item: dict, stats: dict) -> float | None:
    make = item.get("make")
    model = item.get("model")
    year = item.get("year")
    price = item.get("price_num")
    mileage = item.get("mileage")

    engine = parse_engine(item.get("engine"))

    if not make or not model:
        return None

    key = f"{make}_{model}"
    if key not in stats:
        return None

    if not price or not mileage:
        return None

    try:
        price = float(price)
        mileage = float(mileage)
    except Exception:
        return None

    s = stats[key]
    median_price = s.get("median_price")
    median_mileage = s.get("median_mileage")

    if not median_price or not median_mileage:
        return None

    # -------------------------
    # BASE PRICE SCORE
    # -------------------------
    base = (median_price - price) / median_price * 100.0

    # -------------------------
    # MILEAGE ADJUSTMENT
    # -------------------------
    ratio = mileage / median_mileage
    if ratio > 1.3:
        base -= (ratio - 1.3) * 25
    elif ratio < 0.7:
        base += (0.7 - ratio) * 20

    # -------------------------
    # YEAR BONUS
    # -------------------------
    if year:
        age = CURRENT_YEAR - year
        base += max(0, 8 - age) * 1.2

    # -------------------------
    # ENGINE BONUS
    # -------------------------
    if engine:
        if engine >= 3.0:
            base += 6
        elif engine < 2.0:
            base -= 4

    # Clamp
    base = max(min(base, 80), -60)

    return round(base, 1)


def label_for_score(score):
    if score is None:
        return "NO SCORE"
    if score >= 40:
        return "🔥 INCREDIBLE DEAL"
    if score >= 25:
        return "💎 GOOD DEAL"
    if score >= 10:
        return "OK"
    return "❌ OVERPRICED"


def score_listings(listings, stats):
    out = []
    for item in listings:
        s = score_listing(item, stats)
        item["score"] = s
        item["score_label"] = label_for_score(s)
        out.append(item)
    return out
