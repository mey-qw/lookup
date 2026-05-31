"""
Module de surveillance de fuites (ex. polling HaveIBeenPwned) - conception d'alerte.
Ce module expose une interface simple pour s'abonner et vérifier périodiquement.
"""
import asyncio
from typing import Callable, Dict, List
from modules.osint.haveibeenpwned import check_email

_subscribers: List[Dict] = []

def subscribe_check_email(email: str, callback: Callable[[dict], None]):
    """S'abonne à l'état d'un email. Le callback reçoit les résultats quand un changement survient."""
    _subscribers.append({"email": email, "callback": callback, "last": None})

async def monitor_loop(poll_interval: int = 3600):
    """Boucle asynchrone de surveillance (doit être démarrée par main.py si souhaité)."""
    while True:
        for s in list(_subscribers):
            res = check_email(s["email"])
            if not res.get("ok"):
                continue
            # simplification: compare la longueur des breaches
            count = len(res.get("found", []))
            if s["last"] is None:
                s["last"] = count
            elif count != s["last"]:
                s["last"] = count
                s["callback"]({"email": s["email"], "count": count, "result": res})
        await asyncio.sleep(poll_interval)
