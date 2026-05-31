"""
Bot Discord - slash commands basiques.
"""
import discord
from discord import app_commands
import asyncio
from config.config import Config
from utils.logger import logger
from modules.osint.haveibeenpwned import check_email
from modules.osint.whois_lookup import lookup
from modules.osint.sherlock_wrapper import sherlock_search

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

@tree.command(name="search", description="Recherche OSINT multi-source (username|email|domain)")
@app_commands.describe(q="Pseudo, email ou domaine à rechercher")
async def search(interaction: discord.Interaction, q: str):
    await interaction.response.defer()
    # heuristique simple
    if "@" in q:
        res = check_email(q)
        await interaction.followup.send(f"Résultat HIBP pour {q}: {res}")
    elif "." in q:
        res = lookup(q)
        await interaction.followup.send(f"Résultat WHOIS pour {q}: {res}")
    else:
        res = await sherlock_search(q)
        await interaction.followup.send(f"Résultat Sherlock pour {q}: {res}")

async def start_discord_bot():
    """Démarre le client Discord (async)."""
    if not Config.DISCORD_TOKEN:
        logger.error("DISCORD_TOKEN non configuré.")
        return
    await client.login(Config.DISCORD_TOKEN)
    await client.connect()
