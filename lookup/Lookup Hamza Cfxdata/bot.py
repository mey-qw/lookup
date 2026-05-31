import discord
from discord.ext import commands
import os
import json
import requests
import time
import io
import re
import pythonping
from pythonping import ping as pinger
import datetime
import tempfile
import chardet
import asyncio
import aiofiles
import pathlib
import random
from discord.ext import tasks
import colorama
import aiohttp
from credit_manager import CreditManager
claim_cooldown = {}

bot = commands.Bot(command_prefix="+", intents=discord.Intents.all(), help_command=None)
credit_manager = CreditManager()
admin_roles = [1282770542713245810]  # ID DES RÔLES ADMINISTRATEURS POUR ADD DES CREDITS
token = ''
owners = [1282770542713245810, 1210990479227756604]  # Replace with the actual owner IDs POUR DROP LIFETIME ETC
vip_role_id = [1282770542713245810]  # Replace with the ID of the VIP role



def get_identifier(server_info, identifier_key):
    for identifier in server_info['identifiers']:
        if identifier.startswith(f"{identifier_key}:"):
            return f"`{identifier.split(':')[1]}`"
    return "`Aucune données`"
    

@bot.command()
async def help(ctx):
    embed = discord.Embed(title="⚙️ ***Liste Des Commandes*** ⚙️ ", description="", color=0xee0c0c)
    embed.set_footer(text="Hamza /cfxdata")
    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1282885026316550272/1282929338953760768/Icon.jpg?ex=66e1248e&is=66dfd30e&hm=605e90900cd2afa95d75001305a589695c9b6aad4ec73fc0d2b12977ed4ab80f&") # change par ton icon
    embed.add_field(name="", value="", inline=False)
    embed.add_field(name=" Discord = https://discord.gg/cfxdata", value="", inline=False)
    embed.add_field(name="", value="", inline=False)
    embed.add_field(name="", value="les paramètres mis entre ``<>`` sont obligatoires. Si tu as besoin d'aide utilise: ``+help``.", inline=False)

    embed.add_field(name="-------------------💻 ***Createurs Commandes*** 💻-------------------", value="", inline=False)

    embed.add_field(name="🧷 +addcr <ID> <CR> ", value="Ajoute de crédit a un utilisateur", inline=False)
    embed.add_field(name="🧷 +createur", value="Voir les infos des créateurs ", inline=False)
    embed.add_field(name="🧷 +paypal", value="Voir mon paypal", inline=False)
    embed.add_field(name="🧷 +giveall", value="Ajoute de credit a tout les utilisateurs", inline=False)
    embed.add_field(name="🧷 +drop", value="Drop une key a un utilisateur (1000 credit)", inline=False)
    embed.add_field(name="🧷 +removecr", value="Retirer des credit a un utilisateur", inline=False)
    embed.add_field(name="🧷 +dm ", value="Envoi un mp a l'utilisateur mentionner", inline=False)

    embed.add_field(name=" -------------------📄 ***Commandes Utiles*** 📄-------------------", value="", inline=False)

    embed.add_field(name="👑 +balance ", value="Affiche ton nombre de crédits", inline=False)
    embed.add_field(name="👑 +claim ", value="Récupére tes 10 crédits du jours", inline=False)
    embed.add_field(name="👑 +reedeem ", value="Récupére tes 1000 crédits avec ta key", inline=False)
    embed.add_field(name="👑 +lifetime ", value="Donne crédits unlimited a un utilisateur", inline=False)
    embed.add_field(name="--------------------🔍 ***Lookup Commandes*** 🔍------------------", value="", inline=False)

    embed.add_field(name="🕵️ +search <id discord> ", value="Rechercher dans nos scrap fivem", inline=False)
    embed.add_field(name="🕵️ +geo <!p> ", value="Voir les informations d’une !p", inline=False)
    embed.add_field(name="🕵️ +snusbase <query> ", value="Permet de rechercher dans SnusBase", inline=False)
    embed.add_field(name="🕵️ +pwned <E-mail> ", value="Cherche si l'email est inscrit sur Have-I-Been-Pwned", inline=False)
    embed.add_field(name="🕵️ +nazapi <query> ", value="Permet de chercher des informations tel que ema@il,!p,num,mdp,nom,prenom ", inline=False)
    embed.color = 0x030202
    await ctx.send(embed=embed)

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if bot.user in message.mentions:
        await message.reply('Mon prefix est `.`')
    await bot.process_commands(message)

