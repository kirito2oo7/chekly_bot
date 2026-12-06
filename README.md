# 🛒 Bozorlik Bot

A simple Telegram shopping-list bot built with Python and `python-telegram-bot`.

Bozorlik Bot helps users create shopping lists, select products, and keep track of items they have purchased.

## ✨ Features

- **Create shopping lists:** Add products one by one.
- **Interactive inline keyboard:** Display products as selectable buttons.
- **Select and deselect products:** Mark products with checkboxes.
- **Shopping confirmation:** Confirm selected products.
- **Simple interface:** Easy-to-use Telegram reply and inline keyboards.

## 🛠️ Technologies

- Python
- python-telegram-bot
- SQLite (planned for persistent storage)
- python-dotenv

## 📁 Project Structure

```text
Bozorlik-Bot/
│
├── bot.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Bozorlik-Bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If you don't have a requirements file yet:

```bash
pip install python-telegram-bot python-dotenv
```

### 4. Configure environment variables

Create a `.env` file in the project directory:

```env
BOT_TOKEN=your_telegram_bot_token
```

Get your Telegram bot token from [@BotFather](https://t.me/BotFather).

### 5. Run the bot

```bash
python bot.py
```

## 📖 How to Use

1. Open the bot in Telegram.
2. Send `/start`.
3. Press **Xaridlar ro'yxati** to start creating a shopping list.
4. Send products one by one.
5. Press **Tugatish** when finished.
6. Select products using the inline buttons.
7. Press **Tasdiqlash** to confirm your selection.

## 🔐 Environment & Security

- Keep your Telegram bot token private.
- Never upload your `.env` file to GitHub.
- Use environment variables to store sensitive credentials.

Recommended `.gitignore`:

```gitignore
.env
venv/
__pycache__/
*.pyc
*.db
```

## 🚧 Future Improvements

- [ ] SQLite database integration for persistent shopping lists.
- [ ] Save multiple shopping lists.
- [ ] Edit and delete products.
- [ ] Display shopping progress.
- [ ] Add product categories.
- [ ] View previously created shopping lists.
- [ ] Support multiple users.

## 📌 Project Status

**Development / Early Prototype**

The core shopping-list workflow and interactive product selection are under development. Database persistence and additional management features are planned.

---

Made with ❤️ using Python and Telegram Bot API.
