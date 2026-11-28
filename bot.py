
import os
import sqlite3
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ["BOT_TOKEN"]
DB = "users.db"

def setup_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                source_id INTEGER,
                dest_id INTEGER,
                active INTEGER DEFAULT 1
            )
        """)

def save_group(user_id, field, chat_id):
    if field not in ("source_id", "dest_id"):
        return
    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT OR IGNORE INTO users(user_id) VALUES(?)",
            (user_id,)
        )
        con.execute(
            f"UPDATE users SET {field}=? WHERE user_id=?",
            (chat_id, user_id)
        )

def menu():
    buttons = [
        [InlineKeyboardButton("➕ Add Source Group", callback_data="source")],
        [InlineKeyboardButton("➕ Add Destination Group", callback_data="dest")],
        [InlineKeyboardButton("⚙️ Forward Settings", callback_data="settings")],
        [InlineKeyboardButton("📊 Status", callback_data="status")],
        [InlineKeyboardButton("⏹ Stop Session", callback_data="stop")],
        [InlineKeyboardButton("▶️ Start Session", callback_data="start")],
        [InlineKeyboardButton("🗑 Delete Groups", callback_data="delete")],
    ]
    return InlineKeyboardMarkup(buttons)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "✨ PUNJABI AUTO SENDER\n\n"
        "Welcome! अपना Control Center चुनें:",
        reply_markup=menu()
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = q.from_user.id
    data = q.data

    if data == "source":
        context.user_data["waiting"] = "source_id"
        await q.message.reply_text(
            "Source Group में Bot जोड़ें और वहाँ /setsource भेजें।"
        )

    elif data == "dest":
        context.user_data["waiting"] = "dest_id"
        await q.message.reply_text(
            "Destination Group में Bot जोड़ें और वहाँ /setdest भेजें।"
        )

    elif data == "settings":
        await q.message.reply_text(
            "Forward Settings: Source और Destination Group सेट करें।"
        )

    elif data == "status":
        with sqlite3.connect(DB) as con:
            row = con.execute(
                "SELECT source_id, dest_id, active FROM users WHERE user_id=?",
                (uid,)
            ).fetchone()
        if row:
            await q.message.reply_text(
                f"Source: {row[0]}\nDestination: {row[1]}\n"
                f"Session: {'ON' if row[2] else 'OFF'}"
            )
        else:
            await q.message.reply_text("अभी कोई Group सेट नहीं है।")

    elif data in ("stop", "start"):
        with sqlite3.connect(DB) as con:
            con.execute(
                "INSERT OR IGNORE INTO users(user_id) VALUES(?)", (uid,)
            )
            con.execute(
                "UPDATE users SET active=? WHERE user_id=?",
                (0 if data == "stop" else 1, uid)
            )
        await q.message.reply_text("Session अपडेट हो गया।")

    elif data == "delete":
        with sqlite3.connect(DB) as con:
            con.execute(
                "UPDATE users SET source_id=NULL, dest_id=NULL "
                "WHERE user_id=?", (uid,)
            )
        await q.message.reply_text("आपके Groups हटा दिए गए।")

async def set_source(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    uid = update.effective_user.id
    save_group(uid, "source_id", update.effective_chat.id)
    await update.effective_message.reply_text("✅ Source Group सेट हो गया।")

async def set_dest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    uid = update.effective_user.id
    save_group(uid, "dest_id", update.effective_chat.id)
    await update.effective_message.reply_text("✅ Destination Group सेट हो गया।")

async def forward_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.effective_message
    if not msg or msg.chat.type == "private":
        return

    with sqlite3.connect(DB) as con:
        rows = con.execute(
            "SELECT dest_id FROM users "
            "WHERE source_id=? AND active=1 AND dest_id IS NOT NULL",
            (msg.chat_id,)
        ).fetchall()

    for (destination,) in rows:
        try:
            await context.bot.forward_message(
                chat_id=destination,
                from_chat_id=msg.chat_id,
                message_id=msg.message_id
            )
        except Exception:
            logging.exception("Forward failed")

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Punjabi Auto Sender is running")

    def log_message(self, *args):
        pass

def main():
    setup_db()
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    Thread(target=server.serve_forever, daemon=True).start()

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("setsource", set_source))
    app.add_handler(CommandHandler("setdest", set_dest))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(
        MessageHandler(filters.ALL & ~filters.COMMAND, forward_messages)
    )
    app.run_polling()

if __name__ == "__main__":
    main()
    