@bot.command()
async def search(ctx, user_id: str):
    liste_channels = [1282885026316550272] # remplace par le salon ou on peut faire .eyes (cherche dans les db)
    salon = liste_channels
    if ctx.channel.id not in salon:
        await ctx.reply("Vous ne pouvez pas utiliser cette commande dans ce canal. <#1238068675391524874>")
        return
    if credit_manager.get_balance(str(ctx.author.id)) < 1:
        await ctx.send("Vous n'avez pas assez de crédits pour effectuer une recherche ping un Createur.") # remplace par le salon ou on peut faire .eyes (cherche dans les db)
        return
    
    blacklist = ["Hamza", "rxnsomware", "suko", "311"]
    if any(word in user_id.lower() for word in blacklist):
        await ctx.reply("## > ❌ Blackliste.")
        return
    credit_manager.remove_balance(str(ctx.author.id), 1)
    search_directory = "dump"
    found_result = False
    for filename in os.listdir(search_directory):
        if filename.endswith(".txt"):
            file_path = os.path.join(search_directory, filename)
            with open(file_path, 'r', encoding='utf-8') as file:
                for line in file:
                    try:
                        user_info = json.loads(line.strip())
                    except json.JSONDecodeError:
                        continue
                    if f"discord:{user_id}" in user_info['identifiers']:
                        found_result = True
                        server_name = os.path.splitext(filename)[0]

                        embed = discord.Embed(title=f":mag_right:  Information de {user_info.get('name', 'None')} ({user_id}) ", color=0xee0c0c)
                        embed.add_field(name=":pushpin: **Server Name**", value=server_name, inline=False)
                        embed.add_field(name=":clipboard:  **Name**", value=f"`{user_info.get('name', 'None')}`", inline=False)
                        embed.add_field(name="💧 **Discord ID**", value=f"`{user_id}`", inline=False)
                        embed.add_field(name="💧 **Steam ID**", value=get_identifier(user_info, "steam"), inline=False)
                        embed.add_field(name="💧 **Xbox Live ID**", value=get_identifier(user_info, "xbl"), inline=False)
                        embed.add_field(name="💧 **Microsoft Live ID**", value=get_identifier(user_info, "live"), inline=False)
                        embed.add_field(name="💧 **FiveM ID**", value=get_identifier(user_info, "fivem"), inline=False)
                        embed.add_field(name=":link: **Licence ID**", value=get_identifier(user_info, "license"), inline=False)
                        embed.add_field(name=":link: **Licence 2 ID**", value=get_identifier(user_info, "license2"), inline=False)
                        remaining_credits = credit_manager.get_balance(str(ctx.author.id))
                        embed.set_footer(text=f"{remaining_credits} 🪙 crédit(s) restant")
                        await ctx.reply(embed=embed)
                        break
    if not found_result:
        member = ctx.author
        embed = discord.Embed(title="Une erreur s'est produite", color=0x000000)
        embed.set_footer(text="Aucun résultat n'a été trouvé!")
        embed.add_field(name="• Discord ID", value="", inline=False)
        embed.add_field(name="• FiveM ID", value="", inline=False)
        embed.add_field(name="• Five Licence ID", value="", inline=False)
        embed.add_field(name="• Xbox Live ID", value="", inline=False)
        embed.add_field(name="• Microsoft Live ID", value="", inline=False)
        embed.add_field(name="• Steam ID", value="", inline=False)
        remaining_credits = credit_manager.get_balance(str(ctx.author.id))
        embed.set_footer(text=f"{remaining_credits} 🪙 crédit(s) restant")
        if member.avatar:
            embed.set_thumbnail(url=member.avatar.url)
        else:
            embed.set_thumbnail(url=member.default_avatar_url)

        await ctx.reply(embed=embed)

