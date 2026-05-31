"""
Config loader: charge les variables d'environnement depuis .env
"""
from dotenv import load_dotenv
import os

load_dotenv()  # lit .env à la racine du projet

class Config:
    DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
    SHODAN_API_KEY = os.getenv("SHODAN_API_KEY")
    HIBP_API_KEY = os.getenv("HAVEIBEENPWNED_API_KEY")
    VIRTUAL_ENV = os.getenv("VIRTUAL_ENV", "")
