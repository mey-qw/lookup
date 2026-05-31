# OSINT Multi-Platform Bot (Discord + Telegram)

Ce projet est un **scaffold** (squelette) complet pour un bot OSINT multi-plateforme — Discord et Telegram — écrit en Python 3.10+.
Il fournit une architecture modulaire, des exemples d'intégration de sources OSINT, une gestion des clés via `.env`, la journalisation, et des commandes de base.

## Avertissement éthique & légal
Ce bot **n'effectue que** des recherches sur des sources publiques. N'utilisez pas ce code pour accéder à des systèmes sans autorisation. Respectez la loi et la politique d'utilisation des APIs.

## Structure du projet
```
osint_bot_project/
├─ main.py
├─ config/
│  ├─ config.py
│  └─ .env.example
├─ discord_bot/
│  └─ bot.py
├─ telegram_bot/
│  └─ bot.py
├─ modules/
│  └─ osint/
│     ├─ haveibeenpwned.py
│     ├─ shodan_scan.py
│     ├─ whois_lookup.py
│     ├─ reverse_image.py
│     ├─ leak_monitor.py
│     └─ sherlock_wrapper.py
├─ utils/
│  ├─ logger.py
│  └─ http.py
├─ requirements.txt
└─ README.md
```

## Installation rapide
1. Créez un environnement Python 3.10+:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Copiez `config/.env.example` en `.env` et remplissez les clés API nécessaires.

3. Lancement (démarre Discord + Telegram en parallèle):
```bash
python main.py
```

## Exemples de commandes
### Discord (slash commands)
- `/search q:<pseudonyme|email|domaine>` — recherche multi-source
- `/whois domain:<example.com>` — whois + DNS + shodan
- `/leak email:<user@example.com>` — vérifie Have I Been Pwned

### Telegram (commands)
- `/search <query>`
- `/whois <domain>`
- `/leak <email>`

## Hébergement
- Serveur Linux (Ubuntu) recommandé.
- Utiliser systemd pour exécuter `main.py` en tant que service.
- Pour montée en charge: dockerisez l'app et utilisez un orchestrateur (Docker Compose, Kubernetes).

## Extensions futures
- Intégration SpiderFoot / Maltego transforms.
- Dash web pour visualisations (FastAPI + React).
- Système d'alertes avancé (webhooks, intégration SIEM).
- Métriques et monitoring (Prometheus + Grafana).

--- 
Tous les modules contiennent des TODO indiquant où insérer les clés et appels réels aux APIs.