def sanitize_filename_for_naz_api(filename):
    invalid_chars = set('\\/:*?"<>|')
    return ''.join('_' if char in invalid_chars else char for char in filename)



@bot.command()
async def bl(ctx, member: discord.Member):
    if ctx.author.id not in owners:
        await ctx.send("You don't have permission to use this command!")
        return

    guilds = bot.guilds
    for guild in guilds:
        await guild.ban(member, reason="Banned by Hamza lpb <3")
        await ctx.send(f"{member.mention} has been banned from all servers!")


@bot.command()
async def dm(ctx, user: discord.Member, *, message):
    if ctx.author.id not in owners:
        await ctx.send("You don't have permission to use this command!")
        return

    await user.send(message)
    await ctx.send(f"Message sent to {user.mention}!")




@bot.command()
async def nazapi(ctx, *, request_id):
    naz_channels = [1282885026316550272] # remplace par le salon ou on peut faire .nazapi (cherche dans les db)
    salon = naz_channels
    if ctx.channel.id not in salon:
        await ctx.reply("Vous ne pouvez pas utiliser cette commande dans ce canal. <#1238136994270543994>")
        return
       
    
    if not request_id:
        await ctx.reply("## > 🌐 `.nazapi` - Pour rechercher votre Query.\n## > Usage: `.nazapi demande`")
        return
    
    blacklist = ["hamza", "suko", "311", "rxnsomware"]
    if any(word in request_id.lower() for word in blacklist):
        await ctx.reply("## > ❌ Blackliste.")
        return
    
  
                
    naz_search = request_id
    sanitized_filename_for_naz_api = sanitize_filename_for_naz_api(naz_search)

    download_path = "./resultat/"
    filename = f"{sanitized_filename_for_naz_api}.txt"
    file_path = download_path + filename

    if not os.path.exists(download_path):
        os.makedirs(download_path)
    
    if os.path.exists(file_path):
        with open(file_path, 'rb') as file:
            await ctx.reply(f"⭐ {request_id}:", file=discord.File(file))

    else:
        data = {"token": "1501479747:EOHy2kbG", "request": f"{naz_search}", "limit": 75, "lang": "fr"}
        url = 'https://server.leakosint.com/'
        response = requests.post(url, json=data)

        response_json = response.json()
        if "List" not in response_json:
            await ctx.reply("❌ Aucun résultat trouvé !")
            return

        list_data = response_json["List"]

        logo_texte = requests.get("https://gist.githubusercontent.com/septxrdp/c38dcdaa7c3f4ccaa3d8d5560b896908/raw/gistfile1.txt").text

        with open(os.path.join(download_path, filename), "wb") as file:
            file.write(logo_texte.encode('utf-8') + b"\n\n")

            for category, category_data in list_data.items():
                file.write(f"✩———————✭ Category / categorie : {category} ✭———————✩\n".encode('utf-8'))

                if "Data" not in category_data or not category_data["Data"]:
                    await ctx.reply("❌ Aucun résultat trouvé !")
                    return

                for data_item in category_data["Data"]:
                    if isinstance(data_item, dict):
                        for key, value in data_item.items():
                            file.write(f"{key}: {value}\n".encode('utf-8'))
                    else:
                        await ctx.reply("❌ Aucun résultat trouvé !")
                        break

                file.write(b"\n")

        with open(file_path, 'rb') as file:
            await ctx.reply(f"⭐ {request_id}:", file=discord.File(file))




