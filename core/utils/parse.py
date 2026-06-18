import re

def parse_mileage(text: str | None) -> int | None:
    """
    Extract mileage like:
    - '98k miles'
    - '120,000 mi'
    - '89 000 miles'
    """
    if not text:
        return None

    lower = text.lower()
    # Ignore marketplace distance labels like "12 miles away"
    if "away" in lower:
        return None

    m = re.search(r"\b(\d{1,3})(?:[., ]?\d{3})*\s*[kK]\b", text)
    if m:
        try:
            value = int(m.group(1)) * 1000
            return value if value <= 400000 else None
        except ValueError:
            pass

    # '300 miles'
    m = re.search(r"\b(\d{1,3})\s*(?:mi|miles)\b", text, re.IGNORECASE)
    if m:
        try:
            value = int(m.group(1))
            return value if value <= 400000 else None
        except ValueError:
            pass

    m = re.search(r"\b(\d{1,3}(?:[ ,.]?\d{3})+)\s*(?:mi|miles)\b", text, re.IGNORECASE)
    if m:
        num = re.sub(r"[^\d]", "", m.group(1))
        try:
            value = int(num)
            return value if value <= 400000 else None
        except ValueError:
            pass

    return None
