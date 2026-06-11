import telebot
import json
import os

TOKEN = "8979592677:AAHUjXYnu7JpW0cpqDRw-UyLlgOZhr1csn4"
ADMIN_ID = 1923563624

bot = telebot.TeleBot(TOKEN)

DB_FILE = "users.json"

def load_data():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f)

@bot.message_handler(commands=['start'])
def start(msg):
    bot.reply_to(
        msg,
        "📸 Photo Verification Bot\n\nSend your photo."
    )

@bot.message_handler(content_types=['photo'])
def receive_photo(msg):
    user_id = str(msg.from_user.id)

    data = load_data()
    data[user_id] = {
        "status": "pending"
    }
    save_data(data)

    file_id = msg.photo[-1].file_id

    markup = telebot.types.InlineKeyboardMarkup()
    markup.add(
        telebot.types.InlineKeyboardButton(
            "✅ Accept",
            callback_data=f"accept_{user_id}"
        ),
        telebot.types.InlineKeyboardButton(
            "❌ Reject",
            callback_data=f"reject_{user_id}"
        )
    )

    bot.send_photo(
        ADMIN_ID,
        file_id,
        caption=f"User ID: {user_id}",
        reply_markup=markup
    )

    bot.reply_to(
        msg,
        "✅ Photo sent for review."
    )

@bot.callback_query_handler(func=lambda c: True)
def callback(call):
    data = load_data()

    if call.data.startswith("accept_"):
        uid = call.data.split("_")[1]

        data[uid]["status"] = "accepted"
        save_data(data)

        bot.send_message(
            int(uid),
            "✅ Your photo has been approved."
        )

        bot.answer_callback_query(
            call.id,
            "Accepted"
        )

    elif call.data.startswith("reject_"):
        uid = call.data.split("_")[1]

        data[uid]["status"] = "rejected"
        save_data(data)

        bot.send_message(
            int(uid),
            "❌ Your photo has been rejected."
        )

        bot.answer_callback_query(
            call.id,
            "Rejected"
        )

print("Bot Running...")
bot.infinity_polling(skip_pending=True)