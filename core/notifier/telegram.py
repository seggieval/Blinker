import requests

def send_telegram_message(token, chat_id, text, disable_preview=False):
    if not token or not chat_id:
        print("Telegram: missing token/chat_id, skipping send.")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": disable_preview
    }
    try:
        resp = requests.post(url, json=payload, timeout=10)
        resp.raise_for_status()
        return True
    except requests.RequestException as exc:
        print(f"Telegram send failed: {exc}")
        return False
