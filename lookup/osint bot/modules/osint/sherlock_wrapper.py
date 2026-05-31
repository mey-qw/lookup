"""
Wrapper léger pour Sherlock (recherche de comptes sur ~300 services).
NOTE: Sherlock est un projet externe (https://github.com/sherlock-project/sherlock).
Ici on fournit un wrapper qui appelle Sherlock en subprocess si installé.
"""
import asyncio
import shutil
import json
from typing import Dict

async def sherlock_search(username: str, timeout: int = 60) -> Dict:
    """
    Lance sherlock en subprocess si la commande est disponible.
    Retourne un dict minimal avec résultats.
    """
    if shutil.which("sherlock") is None:
        return {"ok": False, "error": "sherlock non installé sur le système."}
    proc = await asyncio.create_subprocess_exec("sherlock", username, "--json", "--timeout", str(timeout),
                                                stdout=asyncio.subprocess.PIPE,
                                                stderr=asyncio.subprocess.PIPE)
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        return {"ok": False, "stderr": stderr.decode(errors='ignore')}
    try:
        data = json.loads(stdout.decode())
        return {"ok": True, "data": data}
    except Exception as e:
        return {"ok": False, "error": str(e)}
