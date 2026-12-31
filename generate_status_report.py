#!/usr/bin/env python3
"""AINUMPSA — Status Report Generator"""

import os, json, glob
from datetime import datetime

def count_files(pattern):
    return len(glob.glob(pattern))

def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default

def main():
    lines = []
    lines.append("=" * 60)
    lines.append("AINUMPSA STATUS REPORT")
    lines.append(f"Czas: {datetime.now().isoformat()}")
    lines.append("=" * 60)

    tokens = count_files("tokens/*.json")
    lines.append(f"\n[TOKENY] {tokens} Reality Crystals w tokens/")

    collisions = count_files("collision_results/collision_*.json")
    latest = load_json("collision_results/latest.json", {})
    lines.append(f"[COLLISION] {collisions} plików, latest: {latest.get('timestamp', 'brak')}")

    tensor = load_json("tensor_t_logs.json", {})
    lines.append(f"[TENSOR] max_div={tensor.get('max_div', 'brak')}, mean_div={tensor.get('mean_div', 'brak')}")

    kb = count_files("knowledge_base/*")
    lines.append(f"[KNOWLEDGE] {kb} plików w knowledge_base/")

    nft = count_files("nft_ready/*")
    lines.append(f"[NFT_READY] {nft} plików")

    vis = count_files("visuals/*")
    lines.append(f"[VISUALS] {vis} plików")

    # === DANE ZEWNĘTRZNE (planetarium/CERN/QRNG/kosmos) ===
    acoustic = load_json("acoustic_resonance_report.json", {})
    cosmic = load_json("cosmic_patterns_log.json", {})
    polar = load_json("collision_matrix_polar.json", {})
    crypto = load_json("crypto_prices.json", {})
    gold = load_json("gold_price.json", {})
    nasdaq = load_json("nasdaq_price.json", {})

    # Rezonans akustyczny — prawdziwe klucze
    base_freq = acoustic.get("base_frequency", "brak")
    nodes = acoustic.get("total_analyzed_nodes", 0)
    profiles = acoustic.get("profiles", {})
    in_phase = sum(1 for p in profiles.values() if p.get("phase_state") == "IN_PHASE")
    lines.append(f"[REZONANS] base_frequency={base_freq}, nodes={nodes}, in_phase={in_phase}/{len(profiles)}")

    # Kosmos — pusty
    cosmic_count = cosmic.get("count", 0)
    lines.append(f"[KOSMOS] {cosmic_count} wzorców (puste — brak danych z planetarium)")

    # Mapa polarna — struktura
    coords = polar.get("coordinates", {})
    center = coords.get("center", {})
    fixed = coords.get("fixed_points", [])
    lines.append(f"[POLAR] center={center.get('label', 'brak')}, fixed_points={len(fixed)}")

    # Ceny
    lines.append(f"[CRYPTO] {len(crypto.get('data', []))} punktów")
    lines.append(f"[ZLOTO] {gold.get('price', 'brak')}")

    # NASDAQ — status
    nasdaq_status = nasdaq.get("status", "brak")
    nasdaq_price = nasdaq.get("close_price", 0.0)
    lines.append(f"[NASDAQ] status={nasdaq_status}, close_price={nasdaq_price}")

    lines.append(f"\n[STATUS] 1 > 0 LOCKED")
    lines.append("=" * 60)

    report = "\n".join(lines)
    with open("status_report.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    print("\n✅ Zapisano status_report.txt")

if __name__ == "__main__":
    main()