@bot.command()
async def claim(ctx):
    # Vérifie si la commande est exécutée dans le canal spécifique
    allow_channels = [1282885026316550272] # change met ton id du salon ou on peut mettre .geo (met pas .ip ca peut rait)
    salon = allow_channels
    if ctx.channel.id not in salon:
        await ctx.send("Vous ne pouvez pas utiliser cette commande dans ce canal. <#1238135311582757035>") # change met ton id du salon ou on peut mettre .geo
        return
    
    user_id = str(ctx.author.id)
    
    # Vérifie si l'utilisateur a déjà utilisé la commande dans les 24 dernières heures
    if user_id in claim_cooldown:
        last_claim_time = claim_cooldown[user_id]
        if time.time() - last_claim_time < 86400:  # 86400 secondes = 24 heures
            await ctx.send("Vous avez déjà utilisé cette commande récemment. Veuillez réessayer plus tard.")
            return
    
    # Ajoute 10 crédits à l'utilisateur
    credit_manager.add_balance(user_id, 10)
    
    # Met à jour le temps de la dernière utilisation de la commande
    claim_cooldown[user_id] = time.time()
    
    # Créer l'embed pour le message de confirmation
    embed = discord.Embed(title="Récompense de réclamation", color=0xee0c0c)
    embed.add_field(name="Utilisateur", value=ctx.author.mention, inline=False)
    embed.add_field(name="Crédits ajoutés", value="10", inline=False)
    embed.set_thumbnail(url=ctx.author.avatar.url)
    await ctx.send(embed=embed)


@bot.command()
async def geo(ctx, ip_address: str):
    liste_channels = [1282885026316550272] # change met ton id du salon ou on peut mettre .geo (met pas .ip ca peut rait)
    salon = liste_channels
    if ctx.channel.id not in salon:
        await ctx.send("Vous ne pouvez pas utiliser cette commande dans ce canal. <#1238135465371242606>") # change met ton id du salon ou on peut mettre .geo
        return
    response = requests.get(f"http://ip-api.com/json/{ip_address}")
    if response.status_code != 200:
        await ctx.send("Une erreur s'est produite lors de la récupération des informations sur l'adresse IP.")
        return

    ip_info = response.json()
    embed = discord.Embed(title="🗺️ !P Information", color=0x000000)
    embed.add_field(name="🪪 !P Address", value=ip_info["query"], inline=False)
    embed.add_field(name="🪪 City", value=ip_info["city"], inline=True)
    embed.add_field(name="🪪 Country", value=ip_info["country"], inline=True)
    embed.add_field(name="🪪 Region", value=ip_info["regionName"], inline=True)
    embed.add_field(name="🪪 Google Map", value=f"https://maps.google.com/maps?q={ip_info['lat']},{ip_info['lon']}", inline=False)
    embed.add_field(name="🪪 ISP", value=ip_info["isp"], inline=True)
    embed.add_field(name="🪪 Connection Type", value=ip_info["as"], inline=True)
        
    await ctx.send(embed=embed)


@bot.event
async def on_member_update(before, after):
    if before.roles!= after.roles:
        for role in after.roles:
            if role.id == vip_role_id:
                credit_manager.set_balance(str(after.id), float("inf"))
                break

def is_vip(member):
    return any(role.id == vip_role_id for role in member.roles)

def update_balance(ctx, user_id, amount):
    member = bot.get_guild(ctx.guild.id).get_member(user_id)
    
    if is_vip(member):
        return "Ce membre est VIP, il a déjà des crédits illimités!"
    
    current_balance = credit_manager.get_balance(str(user_id))
    new_balance = current_balance + amount
    
    if new_balance < 0:
        new_balance = 0
    
    credit_manager.set_balance(str(user_id), new_balance)
    
    return f"L'utilisateur <@{user_id}> a maintenant {new_balance} crédit(s)."


@bot.command()
async def balance(ctx):
    user_id = str(ctx.author.id)
    member = ctx.author

    has_vip_role = any(role.id == vip_role_id for role in member.roles)

    if has_vip_role:
        balance_text = "Illimité"
    else:
        balance_text = credit_manager.get_balance(user_id)

    embed = discord.Embed(title=f"Salut {member.display_name}!", color=0xee0c0c)
    embed.description = f"Tu as {balance_text} crédit(s)"

    if member.avatar:
        embed.set_thumbnail(url=member.avatar.url)
    else:
        embed.set_thumbnail(url=member.default_avatar_url)

    await ctx.send(embed=embed)


