"""
Reverse image search wrappers (placeholders).
On peut intégrer Google Vision, TinEye, Yandex via leurs API.
Ici on renvoie un résultat factice si aucune clé n'est fournie.
"""
from typing import Dict

def reverse_search_url(image_url: str) -> Dict:
    """
    Exemple: si une clé TinEye/Google est fournie, appeler l'API.
    Sinon, retourner une structure conseillée pour l'implémentation.
    """
    # TODO: implémenter appels réels (Google Vision, TinEye, Yandex)
    return {
        "ok": True,
        "source": "placeholder",
        "matches": [],
        "note": "Implémenter l'appel à une API de reverse-image (Google Vision / TinEye)."
    }
