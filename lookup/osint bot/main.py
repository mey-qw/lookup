"""
Point d'entrée: démarre les bots Discord et Telegram en parallèle (asyncio).
"""
import asyncio
from config.config import Config
from discord_bot.bot import start_discord_bot
from telegram_bot.bot import start_telegram_bot
from utils.logger import setup_logging, logger

setup_logging()

async def main():
    if not Config.DISCORD_TOKEN and not Config.TELEGRAM_TOKEN:
        logger.error("Aucun token configuré. Remplissez config/.env")
        return
    tasks = []
    if Config.DISCORD_TOKEN:
        tasks.append(asyncio.create_task(start_discord_bot()))
    if Config.TELEGRAM_TOKEN:
        tasks.append(asyncio.create_task(start_telegram_bot()))
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Arrêt demandé par l'utilisateur.")
