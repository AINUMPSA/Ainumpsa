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

    lines.append(f"\n[STATUS] 1 > 0 LOCKED")
    lines.append("=" * 60)

    report = "\n".join(lines)
    with open("status_report.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print(report)
    print("\n✅ Zapisano status_report.txt")

if __name__ == "__main__":
    main()