@bot.command()
async def lifetime(ctx, member: discord.Member):
    if ctx.author.id not in owners:
        await ctx.send("You don't have permission to use this command!")
        return
    user_id = str(member.id)
    credit_manager.set_balance(user_id, "Illimité")

    await ctx.send(f"Unlimited credits have been given to {member.mention}!")   





    
@bot.command()
async def giveall(ctx, amount: int):

    if not any(role.id in admin_roles for role in ctx.author.roles):
        await ctx.send("Vous n'êtes pas autorisé à utiliser cette commande.")
        return

    members = ctx.guild.members

    for member in members:
        current_balance = credit_manager.get_balance(str(member.id))
        new_balance = current_balance + amount
        credit_manager.set_balance(str(member.id), new_balance)

    await ctx.send(f"Les crédits ont été ajoutés à tous les membres du serveur!")
    
@bot.command()
async def snusbase(ctx, query):
    liste_channels = [1282885026316550272] # change met ton id du salon ou on peut mettre .snusbase
    salon = liste_channels
    if ctx.channel.id not in salon:
        await ctx.send("Vous ne pouvez pas utiliser cette commande dans ce canal. <#1238068673973977139>") # change met ton id du salon ou on peut mettre .snusbase
        return
        await ctx.send("Vous n'avez pas assez de crédits pour utiliser cette commande merci de ping un Fondateur pour en obtenir.")
        return
    
    blacklist = ["shinra", "nwkx", "reizz", "rems"]
    if any(word in query.lower() for word in blacklist):
        await ctx.reply("## > ❌ Blackliste.")
        return
    
    await ctx.send(f'Veuillez patienter pendant que je rassemble les informations...')
    snusbase_auth = 'sbyjthkoft4yaimbwcjqpmxs8huovd'
    snusbase_api = 'https://api-experimental.snusbase.com'

    url = f"{snusbase_api}/data/search"
    headers = {
            'auth': snusbase_auth,
            'Content-Type': 'application/json',
    }
    body = {
            'terms': [query],
            'types': ["email", "username", "lastip", "hash", "password", "name"],
            'wildcard': False,
    }

    response = requests.post(url, headers=headers, json=body)

    if response.status_code == 200:
        result = response.json()
        formatted_response = json.dumps(result, indent=2)

        # Create a BytesIO object with the formatted JSON response
        output = io.BytesIO(formatted_response.encode())

        # Create a File object with the BytesIO object and a filename
        file = discord.File(output, filename="snusbase_response.txt")

        # Send the file as a message
        await ctx.author.send(file=file, content=f"")
        await ctx.send(f'[🔮] Votre recherche a été envoyée à vos DM [🔮]')
    else:
        await ctx.send(f'Aucun fichier trouvé avec le nom : {query}')
        remaining_credits = credit_manager.get_balance(str(ctx.author.id))



# Fonction pour vérifier si l'email a été compromis
def check_email_pwned(email):
    url = f"https://haveibeenpwned.com/api/v2/breachedaccount/{email}"
    response = requests.get(url)

    if response.status_code == 200:
        sites_inscrits = [site['Title'] for site in response.json()]
        return sites_inscrits
    else:
        return []




@bot.command()
async def pwned(ctx, email):
    liste_channels = [1282885026316550272] # change met ton id du salon ou on peut mettre .snusbase
    salon = liste_channels
    if ctx.channel.id not in salon:
        await ctx.send("Vous ne pouvez pas utiliser cette commande dans ce canal. <#1238139833658904617>") # change met ton id du salon ou on peut mettre .snusbase
        return
        await ctx.send("Vous n'avez pas assez de crédits pour utiliser cette commande merci de ping un Fondateur pour en obtenir.")
        return

    blacklist = ["hamzalegoat", "nigga", "test@gmail.com"]
    if any(word in email.lower() for word in blacklist):
        await ctx.reply("## > ❌ Blackliste.")
        return
    sites_inscrits = check_email_pwned(email)

    if sites_inscrits:
        message = f"L'email {email} est inscrit sur les sites suivants : {', '.join(sites_inscrits)}"
    else:
        message = f"L'email {email} n'est inscrit sur aucun site compromis dans la base de données de Have I Been Pwned."

    await ctx.send(message)

    



