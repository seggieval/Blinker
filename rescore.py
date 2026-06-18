import os

from core.database.db import fetch_recent_listings, get_conn
from core.scoring.stats_builder import build_stats
from core.scoring.scorer import score_listing, label_for_score
from core.notifier.telegram import send_telegram_message
from core.notifier.formatter import format_listing_for_telegram
from core.utils.config import load_env

load_env()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

ALERT_THRESHOLD = 25
RESCORE_LIMIT = int(os.getenv("RESCORE_LIMIT", "400"))


def rescore_all():
    stats = build_stats()
    listings = fetch_recent_listings(RESCORE_LIMIT)

    print(f"🔁 Rescoring {len(listings)} listings...")

    sent = 0
    updated = 0

    with get_conn() as conn:
        cur = conn.cursor()

        for item in listings:
            score = score_listing(item, stats)
            label = label_for_score(score)

            cur.execute(
                "UPDATE listings SET score = ? WHERE id = ?",
                (score, item["id"])
            )
            updated += 1

            if (
                score is not None
                and score >= ALERT_THRESHOLD
                and not item.get("alerted")
            ):
                item["score"] = score
                item["score_label"] = label

                sent_ok = send_telegram_message(
                    TOKEN, CHAT_ID,
                    format_listing_for_telegram(item)
                )

                if sent_ok:
                    cur.execute(
                        "UPDATE listings SET alerted = 1 WHERE id = ?",
                        (item["id"],)
                    )
                    sent += 1

        conn.commit()

    print(f"✓ Updated scores: {updated}")
    print(f"🚨 New alerts sent: {sent}")


if __name__ == "__main__":
    rescore_all()
