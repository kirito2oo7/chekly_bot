
import logging
from os import getenv

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

load_dotenv()
TOKEN = getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [InlineKeyboardButton("TEST BUTTON", callback_data="test")]
    ]

    await update.message.reply_text(
        "Press the button:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):

    print("\n========== CALLBACK RECEIVED ==========")

    query = update.callback_query

    print("Data:", query.data)

    await query.answer("It works!")

    await query.edit_message_text("SUCCESS! Callback received.")


async def debug_error(update: object, context: ContextTypes.DEFAULT_TYPE):

    print("\nERROR:", context.error)


async def main():

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(callback))

    app.add_error_handler(debug_error)

    print("BOT STARTED")

    await app.initialize()

    webhook = await app.bot.get_webhook_info()
    print("Webhook URL:", webhook.url)

    await app.start()

    await app.updater.start_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True
    )

    import asyncio
    await asyncio.Event().wait()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
