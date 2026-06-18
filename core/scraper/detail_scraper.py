from playwright.sync_api import sync_playwright
import time, re


# =====================================================================
# META EXTRACTORS
# =====================================================================

def extract_posted_time(lines):
    for l in lines:
        if "Listed" in l and "ago" in l:
            return l.strip()
    return None


def extract_condition(text):
    t = text.lower()
    if "clean title" in t: return "clean title"
    if "salvage" in t: return "salvage"
    if "rebuilt" in t: return "rebuilt title"
    return None


def extract_drivetrain(text):
    t = text.lower()
    if "awd" in t or "quattro" in t: return "awd"
    if "fwd" in t or "front wheel" in t: return "fwd"
    if "rwd" in t or "rear wheel" in t: return "rwd"
    return None


def extract_engine(text):
    t = text.lower()

    # Prefer explicit displacement
    m = re.search(r"\b(\d\.\d)\s*[lt]", t)
    if m:
        return float(m.group(1))

    # Fallback: V engines
    if "v8" in t:
        return 4.0
    if "v6" in t:
        return 3.0

    return None


def extract_transmission(text):
    t = text.lower()
    if "automatic" in t: return "automatic"
    if "manual" in t: return "manual"
    return None


def extract_body_style(text):
    t = text.lower()
    for s in ["suv", "sedan", "coupe", "wagon", "convertible", "hatchback"]:
        if s in t:
            return s
    return None


# =====================================================================
# MAIN SCRAPER (ONLY REQUIRED FIELDS)
# =====================================================================

def scrape_detail(url: str) -> dict:

    data = {
        "url": url,
        "posted_time": None,
        "condition": None,
        "drivetrain": None,
        "engine": None,
        "transmission": None,
        "body_style": None,
    }

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(
                user_data_dir="profile",
                headless=False,
                args=[
                    "--disable-notifications",
                    "--disable-blink-features=AutomationControlled",
                ],
            )

            page = browser.new_page()
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(900)

            full_text = page.inner_text("body")
            lines = [l.strip() for l in full_text.split("\n") if l.strip()]

            data["posted_time"] = extract_posted_time(lines)
            data["condition"] = extract_condition(full_text)
            data["drivetrain"] = extract_drivetrain(full_text)
            data["engine"] = extract_engine(full_text)
            data["transmission"] = extract_transmission(full_text)
            data["body_style"] = extract_body_style(full_text)

            browser.close()

    except Exception as e:
        data["error"] = str(e)

    return data
