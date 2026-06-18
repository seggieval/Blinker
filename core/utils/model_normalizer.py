# core/utils/model_normalizer.py

import re

KNOWN_MAKES = [
    "audi", "bmw", "mercedes", "mercedes-benz", "benz",
    "toyota", "honda", "ford", "chevrolet", "chevy",
    "hyundai", "kia", "nissan", "lexus", "infiniti",
    "volkswagen", "vw", "mazda", "subaru", "jeep",
    "dodge", "ram", "volvo", "porsche", "jaguar",
    "tesla", "mini", "land rover", "range rover"
]

BAD_TITLE_KEYWORDS = [
    "financing", "we finance", "bad credit", "no credit",
    "dealership", "auto sales", "motors"
]

# ❌ NEVER allowed as model names
BLOCKED_MODEL_TOKENS = {
    # trims / packages
    "s", "se", "le", "lx", "ex", "xl", "xlt",
    "sport", "touring", "premium", "limited", "edition",
    "elite", "platinum", "signature", "prestige",
    "base", "plus", "carbon", "luxury", "ultimate", "grand", "touring",
    "avant", "allroad", "vr6", "tfsi", "fsi", "tsi", "4d", "executive",

    # drivetrains / marketing
    "awd", "fwd", "rwd", "xdrive", "quattro", "4matic",

    # body styles / noise
    "sedan", "wagon", "suv", "coupe", "convertible",
    "hatchback", "truck", "van", "series", "class"
}

ENGINE_PATTERN = re.compile(r"\b(\d\.\d)\s*[lt]?\b", re.I)
V_ENGINE_PATTERN = re.compile(r"\bv(6|8|10|12)\b", re.I)


def is_valid_title(title: str) -> bool:
    t = title.lower()
    if len(t.split()) < 3:
        return False
    if any(bad in t for bad in BAD_TITLE_KEYWORDS):
        return False
    if not re.search(r"\b(19\d{2}|20\d{2})\b", t):
        return False
    return True


def extract_engine_from_title(title: str) -> float | None:
    """
    STRICT title-only engine extraction.
    Conservative by design.
    """
    t = title.lower()

    m = ENGINE_PATTERN.search(t)
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None

    v = V_ENGINE_PATTERN.search(t)
    if v:
        return {
            "6": 3.0,
            "8": 4.0,
            "10": 5.0,
            "12": 6.0
        }.get(v.group(1))

    return None


def normalize_listing_title(title: str) -> dict | None:
    if not title or not is_valid_title(title):
        return None

    tokens = title.lower().split()

    # ---- YEAR ----
    year = None
    for tok in tokens:
        if re.fullmatch(r"(19\d{2}|20\d{2})", tok):
            year = int(tok)
            break

    # ---- MAKE ----
    make = None
    make_idx = None
    for i, tok in enumerate(tokens):
        for mk in KNOWN_MAKES:
            mk_clean = mk.replace("-", "")
            if tok == mk or tok == mk_clean:
                make = mk_clean
                make_idx = i
                break
        if make:
            break

    if not make or make_idx is None:
        return None

    # ---- MODEL ----
    model = None

    for tok in tokens[make_idx + 1 : make_idx + 6]:
        clean = re.sub(r"[^a-z0-9]", "", tok)

        if not clean:
            continue
        if clean in BLOCKED_MODEL_TOKENS:
            continue
        if re.fullmatch(r"\d{4}", clean):  # year noise
            continue

        # strong alphanumeric models: a4, q7, x3, s60
        if re.fullmatch(r"[a-z]{1,3}\d{1,3}", clean):
            model = clean
            break

        # alpha models, length guard prevents "se", "lt", etc.
        if clean.isalpha() and 3 <= len(clean) <= 10:
            model = clean
            break

    if not model:
        return None

    engine = extract_engine_from_title(title)

    make_model = f"{make}_{model}"
    model_key = f"{make_model}_{year}" if year else make_model

    return {
        "year": year,
        "make": make,
        "model": model,
        "engine": engine,          # title-only, safe
        "make_model": make_model,
        "model_key": model_key,
    }
