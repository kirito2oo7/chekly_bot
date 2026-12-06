
import logging
import sqlite3
import json
import os

from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.constants import ChatType
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN")

DB_PATH = Path(__file__).with_name("polls.db")

POLL_ID = "programming_languages"

QUESTION = "Which programming languages do you know?"

OPTIONS = [
    "Python",
    "C++",
    "Java",
    "JavaScript",
    "PHP",
    "Go",
    "Rust",
]


# ==========================================
# 2. LOGGING
# ==========================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# ==========================================
# 3. DATABASE
# ==========================================

def get_connection():
    """Create a new SQLite connection."""
    conn = sqlite3.connect(DB_PATH, timeout=10)

    return conn


def initialize_database():
    """Create the database table if it doesn't exist."""

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS poll_answers (
                poll_id TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                answers TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                PRIMARY KEY (poll_id, user_id)
            )
        """)

        conn.commit()

    logger.info("Database initialized.")


def get_user_answers(user_id):
    """Get previously submitted answers."""

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT answers
            FROM poll_answers
            WHERE poll_id = ? AND user_id = ?
            """,
            (POLL_ID, user_id),
        )

        result = cursor.fetchone()

    if result:
        return json.loads(result[0])

    return []


def save_user_answers(user_id, answers):
    """Save or update user's answers."""

    answers_json = json.dumps(answers)

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO poll_answers
                (poll_id, user_id, answers, updated_at)

            VALUES (?, ?, ?, CURRENT_TIMESTAMP)

            ON CONFLICT(poll_id, user_id)

            DO UPDATE SET
                answers = excluded.answers,
                updated_at = CURRENT_TIMESTAMP
            """,
            (POLL_ID, user_id, answers_json),
        )

        conn.commit()

    logger.info("Answers saved for user %s", user_id)


# ==========================================
# 4. KEYBOARD GENERATOR
# ==========================================

def create_poll_keyboard(selected_options):
    """
    Create inline keyboard.

    Selected options have a checkmark.
    Unselected options have an empty checkbox.
    """

    keyboard = []

    for index, option in enumerate(OPTIONS):

        if index in selected_options:
            button_text = f"✅ {option}"
        else:
            button_text = f"⬜ {option}"

        keyboard.append([
            InlineKeyboardButton(
                text=button_text,
                callback_data=f"ml:toggle:{index}",
            )
        ])

    # Submit button
    keyboard.append([
        InlineKeyboardButton(
            text=f"💾 Submit ({len(selected_options)})",
            callback_data="ml:submit",
        )
    ])

    return InlineKeyboardMarkup(keyboard)


# ==========================================
# 5. START COMMAND
# ==========================================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    await update.message.reply_text(
        "Welcome!\n\n"
        "Use /poll to participate in our poll."
    )


# ==========================================
# 6. POLL COMMAND
# ==========================================

async def poll(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    # Only allow private chats
    if update.effective_chat.type != ChatType.PRIVATE:

        await update.message.reply_text(
            "Please answer this poll in a private chat."
        )

        return

    user_id = update.effective_user.id

    # Load previously saved answers
    saved_answers = get_user_answers(user_id)

    # Remove invalid indices in case options changed
    saved_answers = [
        index for index in saved_answers
        if isinstance(index, int)
        and 0 <= index < len(OPTIONS)
    ]

    # Show the poll
    message = await update.message.reply_text(
        text=QUESTION,
        reply_markup=create_poll_keyboard(saved_answers),
    )

    # Store temporary selections for this message
    sessions = context.user_data.setdefault(
        "poll_sessions", {}
    )

    sessions[str(message.message_id)] = {
        "selected": saved_answers.copy()
    }

    if saved_answers:
        logger.info(
            "User %s reopened poll with previous answers.",
            user_id,
        )


# ==========================================
# 7. CALLBACK HANDLER
# ==========================================

async def handle_poll_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):

    query = update.callback_query

    # Ensure the callback comes from a private chat
    if (
        query.message is None
        or query.message.chat.type != ChatType.PRIVATE
    ):

        await query.answer(
            "Please use this poll in a private chat.",
            show_alert=True,
        )

        return

    message_id = str(query.message.message_id)

    sessions = context.user_data.get(
        "poll_sessions", {}
    )

    session = sessions.get(message_id)

    # Check whether this poll session exists
    if session is None:

        await query.answer(
            "This poll session expired. Use /poll to reopen it.",
            show_alert=True,
        )

        return

    selected = session["selected"]

    data = query.data

    # --------------------------------------
    # A. SELECT / DESELECT OPTION
    # --------------------------------------

    if data.startswith("ml:toggle:"):

        try:
            index = int(data.split(":")[2])
        except (ValueError, IndexError):
            await query.answer("Invalid option.")
            return

        if not 0 <= index < len(OPTIONS):
            await query.answer("Invalid option.")
            return

        # Toggle selection
        if index in selected:

            selected.remove(index)

        else:

            selected.append(index)

        # Update temporary session
        session["selected"] = selected

        # Refresh keyboard
        await query.answer()

        await query.message.edit_reply_markup(
            reply_markup=create_poll_keyboard(selected)
        )

    # --------------------------------------
    # B. SUBMIT ANSWERS
    # --------------------------------------

    elif data == "ml:submit":

        if not selected:

            await query.answer(
                "Please select at least one option!",
                show_alert=True,
            )

            return

        user_id = update.effective_user.id

        # Save answers to SQLite
        save_user_answers(user_id, selected)

        # Convert indices into option names
        selected_names = [
            OPTIONS[index] for index in selected
        ]

        # Confirmation message
        confirmation_text = (
            "✅ Your answers have been saved!\n\n"
            f"Question: {QUESTION}\n\n"
            "Your answers:\n"
            + "\n".join(
                f"• {name}" for name in selected_names
            )
            + "\n\n"
            "You can change your answers anytime "
            "by editing this poll or using /poll."
        )

        await query.answer("Answers saved!")

        await query.message.edit_text(
            text=confirmation_text,
            reply_markup=create_poll_keyboard(selected),
        )


# ==========================================
# 8. MAIN
# ==========================================

def main():

    if TOKEN == "YOUR_BOT_TOKEN":
        raise ValueError(
            "Please set your Telegram bot token."
        )

    # Initialize database
    initialize_database()

    # Create application
    application = (
        Application.builder()
        .token(TOKEN)
        .build()
    )

    # Register handlers
    application.add_handler(
        CommandHandler("start", start)
    )

    application.add_handler(
        CommandHandler("poll", poll)
    )

    application.add_handler(
        CallbackQueryHandler(
            handle_poll_callback,
            pattern=r"^ml:(?:toggle:\d+|submit)$",
        )
    )

    logger.info("Bot is starting...")

    application.run_polling()


if __name__ == "__main__":
    main()
