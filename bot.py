import os
import logging
from telegram import Update
from telegram.ext import (
Application,
CommandHandler,
MessageHandler,
ContextTypes,
filters,
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
SOURCE_CHAT_ID = os.getenv("SOURCE_CHAT_ID")
DEST_CHAT_ID = os.getenv("DEST_CHAT_ID")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
await update.message.reply_text(
"Welcome to Punjabi Auto Forward Bot!\n"
"Bot is running.\n"
"Forwarding works only for configured groups."
)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
await update.message.reply_text(
"Punjabi Auto Forward Bot\n"
"/start - Start Bot\n"
"/help - Help\n"
"/status - Check Bot Status"
)

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
await update.message.reply_text("Bot is Online!")

async def auto_forward(update: Update, context: ContextTypes.DEFAULT_TYPE):
message = update.effective_message

if not message or not message.chat:
    return

if str(message.chat.id) != SOURCE_CHAT_ID:
    return

if not DEST_CHAT_ID:
    return

try:
    await context.bot.forward_message(
        chat_id=int(DEST_CHAT_ID),
        from_chat_id=message.chat.id,
        message_id=message.message_id
    )
except Exception:
    logging.exception("Forward failed")
def main():
if not BOT_TOKEN or not SOURCE_CHAT_ID or not DEST_CHAT_ID:
raise RuntimeError("Missing environment variables")

app = Application.builder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("status", status))

app.add_handler(
    MessageHandler(
        filters.ALL & ~filters.COMMAND,
        auto_forward
    )
)

app.run_polling()
if name == "main":
main()
