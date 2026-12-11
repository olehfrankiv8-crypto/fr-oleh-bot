import os
import logging
import asyncio
import threading
import random
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)

web_app = Flask(__name__)
@web_app.route("/")
def home():
    return "Bot is alive!"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    web_app.run(host="0.0.0.0", port=port)

JOKES = [
    "Чому комп'ютер пішов до лікаря? Бо в нього вірус! 😂",
    "Що сказав один Wi-Fi іншому? Ти мене так добре ловиш! 📶",
    "Чому програміст не любить природу? Там забагато багів! 🐛",
    "Як називають кота-програміста? Кото-кодер! 🐱💻",
    "Чому телефон сів? Бо йому треба було відпочити! 🔋",
    "Що робить бджола в комп'ютері? Бззззз... ой, це був звук кулера 🐝",
    "Чому Олег не боїться темряви? Бо в нього є ліхтарик в телефоні! 😎",
    "Який улюблений напій програміста? Java! ☕",
]

COMPLIMENTS = [
    "Ти сьогодні виглядаєш як переможець! 🏆",
    "У тебе найкраще почуття гумору! 😄",
    "Ти — геній! Ти ж сам створив бота! 🤯",
    "З тобою навіть бот стає веселішим! 🎉",
    "Ти — легенда! 💪",
    "Якби була премія за крутість — ти б її взяв! ⭐",
]

MAGIC = ["Так, точно! ✅", "Ні, навіть не думай! ❌", "Може бути... 🤔", "100% так! 🔥", "Краще не питай... 😅", "Звичайно! 👍", "Спитай пізніше... ⏳", "Мрії збуваються! ✨"]

def get_menu():
    keyboard = [
        [InlineKeyboardButton("😂 Жарт", callback_data="joke")],
        [InlineKeyboardButton("😎 Комплімент", callback_data="compliment")],
        [InlineKeyboardButton("🎲 Вгадай число", callback_data="game")],
        [InlineKeyboardButton("🪙 Орел чи решка", callback_data="coin")],
        [InlineKeyboardButton("🎱 Магічна куля", callback_data="magic")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! 👋 Я тепер ВЕСЕЛИЙ бот! 🎉\n\nВибирай, що будемо робити:",
        reply_markup=get_menu()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Напиши /start і вибирай кнопками! 😄", reply_markup=get_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "joke":
        text = random.choice(JOKES)
    elif data == "compliment":
        text = random.choice(COMPLIMENTS)
    elif data == "game":
        num = random.randint(1, 10)
        context.user_data["number"] = num
        await query.message.reply_text("Я загадав число від 1 до 10! 🎲\nНапиши свою відповідь цифрою!")
        return
    elif data == "coin":
        text = "Випав: " + random.choice(["🦅 ОРЕЛ!", "👑 РЕШКА!"])
    elif data == "magic":
        await query.message.reply_text("Загадай питання і напиши його мені, а я відповім як Магічна куля! 🎱\nНаприклад: Чи буде в мене все добре?")
        context.user_data["waiting_magic"] = True
        return
    else:
        text = "Хм... 🤔"

    await query.message.reply_text(text, reply_markup=get_menu())

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if context.user_data.get("waiting_magic"):
        context.user_data["waiting_magic"] = False
        await update.message.reply_text(f"Питання: {text}\nВідповідь кулі: {random.choice(MAGIC)}", reply_markup=get_menu())
        return

    if "number" in context.user_data:
        try:
            guess = int(text)
            real = context.user_data["number"]
            if guess == real:
                await update.message.reply_text(f"🎉 ВГАДАВ! Це було {real}! Ти геній!", reply_markup=get_menu())
                del context.user_data["number"]
            elif guess < real:
                await update.message.reply_text("Бери більше! 🔼")
            else:
                await update.message.reply_text("Бери менше! 🔽")
            return
        except:
            pass

    await update.message.reply_text("Напиши /start і тисни кнопки! Там все веселе 😄", reply_markup=get_menu())

def main():
    if not TOKEN:
        print("❌ Немає BOT_TOKEN")
        return
    threading.Thread(target=run_web, daemon=True).start()
    asyncio.set_event_loop(asyncio.new_event_loop())
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    print("✅ Бот запущено...")
    app.run_polling()

if __name__ == "__main__":
    main()
