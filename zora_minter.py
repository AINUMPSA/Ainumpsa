#!/usr/bin/env python3
"""
AINUMPSA – Zora Auto-Minter v3.0 (Safe / Dry-Run)
- Domyślnie NIC nie wysyła (dry-run).
- Czyta karty z ready_to_mint/*_MINT_CARD.json.
- Nie ma hardcoded kontraktu 0x8434...
- Transakcje on-chain wymagają jawnego --execute + ZORA_PRIVATE_KEY.
"""
import os, json, glob, argparse, sys
from pathlib import Path
from datetime import datetime, timezone

READY_DIR = Path("ready_to_mint")
CATALOG = Path("zora_vault/catalog.json")
LOG_FILE = Path("zora_vault/mint_log.json")

def load_cards():
    cards = []
    for p in sorted(READY_DIR.glob("*_MINT_CARD.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            d["_card_file"] = str(p)
            cards.append(d)
        except Exception as e:
            print(f"[WARN] {p}: {e}")
    return cards

def append_log(entry):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    log = []
    if LOG_FILE.exists():
        try:
            log = json.loads(LOG_FILE.read_text(encoding="utf-8"))
        except Exception:
            log = []
    log.append(entry)
    LOG_FILE.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

def main():
    ap = argparse.ArgumentParser(description="AINUMPSA Zora Minter v3.0")
    ap.add_argument("--execute", action="store_true", help="Wysyła transakcje on-chain (wymaga ZORA_PRIVATE_KEY)")
    ap.add_argument("--limit", type=int, default=0, help="Maksymalna liczba kart do przetworzenia (0 = wszystkie)")
    args = ap.parse_args()

    mode = "EXECUTE" if args.execute else "DRY-RUN"
    print(f"=== AINUMPSA ZORA MINTER v3.0 [{mode}] ===")

    cards = load_cards()
    if not cards:
        print("Brak kart w ready_to_mint/. Nic do zrobienia.")
        return
    if args.limit > 0:
        cards = cards[:args.limit]

    print(f"Znaleziono {len(cards)} kart gotowych do mintowania.\n")

    for i, card in enumerate(cards, 1):
        name = card.get("suggested_name", "?")
        ticker = card.get("ticker", "1>0")
        img = card.get("mint_ready_file", "?")
        sha = card.get("sha256", "")[:12]
        print(f"[{i}/{len(cards)}] {name} | ticker={ticker} | img={img} | sha={sha}...")

    if not args.execute:
        print("\n[DRY-RUN] Nic nie wysłano. Aby wykonać mint, dodaj --execute i ustaw ZORA_PRIVATE_KEY.")
        print("Przykład: ZORA_PRIVATE_KEY=0x... python zora_minter.py --execute --limit 1")
        return

    # === EXECUTE ===
    private_key = os.environ.get("ZORA_PRIVATE_KEY")
    if not private_key:
        print("[ERROR] Brak ZORA_PRIVATE_KEY w środowisku. Przerywam.")
        sys.exit(1)

    try:
        from web3 import Web3
    except ImportError:
        print("[ERROR] Brak biblioteki web3. Zainstaluj: pip install web3")
        sys.exit(1)

    rpc = os.environ.get("ZORA_RPC_URL", "https://mainnet.base.org")
    w3 = Web3(Web3.HTTPProvider(rpc))
    if not w3.is_connected():
        print(f"[ERROR] Brak połączenia z RPC: {rpc}")
        sys.exit(1)

    account = w3.eth.account.from_key(private_key)
    bal = w3.eth.get_balance(account.address)
    print(f"[INFO] Portfel: {account.address} | saldo: {w3.from_wei(bal, 'ether')} ETH")
    if bal == 0:
        print("[ERROR] Zero ETH na portfelu. Zasil konto na Base i spróbuj ponownie.")
        sys.exit(1)

    print("\n[EXECUTE] Transakcje on-chain nie są jeszcze aktywne w tym szablonie.")
    print("Wymagana integracja z Zora Protocol SDK/API (krok następny po testach dry-run).")
    print("Ten szkielet celowo nie wysyła transakcji, dopóki nie zostanie podłączony oficjalny endpoint.")

if __name__ == "__main__":
    main()
