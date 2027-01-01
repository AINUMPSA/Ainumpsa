import os, json, asyncio, aiohttp
from datetime import datetime, timezone

ENDPOINTS = {
    "usgs": "https://usgs.gov",
    "jpl": "https://nasa.gov",
    "noaa": "https://noaa.gov",
    "cern": "https://cern.ch",
    "eu": "https://europa.eu"
}

async def fetch_json(session, url):
    try:
        async with session.get(url, timeout=12) as resp:
            return await resp.json() if resp.status == 200 else {}
    except Exception as err:
        print(f"[WARN] {url} -> {err}")
        return {}

async def main():
    os.makedirs("knowledge_base", exist_ok=True)
    async with aiohttp.ClientSession() as session:
        keys = list(ENDPOINTS.keys())
        values = await asyncio.gather(*(fetch_json(session, ENDPOINTS[k]) for k in keys))
    payload = {"updated_utc": datetime.now(timezone.utc).isoformat(), "sources": dict(zip(keys, values))}
    with open("knowledge_base/planetary_matrix.json", "w", encoding="utf-8") as out:
        json.dump(payload, out, indent=2, ensure_ascii=False)
    print("[OK] Zapisano dane z 5 darmowych API do knowledge_base/planetary_matrix.json")

if __name__ == "__main__":
    asyncio.run(main())
