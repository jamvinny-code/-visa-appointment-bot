import requests
import time
import telebot
from bs4 import BeautifulSoup
import json
import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHECK_URL = os.getenv("CHECK_URL")
NEGATIVE_KEYWORD = os.getenv("NEGATIVE_KEYWORD", "no appointments available")
CHECK_INTERVAL = 600  # 10 minutes
SUBSCRIBERS_FILE = 'subscribers.json'

bot = telebot.TeleBot(BOT_TOKEN)

# Load subscribers
if os.path.exists(SUBSCRIBERS_FILE):
    with open(SUBSCRIBERS_FILE, 'r') as f:
        subscribers = json.load(f)
else:
    subscribers = []

def save_subscribers():
    with open(SUBSCRIBERS_FILE, 'w') as f:
        json.dump(subscribers, f)

@bot.message_handler(commands=['start'])
def start(msg):
    cid = msg.chat.id
    if cid not in subscribers:
        subscribers.append(cid)
        save_subscribers()
        bot.send_message(cid, "✅ Subscribed to visa appointment alerts.")
    else:
        bot.send_message(cid, "You're already subscribed.")

@bot.message_handler(commands=['unsubscribe'])
def unsubscribe(msg):
    cid = msg.chat.id
    if cid in subscribers:
        subscribers.remove(cid)
        save_subscribers()
        bot.send_message(cid, "❌ Unsubscribed from alerts.")
    else:
        bot.send_message(cid, "You're not subscribed.")

def check_appointments():
    try:
        resp = requests.get(CHECK_URL, timeout=10)
        soup = BeautifulSoup(resp.text, 'html.parser')
        if NEGATIVE_KEYWORD.lower() in soup.get_text().lower():
            print("❌ No appointments available.")
        else:
            print("✅ Appointment might be available!")
            for cid in subscribers:
                bot.send_message(cid, f"📅 Appointment may be available! Check here:\n{CHECK_URL}")
    except Exception as e:
        print(f"⚠️ Error: {e}")

def run_checker():
    while True:
        check_appointments()
        time.sleep(CHECK_INTERVAL)

import threading
threading.Thread(target=run_checker, daemon=True).start()
bot.polling()
