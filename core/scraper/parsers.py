import re

YEAR_MIN = 1980
YEAR_MAX = 2035

CAR_MAKES = [
    "Audi", "BMW", "Mercedes", "Toyota", "Honda", "Lexus", "Ford", "Chevrolet",
    "Hyundai", "Kia", "Volkswagen", "Nissan", "Subaru", "Mazda", "Jeep",
    "Dodge", "Ram", "GMC", "Volvo", "Porsche", "Tesla", "Acura", "Infiniti",
    "Cadillac", "Lincoln", "Buick", "Chrysler", "Mini", "Jaguar", "Land Rover"
]


def parse_price(price_str: str | None) -> int | None:
    """
    Convert something like '$13,500', 'CA$16,000', '1 234 $' to integer dollars.
    Returns None if it can't parse.
    """
    if not price_str:
        return None

    # Keep digits only
    digits = re.sub(r"[^\d]", "", price_str)
    if not digits:
        return None

    try:
        return int(digits)
    except ValueError:
        return None


def parse_year(text: str | None) -> int | None:
    if not text:
        return None

    candidates = re.findall(r"\b(19[89]\d|20[0-3]\d)\b", text)
    for c in candidates:
        year = int(c)
        if YEAR_MIN <= year <= YEAR_MAX:
            return year
    return None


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

    # '98k', '120k', '89k miles'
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

    # '120,000 miles', '89 000 mi'
    m = re.search(r"\b(\d{1,3}(?:[ ,.]?\d{3})+)\s*(?:mi|miles)\b", text, re.IGNORECASE)
    if m:
        num = re.sub(r"[^\d]", "", m.group(1))
        try:
            value = int(num)
            return value if value <= 400000 else None
        except ValueError:
            pass

    return None


def parse_make_model(title: str | None) -> tuple[str | None, str | None]:
    """
    Very simple heuristic:
    - find a known make word
    - take next token as model (Q7, A4, Camry, etc.)
    """
    if not title:
        return None, None

    tokens = title.split()
    if not tokens:
        return None, None

    # Find first token matching a known make
    for i, tok in enumerate(tokens):
        # Normalize case
        for make in CAR_MAKES:
            if tok.lower() == make.lower():
                model = None
                if i + 1 < len(tokens):
                    model = tokens[i + 1].strip(",/|")
                return make, model

    return None, None
