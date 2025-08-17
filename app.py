import os
from flask import Flask, request, abort
from telegram import Bot, Update
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, Filters
import logging

# === Environment variables ===
TOKEN = os.environ["TELEGRAM_TOKEN"]  # set in Render
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")  # e.g., https://your-service.onrender.com
OWNER_USERNAME = os.environ.get("OWNER_USERNAME", "tanjadevisscher")

# --- Telegram bot + dispatcher ---
bot = Bot(TOKEN)
dp = Dispatcher(bot, update_queue=None, workers=0)

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(name)s: %(message)s",
    level=logging.INFO,
)

def start(update, ctx):
    update.message.reply_text(
        "Hallo 👋, ich bin der Support-Bot der Xiller GmbH (entscheider-terminieren.de).\n"
        "Befehle: /start, /info"
    )

def info(update, ctx):
    msg = (
        "📇 Firma: Xiller GmbH – Projekt entscheider-terminieren.de\n"
        "⏰ Öffnungszeiten: keine festen Zeiten\n"
        "📧 E-Mail: tanja@passendekunden.de / tanja@entscheider-terminieren.de\n"
        "📞 Telefon: 015906581058\n"
        f"👤 Ansprechpartner: @{OWNER_USERNAME}"
    )
    update.message.reply_text(msg)

def fallback(update, ctx):
    text = (update.message.text or "").lower()
    if any(k in text for k in ["mail", "email", "e-mail", "kontakt"]):
        update.message.reply_text("Du erreichst uns per Mail: tanja@passendekunden.de / tanja@entscheider-terminieren.de")
    elif any(k in text for k in ["telefon", "nummer", "anrufen", "phone"]):
        update.message.reply_text("Unsere Telefonnummer: 015906581058")
    elif any(k in text for k in ["firma", "wer seid ihr", "unternehmen"]):
        update.message.reply_text("Wir sind die Xiller GmbH mit dem Projekt entscheider-terminieren.de.")
    else:
        update.message.reply_text(f"Das weiß ich nicht 🤔 – bitte @{OWNER_USERNAME} fragen.")

dp.add_handler(CommandHandler("start", start))
dp.add_handler(CommandHandler("info", info))
dp.add_handler(MessageHandler(Filters.text & ~Filters.command, fallback))

# --- Flask app ---
app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return "OK", 200

@app.route(f"/webhook/{TOKEN}", methods=["POST"])
def webhook():
    if request.method == "POST":
        data = request.get_json(force=True, silent=True)
        if not data:
            return "No data", 400
        update = Update.de_json(data, bot)
        dp.process_update(update)
        return "OK", 200
    abort(405)

def set_webhook():
    # Remove any previous webhook, then set to the provided URL
    try:
        bot.delete_webhook(drop_pending_updates=True)
    except Exception as e:
        logging.warning(f"delete_webhook: {e}")
    if WEBHOOK_URL:
        full = f"{WEBHOOK_URL}/webhook/{TOKEN}"
        ok = bot.set_webhook(full)
        logging.info(f"set_webhook -> {ok} url={full}")

if __name__ == "__main__":
    set_webhook()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
