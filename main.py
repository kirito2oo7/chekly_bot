import logging
import sys

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton , InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

from os import getenv
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = getenv("BOT_TOKEN")

main_menu_keyboard = [
    [KeyboardButton("Xaridlar ro'yxati🧾")],
    [KeyboardButton("Tugatish✅")]
]



def create_poll_keyboard(items, selected_options=None):

    if selected_options is None:
        selected_options = []

    keyboard = []

    for index, item in enumerate(items):

        if index in selected_options:
            button_text = f"✅ {item}"
        else:
            button_text = f"⬜ {item}"

        keyboard.append([
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"item:{index}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="✅ Tasdiqlash",
            callback_data="item:submit"
        )
    ])

    return InlineKeyboardMarkup(keyboard)


start_message = """Assalomu alaykum! 👋

🛒 **Bozorlik botiga xush kelibsiz!**

Bu yerda xaridlaringiz ro'yxatini yaratishingiz va xarid qilingan mahsulotlarni belgilab borishingiz mumkin.

Boshlash uchun quyidagi tugmani bosing. 😊"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_markup = ReplyKeyboardMarkup(
        main_menu_keyboard,
        resize_keyboard= True,
        one_time_keyboard=False
    )
    await update.message.reply_text(text=start_message, reply_markup= reply_markup) #type: ignore

async def help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🛒 Men xaridlar ro'yxatini yaratish va tartibga solishda yordam beruvchi botman.\n\nSavol yoki takliflaringiz bo'lsa, @kirito_2oo7 orqali murojaat qiling.") #type: ignore


async def handle_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    # Start collecting
    if text == "Xaridlar ro'yxati🧾" or text == "/xaridlar_royxati":

        context.user_data["collecting"] = True
        context.user_data["items"] = []

        await update.message.reply_text(
            "Xaridlar ro'yxatini yuboring."
        )

    # Finish collecting
    elif text == "Tugatish✅" or text == "/tugatish":

        if not context.user_data.get("collecting"):
            await update.message.reply_text(
                "Avval ro'yxatni boshlang."
            )
            return

        items = context.user_data.get("items", [])

        context.user_data["collecting"] = False

        if not items:
            await update.message.reply_text("Ro'yxat bo'sh!")
            return

        context.user_data["selected_options"] = []

        await update.message.reply_text(
            "🛒 Bozorlik ro'yxati:\n\nKerakli mahsulotlarni tanlang:",
            reply_markup=create_poll_keyboard(items)
        )



        # Here you can create your poll
        # using the collected items.

    # Collect individual items
    elif context.user_data.get("collecting"):

        context.user_data["items"].append(text)

        await update.message.reply_text( # o'chirishimiz kerak 
            f"✅ {text} qo'shildi."
        )




async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    data = query.data

    items = context.user_data.get("items", [])
    selected = context.user_data.setdefault(
        "selected_options", []
    )

    # Select or deselect item
    if data.startswith("item:") and data != "item:submit":

        index = int(data.split(":")[1])

        if index in selected:
            selected.remove(index)
        else:
            selected.append(index)

        await query.edit_message_reply_markup(
            reply_markup=create_poll_keyboard(items, selected)
        )

    # Confirm selection
    elif data == "item:submit":

        selected_items = [
            items[i] for i in selected
        ]

        if not selected_items:
            await query.answer(
                "Kamida bitta mahsulot tanlang!",
                show_alert=True
            )
            return

        await query.edit_message_text(
            "✅ Tanlangan mahsulotlar:\n\n" +
            "\n".join(f"• {item}" for item in selected_items)
        )


if __name__ == "__main__":
    print("Starting bot...")

    app = ApplicationBuilder().token(BOT_TOKEN).build() #type:ignore
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("xaridlar_royxati", handle_messages))
    app.add_handler(CommandHandler("tugatish", handle_messages))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_messages
        )
    )

    app.add_handler(CallbackQueryHandler(button_click))
    app.run_polling()                     


    logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler(sys.stdout)
    ]
    )
