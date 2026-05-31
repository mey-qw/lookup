"""
Whois lookup wrapper.
"""
import whois

def lookup(domain: str):
    """
    Retourne les informations WHOIS d'un domaine.
    Attention: l'appel peut être lent et non fiable selon le TLD.
    """
    try:
        w = whois.whois(domain)
        return {"ok": True, "data": w}
    except Exception as e:
        return {"ok": False, "error": str(e)}
