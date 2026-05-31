"""
Bot Telegram - commandes basiques.
"""
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import asyncio
from config.config import Config
from utils.logger import logger
from modules.osint.haveibeenpwned import check_email
from modules.osint.whois_lookup import lookup
from modules.osint.sherlock_wrapper import sherlock_search

async def cmd_search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if not args:
        await update.message.reply_text("Usage: /search <query>")
        return
    q = " ".join(args)
    if "@" in q:
        res = check_email(q)
        await update.message.reply_text(f"HIBP: {res}")
    elif "." in q:
        res = lookup(q)
        await update.message.reply_text(f"WHOIS: {res}")
    else:
        res = await sherlock_search(q)
        await update.message.reply_text(f"Sherlock: {res}")

async def start_telegram_bot():
    if not Config.TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN non configuré.")
        return
    app = ApplicationBuilder().token(Config.TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("search", cmd_search))
    # lancer le bot (non-bloquant)
    await app.initialize()
    await app.start()
    # keep running
    await app.updater.start_polling()
    # Note: en production, préférez webhooks
    # Laisser la tâche en cours
    while True:
        await asyncio.sleep(3600)
