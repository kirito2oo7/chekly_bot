from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton , InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler

from os import getenv
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = getenv("BOT_TOKEN")

main_menu_keyboard = [
    [KeyboardButton("Menu"), KeyboardButton("Cart")],
    [KeyboardButton("Contact"), KeyboardButton("hours")]
]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_markup = ReplyKeyboardMarkup(
        main_menu_keyboard,
        resize_keyboard= True,
        one_time_keyboard=False
    )
    await update.message.reply_text(text="Hello I'm your bot. How can I assist you today?", reply_markup= reply_markup) #type: ignore

async def help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("I can help you order food!\n Just type what you want.") #type: ignore

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(update.message.text) # type: ignore

async def hendler_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    KEYBOARD = [
        [
            InlineKeyboardButton("Burger ($10)", callback_data= "add_burger"),
            InlineKeyboardButton("Fries ($5)", callback_data="add_fries")
        ],
        [
            InlineKeyboardButton("Drink ($1)", callback_data="add_drinks")
        ]
    ]

    reply_markup = InlineKeyboardMarkup(
        KEYBOARD
    )

    await update.message.reply_text(
        "Please choose an item to add to cart:",
        reply_markup=reply_markup

    )
async def hendle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Start the chat with our support with here: @support"
    )
async def hendler_hours(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "We are open 24/7"
    )


async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("CALLBACK RECEIVED!")
    print(update.callback_query.data)

    await update.callback_query.answer()

    await update.callback_query.edit_message_text(
        text=f"Item added to cart: {update.callback_query.data}"
    )

if __name__ == "__main__":
    print("Starting bot...")

    app = ApplicationBuilder().token(BOT_TOKEN).build() #type:ignore
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Regex("Menu"), hendler_menu))
    app.add_handler(MessageHandler(filters.Regex("Contact"), hendle_contact))
    app.add_handler(MessageHandler(filters.Regex("hours"), hendler_hours))
    app.add_handler(CallbackQueryHandler(button_click))

    app.add_handler(CommandHandler("help", help))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), echo))
    app.run_polling()                     

