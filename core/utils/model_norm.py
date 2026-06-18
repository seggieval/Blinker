import re

KNOWN_MAKES = [
    "audi", "bmw", "mercedes", "mercedes-benz", "benz",
    "toyota", "honda", "ford", "chevrolet", "chevy",
    "hyundai", "kia", "nissan", "lexus", "infiniti",
    "volkswagen", "vw", "mazda", "subaru", "jeep",
    "dodge", "ram", "volvo", "porsche", "jaguar",
    "land rover", "range rover", "mini", "tesla"
]

def normalize_model(title: str) -> dict:
    """
    Extract year/make/model from ANY random FB Marketplace title.
    Works even with trash formatting.
    """
    t = title.lower()

    # --- YEAR ---
    year = None
    m = re.search(r"\b(20\d{2}|19\d{2})\b", t)
    if m:
        year = int(m.group(1))

    # --- MAKE ---
    make = None
    for mk in KNOWN_MAKES:
        if mk in t:
            make = mk.replace("mercedes-benz", "mercedes")
            break

    # fallback: first token
    if not make:
        parts = title.split()
        if len(parts) > 0:
            make = parts[0].lower()

    # --- MODEL ---
    model = None

    # detect patterns like q5, a6, s90, x5, 328i, f150
    m2 = re.search(r"\b([a-zA-Z]{1,3}[- ]?\d{1,4}[a-zA-Z]*)\b", t)
    if m2:
        model = m2.group(1).replace("-", "").replace(" ", "").lower()

    # fallback: "the word after make"
    if not model:
        parts = title.lower().split()
        if make in parts:
            idx = parts.index(make)
            if idx + 1 < len(parts):
                candidate = parts[idx + 1]
                if len(candidate) <= 6:
                    model = candidate

    return {
        "year": year,
        "make": make,
        "model": model
    }
