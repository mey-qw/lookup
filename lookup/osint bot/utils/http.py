"""
Fonctions utilitaires HTTP asynchrones avec aiohttp.
"""
import aiohttp
import asyncio
from typing import Optional

async def fetch_json(url: str, headers: Optional[dict]=None, params: Optional[dict]=None, timeout: int=15):
    """Requête GET asynchrone et retourne JSON si possible."""
    timeout_cfg = aiohttp.ClientTimeout(total=timeout)
    async with aiohttp.ClientSession(timeout=timeout_cfg) as session:
        async with session.get(url, headers=headers, params=params) as resp:
            text = await resp.text()
            try:
                return resp.status, await resp.json()
            except Exception:
                return resp.status, {"raw": text}