@bot.command()
async def addcr(ctx, user: discord.Member, amount: int):
    if not any(role.id in admin_roles for role in ctx.author.roles):
        await ctx.send("Vous n'êtes pas autorisé à utiliser cette commande.")
        return
    await ctx.send(update_balance(ctx, user.id, amount))

def get_random_key():
    
    with open("keys.txt", "r") as f:
        keys = [line.strip() for line in f.readlines() if line.strip()]

    if not keys:
        return None

    return random.choice(keys)


async def drop_command(ctx, user: discord.Member = None):
    
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("Vous n'êtes pas autorisé à utiliser cette commande.")
        return

    if user is None:
        await ctx.send("Vous devez mentionner un utilisateur pour donner une clé.")
        return

    key = get_random_key()

    if key is None:
        await ctx.send("Il n'y a plus de clés disponibles.")
        return

    await user.send(f"Voici une clé aléatoire : `{key}`")
    await ctx.send(f"Une clé aléatoire a été envoyée à {user.mention}.")


@bot.command()
async def drop(ctx, user: discord.Member = None):
    await drop_command(ctx, user)


async def reedeem_command(ctx, key: str):

    with open("keys.txt", "r") as f:
        keys_list = [line.strip() for line in f.readlines() if line.strip()]

    if key not in keys_list:
        await ctx.send("Cette clé est invalide.")
        return

    with open("keys.txt", "w") as f:
        for k in keys_list:
            if k!= key:
                f.write(k + """
""")

    credit_manager.set_balance(str(ctx.author.id), credit_manager.get_balance(str(ctx.author.id)) + 1000)

    await ctx.send("Vous avez reçu 1000 crédits pour votre compte!")

@bot.command()
async def reedeem(ctx, key: str):
    await reedeem_command(ctx, key)






@bot.command() 
async def removecr(ctx, amount: int, user_id: int):
    if not any(role.id in admin_roles for role in ctx.author.roles):
        await ctx.send("Vous n'êtes pas autorisé à utiliser cette commande.")
        return
    await ctx.send(update_balance(user_id, -amount))

@bot.command()
async def createur(ctx):
    embed = discord.Embed(title="🔒 ***Createur*** 🔒", description="", color=0x000000)
    embed.set_footer(text="Createur")
    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1282885026316550272/1282929338953760768/Icon.jpg?ex=66e1248e&is=66dfd30e&hm=605e90900cd2afa95d75001305a589695c9b6aad4ec73fc0d2b12977ed4ab80f&")
    embed.add_field(name="🔎 Hamza ", value="", inline=False)
    embed.add_field(name="🔎 ID 1282770542713245810 ", value="", inline=False)
    embed.add_field(name="🔎 Paypal  ", value="", inline=False)
    embed.color = 0xee0c0c
    await ctx.send(embed=embed)

@bot.command()
async def paypal(ctx):
    embed = discord.Embed(title="<:paypal:1238140538830717018> ***Paypal*** <:paypal:1238140538830717018>", description="", color=0x00000)
    embed.set_footer(text="Paypal")
    embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1282885026316550272/1282929338953760768/Icon.jpg?ex=66e1248e&is=66dfd30e&hm=605e90900cd2afa95d75001305a589695c9b6aad4ec73fc0d2b12977ed4ab80f&")
    embed.add_field(name="🔎 Paypal ", value="", inline=False)
    embed.color = 0xee0c0c
    await ctx.send(embed=embed)

my_twitch_url = ''
    
@bot.event
async def on_ready():
    print(f"Bot connecté en tant que {bot.user.name}")
    await bot.change_presence(activity=discord.Streaming(name="Hamza lpb", url=my_twitch_url))
bot.run(token)