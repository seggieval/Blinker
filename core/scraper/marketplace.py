from playwright.sync_api import sync_playwright, Error
from core.scraper.selectors import extract_item_data
import time


def check_facebook_login(
    profile_dir="profile",
    headless=False,
    timeout_ms=10000,
    wait_for_login=False,
    max_wait_s=300,
) -> bool:
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir=profile_dir,
            headless=headless,
            args=[
                "--disable-notifications",
                "--disable-blink-features=AutomationControlled",
            ],
        )

        page = browser.pages[0] if browser.pages else browser.new_page()
        page.goto("https://www.facebook.com/marketplace/", wait_until="domcontentloaded", timeout=timeout_ms)

        def is_login_page() -> bool:
            try:
                if "login" in page.url or "checkpoint" in page.url:
                    return True
                if page.query_selector("input[name='email'], input#email, form#login_form"):
                    return True
                return False
            except Error:
                # Navigation in progress; treat as not-ready and retry.
                return True

        def has_session_cookie() -> bool:
            cookies = browser.cookies("https://www.facebook.com")
            return any(c.get("name") == "c_user" and c.get("value") for c in cookies)

        page.wait_for_load_state("domcontentloaded")
        if not is_login_page() and has_session_cookie():
            browser.close()
            return True

        if not wait_for_login:
            browser.close()
            return False

        deadline = time.time() + max_wait_s
        while time.time() < deadline:
            page.wait_for_timeout(1000)
            try:
                page.wait_for_load_state("domcontentloaded", timeout=1000)
            except Error:
                pass
            if not is_login_page() and has_session_cookie():
                browser.close()
                return True

        browser.close()
        return False

def scrape_marketplace(query, location, max_steps, delay):
    url = f"https://www.facebook.com/marketplace/{location}/search?sortBy=creation_time_descend&query={query}&exact=false"

    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(
            user_data_dir="profile",
            headless=False,
            args=[
                "--disable-notifications",
                "--disable-blink-features=AutomationControlled"
            ]
        )

        page = browser.pages[0]
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_selector("a[href*='/marketplace/item/']")

        # Click the middle of the page so PageDown affects the feed
        page.mouse.click(200, 100)
        page.focus("body")
        time.sleep(0.5)

        seen = {}  # url -> data

        for step in range(max_steps):
          print(f"• Step {step+1}/{max_steps} – DOM items:", 
                len(page.query_selector_all("a[href*='/marketplace/item/']")))
      
          # extract all items on the page at once
          parsed = extract_item_data(page)
          for data in parsed:
              url = data.get("url")
              if url and url not in seen:
                  seen[url] = data
      
          page.keyboard.press("PageDown")
          time.sleep(delay)


        browser.close()

    results = list(seen.values())
    print(f"• Total unique items collected: {len(results)}")
    return results
