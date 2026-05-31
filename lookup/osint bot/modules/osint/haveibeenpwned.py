"""
Have I Been Pwned (HIBP) wrapper.
Documentation: https://haveibeenpwned.com/API/v3
"""
import requests
from typing import Dict
from config.config import Config

BASE = "https://haveibeenpwned.com/api/v3"

def check_email(email: str) -> Dict:
    """Vérifie si un email apparaît dans HIBP. Utilise l'API si clé fournie, sinon retourne un message d'avertissement."""
    headers = {"User-Agent": "osint-bot/1.0"}
    if Config.HIBP_API_KEY:
        headers["hibp-api-key"] = Config.HIBP_API_KEY
        r = requests.get(f"{BASE}/breachedaccount/{email}", headers=headers, params={"truncateResponse":"false"})
        if r.status_code == 200:
            return {"ok": True, "found": r.json()}
        elif r.status_code == 404:
            return {"ok": True, "found": []}
        else:
            return {"ok": False, "status": r.status_code, "text": r.text}
    else:
        return {"ok": False, "error": "Clé HIBP non configurée. Voir config/.env.example"}
