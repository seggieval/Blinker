import re

from core.utils.url import normalize_fb_url
from core.utils.parse import parse_mileage

def clean_price(raw):
    if not raw:
        return None
    # keep only the first line
    cleaned = raw.split("\n")[0].strip()
    return cleaned

def extract_numeric_price(text):
    """Extract first numeric price for filtering & machine logic."""
    import re
    nums = re.findall(r"[\d,]+", text)
    if not nums:
        return None
    return int(nums[0].replace(",", ""))

def is_location(text):
    # e.g. "Boston, MA"
    if "," not in text:
        return False
    parts = text.split(",")
    if len(parts) != 2:
        return False
    return (
        parts[0].strip().replace(" ", "").isalpha() and
        parts[1].strip().replace(" ", "").isalpha()
    )

def extract_item_data(page):
    items = []

    cards = page.query_selector_all("a[href*='/marketplace/item/']")

    for card in cards:
        # --------------------------------------------
        # URL
        # --------------------------------------------
        raw_url = card.get_attribute("href")
        if raw_url and raw_url.startswith("/"):
            raw_url = "https://www.facebook.com" + raw_url
        url = normalize_fb_url(raw_url)

        spans = card.query_selector_all("span")

        raw_price = None
        price = None
        title = None
        location = None
        mileage = None
        raw_mileage = None

        for s in spans:
            txt = (s.inner_text() or "").strip()

            # PRICE --------------------------------------------
            if "$" in txt and raw_price is None:
                raw_price = txt
                price = clean_price(txt)
                continue

            # MILEAGE --------------------------------------------
            if mileage is None and re.search(r"\bmi\b|\bmiles?\b", txt.lower()):
                raw_mileage = txt
                mileage = parse_mileage(txt)
                continue

            # LOCATION --------------------------------------------
            if location is None and is_location(txt):
                location = txt
                continue

            # TITLE --------------------------------------------
            if title is None:
                if not txt:
                    continue
                if "$" in txt or "miles" in txt.lower():
                    continue
                title = txt

        # numeric price for machine scoring
        price_num = extract_numeric_price(price) if price else None

        items.append({
            "url": url,
            "title": title,
            "raw_price": raw_price,
            "price": price,          # cleaned price string
            "price_num": price_num,  # numeric integer (15000)
            "location": location,
            "mileage": mileage,
            "raw_mileage": raw_mileage,
        })

    return items
