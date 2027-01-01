import os
import json
import asyncio
import aiohttp
from datetime import datetime, timezone

class AsyncQuantumDiscoveryBot:
    def __init__(self):
        self.seismic_api_url = "https://usgs.gov"
        self.weather_api_url = "https://open-meteo.com"
        self.eu_data_api_url = "https://europa.eu"
        self.cern_api_url = "https://cern.ch"
        self.jpl_cad_api_url = "https://nasa.gov"
        self.noaa_kp_url = "https://noaa.gov"

    async def fetch_seismic_activity(self, session, min_magnitude=4.0):
        print(f"[{datetime.now(timezone.utc)}] -> Start: Skaner Sejsmiczny USGS")
        params = {
            "format": "geojson",
            "starttime": datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00"),
            "minmagnitude": min_magnitude
        }
        try:
            async with session.get(self.seismic_api_url, params=params, timeout=12) as response:
                if response.status == 200:
                    data = await response.json()
                    events = []
                    for feat in data.get("features", [])[:5]:
                        props = feat.get("properties", {})
                        coords = feat.get("geometry", {}).get("coordinates", [0, 0, 0])
                        weather = await self.fetch_weather_for_event(session, coords[1], coords[0])
                        events.append({
                            "location": props.get("place", "Unknown"),
                            "magnitude": props.get("mag", 0),
                            "time": datetime.fromtimestamp(props.get("time", 0) / 1000, tz=timezone.utc).isoformat(),
                            "depth_km": coords[2],
                            "current_weather": weather
                        })
                    return events
        except Exception as e:
            print(f"[WARN] Seismic error: {e}")
        return []

    async def fetch_weather_for_event(self, session, lat, lon):
        params = {"latitude": lat, "longitude": lon, "current": "temperature_2m,relative_humidity_2m"}
        try:
            async with session.get(self.weather_api_url, params=params, timeout=8) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get("current", {})
        except Exception:
            pass
        return {}

    async def fetch_jpl_asteroids(self, session):
        print(f"[{datetime.now(timezone.utc)}] -> Start: NASA JPL Close-Approach Skaner")
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        params = {"date-min": today, "date-max": "+7", "dist-max": "0.05", "limit": 5}
        try:
            async with session.get(self.jpl_cad_api_url, params=params, timeout=12) as response:
                if response.status == 200:
                    data = await response.json()
                    fields = data.get("fields", [])
                    rows = data.get("data", [])
                    extracted = []
                    for r in rows[:4]:
                        row_dict = dict(zip(fields, r))
                        dist_au = float(row_dict.get("dist", 0))
                        extracted.append({
                            "name": row_dict.get("des", "Unknown NEO"),
                            "close_approach_date": row_dict.get("cd", today),
                            "close_approach_distance_km": round(dist_au * 149597870.7, 1),
                            "velocity_km_s": round(float(row_dict.get("v_rel", 0)), 2)
                        })
                    return extracted
        except Exception as e:
            print(f"[WARN] JPL CAD error: {e}")
        return []

    async def fetch_noaa_space_weather(self, session):
        print(f"[{datetime.now(timezone.utc)}] -> Start: NOAA Space Weather (Indeks Kp)")
        try:
            async with session.get(self.noaa_kp_url, timeout=10) as response:
                if response.status == 200:
                    data = await response.json()
                    if len(data) > 1:
                        latest = data[-1]
                        return {"timestamp_utc": latest[0], "kp_index": float(latest[1])}
        except Exception as e:
            print(f"[WARN] NOAA error: {e}")
        return {}

    async def fetch_cern_physics_data(self, session, query="higgs"):
        print(f"[{datetime.now(timezone.utc)}] -> Start: CERN Open Data API")
        params = {"q": query, "size": 2}
        try:
            async with session.get(self.cern_api_url, params=params, timeout=12) as response:
                if response.status == 200:
                    data = await response.json()
                    hits = data.get("hits", {}).get("hits", [])
                    return [
                        {
                            "title": h.get("metadata", {}).get("title", "CERN Record"),
                            "experiment": ", ".join(h.get("metadata", {}).get("experiment", ["LHC"]))
                        }
                        for h in hits
                    ]
        except Exception as e:
            print(f"[WARN] CERN error: {e}")
        return []

    async def fetch_eu_open_data(self, session, query="climate"):
        print(f"[{datetime.now(timezone.utc)}] -> Start: API Unii Europejskiej")
        params = {"q": query, "limit": 2}
        try:
            async with session.get(self.eu_data_api_url, params=params, timeout=12) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get("result", {}).get("results", [])
                    return [
                        {
                            "title": d.get("title", {}).get("en", "EU Dataset"),
                            "publisher": d.get("publisher", {}).get("name", "EU Open Data")
                        }
                        for d in results
                    ]
        except Exception as e:
            print(f"[WARN] EU data error: {e}")
        return []

    def update_readme(self, output_data):
        print(f"[{datetime.now(timezone.utc)}] -> Aktualizacja pliku README.md...")
        kp_info = output_data.get("space_weather", {})
        kp_val = kp_info.get("kp_index", "N/A")

        readme_content = f"""# 🤖 AINUMPSA Core Engine

Autonomiczny system korelacji danych planetarnych oraz walidacji pól tensorowych przestrzeni 3D (`ROOM_[1:1:2]`).

### 🕒 Ostatnia synchronizacja matrycy
* **Timestamp (UTC)**: `{output_data.get('timestamp_utc')}`
* **Status procesów**: `Aktywny (Zielony)` 🟢
* **Pogoda kosmiczna (NOAA Kp-index)**: `{kp_val}`

### 🌍 Aktywne anomalie sejsmiczne (USGS)

| Lokalizacja | Magnituda | Czas zdarzenia (UTC) | Temperatura w epicentrum |
| :--- | :---: | :---: | :---: |
"""
        events = output_data.get("seismic_events", [])
        if not events:
            readme_content += "| Brak silnych anomalii (>= 4.0 M) w bieżącym oknie | - | - | - |\n"
        for e in events:
            weather = e.get("current_weather", {})
            temp = f"{weather.get('temperature_2m', '-')} °C" if weather else "-"
            readme_content += f"| {e.get('location')} | **{e.get('magnitude')}** | {e.get('time')[:19]} | {temp} |\n"

        readme_content += """
### 🌌 Obiekty Bliskie Ziemi (NASA JPL Close-Approach)

| Identyfikator obiektu | Data zbliżenia | Dystans podejścia (km) | Prędkość względna (km/s) |
| :--- | :---: | :---: | :---: |
"""
        asteroids = output_data.get("nasa_asteroids", [])
        if not asteroids:
            readme_content += "| Brak obiektów w promieniu 0.05 AU | - | - | - |\n"
        for a in asteroids:
            dist = f"{float(a.get('close_approach_distance_km', 0)):,.0f}"
            vel = f"{float(a.get('velocity_km_s', 0)):.2f}"
            readme_content += f"| **{a.get('name')}** | {a.get('close_approach_date')} | {dist} | {vel} |\n"

        with open("README.md", "w", encoding="utf-8") as f:
            f.write(readme_content)

    async def run_discovery(self):
        os.makedirs("knowledge_base", exist_ok=True)
        async with aiohttp.ClientSession() as session:
            seismic, asteroids, space_weather, cern, eu_data = await asyncio.gather(
                self.fetch_seismic_activity(session),
                self.fetch_jpl_asteroids(session),
                self.fetch_noaa_space_weather(session),
                self.fetch_cern_physics_data(session),
                self.fetch_eu_open_data(session)
            )

        output_data = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "space_weather": space_weather,
            "seismic_events": seismic,
            "nasa_asteroids": asteroids,
            "cern_records": cern,
            "eu_datasets": eu_data
        }

        with open("knowledge_base/planetary_matrix.json", "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        self.update_readme(output_data)
        print("[SUCCESS] Matryca danych planetarnych i kosmicznych zaktualizowana!")

if __name__ == "__main__":
    bot = AsyncQuantumDiscoveryBot()
    asyncio.run(bot.run_discovery())
