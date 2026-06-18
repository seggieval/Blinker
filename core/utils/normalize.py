import re

def normalize_title(title: str):
    """
    Extracts year/make/model from titles like:
    '2018 Audi Q5 Premium Plus'
    '2020 BMW 330i'
    """

    if not title:
        return {"year": None, "make": None, "model": None}

    parts = title.split()

    year = None
    make = None
    model = None

    # detect year
    if parts and parts[0].isdigit() and len(parts[0]) == 4:
        year = int(parts[0])
        if len(parts) > 1:
            make = parts[1].lower()
        if len(parts) > 2:
            model = parts[2].lower()

    return {"year": year, "make": make, "model": model}
