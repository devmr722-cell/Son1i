import requests
import json
import time

# ==========================
# CONFIGURATION
# ==========================

BOT_TOKEN = "8487109009:AAHS-iW06QtNcTvvWt15jTmb6HldbMXABTE"
EXTERNAL_API_URL = "https://ayaanmods.site/number.phn"


ADMIN_ID = 7850342400

BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Dummy HTTPS server URL (educational placeholder)
DUMMY_HTTPS_SERVER = "https://example.com"

offset = 0


# ==========================
# TELEGRAM FUNCTIONS
# ==========================

def send_message(chat_id, text, reply_markup=None, parse_mode=None):
    url = BASE_URL + "/sendMessage"

    data = {
        "chat_id": chat_id,
        "text": text
    }

    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)

    if parse_mode:
        data["parse_mode"] = parse_mode

    try:
        requests.post(url, data=data, timeout=30)
    except Exception as e:
        print("Send Error:", e)


def get_updates(offset_value):
    url = BASE_URL + "/getUpdates"

    params = {
        "timeout": 30,
        "offset": offset_value
    }

    try:
        response = requests.get(url, params=params, timeout=35)
        return response.json()
    except Exception as e:
        print("Polling Error:", e)
        return {"ok": False, "result": []}


# ==========================
# KEYBOARD
# ==========================

keyboard = {
    "keyboard": [
        [
            {
                "text": "📱 Phone Lookup"
            }
        ]
    ],
    "resize_keyboard": True,
    "one_time_keyboard": False
}


# ==========================
# PHONE LOOKUP
# ==========================

def lookup_number(number):
    try:
        url = EXTERNAL_API_URL + str(number)

        response = requests.get(url, timeout=30)

        try:
            return response.json()
        except Exception:
            return {
                "status": response.status_code,
                "response": response.text
            }

    except Exception as e:
        return {
            "error": str(e)
        }


# ==========================
# MAIN LOOP
# ==========================

print("Bot Started...")

while True:

    updates = get_updates(offset)

    if updates.get("ok"):

        for update in updates.get("result", []):

            offset = update["update_id"] + 1

            if "message" not in update:
                continue

            message = update["message"]

            chat_id = message["chat"]["id"]

            text = message.get("text", "").strip()

            if text == "/start":

                welcome = (
                    "👋 Welcome!\n\n"
                    "Use the button below to lookup a phone number."
                )

                send_message(
                    chat_id,
                    welcome,
                    reply_markup=keyboard
                )

            elif text == "📱 Phone Lookup":

                send_message(
                    chat_id,
                    "📞 Send 10 digit mobile number:"
                )

            elif text.isdigit() and len(text) == 10:

                send_message(
                    chat_id,
                    "🔍 Looking up..."
                )

                result = lookup_number(text)

                formatted = json.dumps(
                    result,
                    indent=4,
                    ensure_ascii=False
                )

                send_message(
                    chat_id,
                    "<pre>" + formatted + "</pre>",
                    parse_mode="HTML"
                )

            else:

                send_message(
                    chat_id,
                    "❌ Invalid input.\n\nPlease send a valid 10 digit mobile number or press '📱 Phone Lookup'."
                )

    time.sleep(1)
