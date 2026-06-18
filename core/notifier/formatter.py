# core/notifier/formatter.py

import html

def format_listing_for_telegram(item):
    s = item.get("score_label", "NO SCORE")
    sc = item.get("score")
    line1 = f"{s} ({sc})" if sc is not None else s

    title = item.get("title") or "N/A"
    price = item.get("price") or "N/A"
    mileage = item.get("mileage") or "N/A"
    url = item.get("url") or "N/A"

    return (
        f"{html.escape(str(line1))}\n"
        f"{html.escape(str(title))}\n"
        f"Price: {html.escape(str(price))}\n"
        f"Mileage: {html.escape(str(mileage))}\n"
        f"{html.escape(str(url))}"
    )
