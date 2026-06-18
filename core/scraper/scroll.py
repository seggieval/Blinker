import time
from playwright.sync_api import Page

def auto_scroll(page: Page, max_steps=40, delay=1.0):
    """
    Scroll the actual Facebook Marketplace feed container.
    """

    # This is the real scrollable container for Marketplace results
    container = page.query_selector("div[aria-label='Collection of Marketplace items']")

    # If FB changed label (rare), try fallback patterns
    if not container:
        container = page.query_selector("div[aria-label*='Marketplace']")

    if not container:
        print("• Could not find feed container. Using fallback mouse scroll.")
        return fallback_scroll(page, max_steps, delay)

    last_count = 0

    for i in range(max_steps):
        # Real content scroll
        page.evaluate(
            "(c) => c.scrollBy(0, 2000)",
            container
        )

        time.sleep(delay)

        items = page.query_selector_all("a[href*='/marketplace/item/']")
        count = len(items)

        print(f"• Scroll {i+1}/{max_steps} – items loaded: {count}")

        if count <= last_count:
            print("• No new items detected, stopping.")
            break

        last_count = count
    """
    Scroll the actual marketplace feed container. 
    Facebook Marketplace uses an internal div, not the window.
    """

    # Locate the real scrolling container
    container = page.query_selector("div[role='main']")
    if not container:
        print("• Could not find main container, fallback to mouse scrolling.")
        return fallback_scroll(page, max_steps, delay)

    last_count = 0

    for i in range(max_steps):
        # Scroll the real container down
        page.evaluate(
            "(container) => { container.scrollBy(0, 2000); }",
            container
        )

        time.sleep(delay)

        # count items
        items = page.query_selector_all("a[href*='/marketplace/item/']")
        count = len(items)

        print(f"• Scroll {i+1}/{max_steps} – items loaded: {count}")

        if count <= last_count:
            print("• No new items detected, stopping scroll.")
            break

        last_count = count


def fallback_scroll(page: Page, max_steps, delay):
    last_count = 0
    for i in range(max_steps):
        page.mouse.wheel(0, 2000)
        time.sleep(delay)
        items = page.query_selector_all("a[href*='/marketplace/item/']")
        count = len(items)
        print(f"• Fallback scroll {i+1}/{max_steps} – items loaded: {count}")
        if count <= last_count:
            break
        last_count = count

