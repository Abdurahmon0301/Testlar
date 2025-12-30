import requests
import json

def send_telegram_message(chat_id, message):
    token = "8405563935:AAGtFtWkbKClt28kSAmzcTvTJsdYm7dB7Pg"
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    if not isinstance(message, str):
        message = json.dumps(message, ensure_ascii=False, indent=2)

    data = {
        "chat_id": chat_id,
        "text": message
    }

    response = requests.post(url, data=data)
    return response.json()
