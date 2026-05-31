"""
Shodan wrapper minimal.
"""
from shodan import Shodan
from config.config import Config

def shodan_host_search(ip_or_domain: str):
    """Recherche basique d'un hôte via Shodan. Nécessite SHODAN_API_KEY."""
    if not Config.SHODAN_API_KEY:
        return {"ok": False, "error": "Clé SHODAN non configurée."}
    api = Shodan(Config.SHODAN_API_KEY)
    try:
        res = api.host(ip_or_domain)
        return {"ok": True, "data": res}
    except Exception as e:
        return {"ok": False, "error": str(e)}
