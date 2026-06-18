import os
import time
import random

from core.main import start_blinker
from core.scraper.marketplace import check_facebook_login
from rescore import rescore_all
from core.utils.config import load_env

if __name__ == "__main__":
    load_env()

    interval_s = int(os.getenv("CYCLE_INTERVAL_SECONDS", "1800"))
    rescore_every = int(os.getenv("RESCORE_EVERY", "3"))
    query = os.getenv("MARKETPLACE_QUERY")
    location = os.getenv("MARKETPLACE_LOCATION")
    max_steps = int(os.getenv("MARKETPLACE_MAX_STEPS", "40"))
    delay = float(os.getenv("MARKETPLACE_DELAY", "1.0"))
    jitter_ratio = float(os.getenv("CYCLE_JITTER_RATIO", "0.15"))

    cycle = 0
    while True:
        cycle += 1
        print(f"⏱️ Cycle {cycle} starting...")
        if not check_facebook_login(wait_for_login=True, max_wait_s=300):
            print("⚠️ Facebook login not detected. Skipping cycle.")
            sleep_s = int(interval_s * random.uniform(1 - jitter_ratio, 1 + jitter_ratio))
            print(f"🕒 Sleeping {sleep_s}s...")
            time.sleep(max(5, sleep_s))
            continue
        cycle_delay = delay * random.uniform(1 - jitter_ratio, 1 + jitter_ratio)
        cycle_steps = max(5, int(max_steps * random.uniform(1 - jitter_ratio, 1 + jitter_ratio)))
        start_blinker(query, location, max_steps=cycle_steps, delay=cycle_delay)

        if rescore_every > 0 and cycle % rescore_every == 0:
            print("🔄 Running rescore...")
            rescore_all()

        sleep_s = int(interval_s * random.uniform(1 - jitter_ratio, 1 + jitter_ratio))
        print(f"🕒 Sleeping {sleep_s}s...")
        time.sleep(max(5, sleep_s))
