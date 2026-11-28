
import os
import logging

from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# Logging setup
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# Environment variables
BOT_TOKEN = os.environ["BOT_TOKEN"]
SOURCE_CHAT_ID = int(os.environ["SOURCE_CHAT_ID"])
DEST_CHAT_ID = int(os.environ["DEST_CHAT_ID"])


# Health check server
class HealthHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

    def log_message(self, *args):
        pass


# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Welcome to Punjabi Auto Forward Bot!\n"
        "Bot is running."
    )


# Help command
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Punjabi Auto Forward Bot\n\n"
        "/start - Start Bot\n"
        "/help - Help\n"
        "/status - Check Bot Status"
    )


# Status command
async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Bot is Online!"
    )


# Auto forward messages
async def forward_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.effective_message

    if not message:
        return

    if message.chat_id != SOURCE_CHAT_ID:
        return

    try:
        await context.bot.forward_message(
            chat_id=DEST_CHAT_ID,
            from_chat_id=SOURCE_CHAT_ID,
            message_id=message.message_id,
        )

        logging.info(
            "Message forwarded successfully: %s",
            message.message_id
        )

    except Exception:
        logging.exception("Forwarding failed")


# Main function
def main():

    # Start health check server
    port = int(os.environ.get("PORT", 10000))

    server = HTTPServer(
        ("0.0.0.0", port),
        HealthHandler
    )

    Thread(
        target=server.serve_forever,
        daemon=True
    ).start()

    # Build Telegram bot
    app = Application.builder().token(BOT_TOKEN).build()

    # Register commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status))

    # Register auto forwarding handler
    app.add_handler(
        MessageHandler(
            filters.ALL & ~filters.COMMAND,
            forward_message
        )
    )

    logging.info("Punjabi Auto Forward Bot started!")

    # Run bot
    app.run_polling()


if __name__ == "__main__":
    main()
    
