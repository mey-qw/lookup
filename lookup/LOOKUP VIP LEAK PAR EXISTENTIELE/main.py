import discord
from discord.ext import commands
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Créer une instance du bot avec intents complets
bot = commands.Bot(command_prefix="+", intents=discord.Intents.all())

# Dossier où sont stockées les licences FiveM
DUMP_FOLDER = 'database'

# Liste des encodages à essayer pour lire les fichiers
ENCODINGS = ['utf-8', 'latin-1', 'cp1252']

# Limite le nombre de tâches concurrentes
MAX_CONCURRENT_TASKS = 10

# Exécuteur pour les opérations de lecture de fichiers
executor = ThreadPoolExecutor(max_workers=MAX_CONCURRENT_TASKS)

# Fonction synchrone pour lire un fichier avec différents encodages
def read_file_with_encodings_sync(file_path):
    for encoding in ENCODINGS:
        try:
            with open(file_path, mode='r', encoding=encoding, errors='ignore') as f:
                return f.read()
        except Exception as e:
            print(f"Erreur avec l'encodage {encoding} pour le fichier {file_path}: {e}")
    return None

# Fonction asynchrone pour exécuter la lecture des fichiers dans un thread séparé
async def read_file_with_encodings(file_path):
    return await asyncio.get_event_loop().run_in_executor(executor, read_file_with_encodings_sync, file_path)

# Fonction pour diviser un long message en segments de taille maximale 2000 caractères
def split_message(message, max_length=2000):
    if len(message) <= max_length:
        return [message]
    return [message[i:i + max_length] for i in range(0, len(message), max_length)]

# Fonction pour traiter un fichier (lecture et extraction des données)
async def process_file(file_path, license, results, found_event):
    # Arrête le traitement si la licence a déjà été trouvée
    if found_event.is_set():
        return

    try:
        content = await read_file_with_encodings(file_path)
        if content:
            if license in content:
                # Récupère la première ligne contenant la licence
                associated_info = next((line.strip() for line in content.split('\n') if license in line), None)
                if associated_info:
                    results.append(associated_info)
                    found_event.set()  # Indique que la licence a été trouvée
    except Exception as e:
        print(f"Erreur lors du traitement du fichier {file_path}: {e}")

# Définir la commande +vip via le système de commandes de préfixe
@bot.command(name="vip", help="Rechercher des informations pour une licence FiveM")
async def vip(ctx, *, license: str):
    # Crée un embed pour informer que la recherche est en cours
    embed = discord.Embed(title="VIP Recherche", description="Recherche en cours...", color=0x00ff00)
    await ctx.send(embed=embed)  # Réponse temporaire visible par tout le monde

    found_event = asyncio.Event()  # Utilisé pour arrêter la recherche lorsque la licence est trouvée
    results = []

    # Sémaphore pour limiter les tâches concurrentes
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_TASKS)

    async def sem_task(file_path):
        async with semaphore:
            await process_file(file_path, license, results, found_event)

    # Récupère la liste des fichiers à traiter
    files_to_process = [os.path.join(root, file)
                        for root, _, files in os.walk(DUMP_FOLDER)
                        for file in files if file.endswith(('.txt', '.sql'))]

    # Exécute les tâches en parallèle et attend la fin de toutes les tâches
    tasks = [sem_task(file_path) for file_path in files_to_process]
    await asyncio.gather(*tasks, return_exceptions=True)

    # Vérifier les résultats après la fin de la recherche
    if results:
        results_message = results[0]  # Récupère uniquement le premier résultat trouvé
        embed = discord.Embed(
            title="Résultat de la Recherche",
            description=results_message,
            color=0xffff00  # Jaune
        )
        try:
            await ctx.author.send(embed=embed)
            await ctx.send("Les résultats ont été envoyés en message privé.")
        except discord.Forbidden:
            await ctx.send("Je ne peux pas vous envoyer de message privé. Veuillez vérifier vos paramètres de confidentialité.")
        except discord.HTTPException as e:
            print(f"Erreur lors de l'envoi du message: {e}")
            await ctx.send("Erreur lors de l'envoi du message privé. Veuillez réessayer plus tard.")
    else:
        embed = discord.Embed(
            title="Aucune Information Trouvée",
            description="Aucune information trouvée pour cette licence.",
            color=0xffff00  # Jaune
        )
        # Envoie un message dans le canal où la commande a été utilisée
        await ctx.send(embed=embed)

# Événement pour indiquer que le bot est prêt
@bot.event
async def on_ready():
    print(f"{bot.user} est connecté et prêt à l'emploi.")

bot.run('')
