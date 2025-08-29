#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
layer1_market_probe.py — Helios Layer-1 multi-symbol market probe

- Fetches last prices for multiple symbols on a schedule.
- Writes CSV and/or line-delimited JSON.
- Human-readable console line per sample.

Usage examples:
  python layer1_market_probe.py --symbols BTCUSDT,ETHUSDT,SOLUSDT --loop 5 --count 20 --csv data\l1_probe.csv --json data\l1_probe.json
  python layer1_market_probe.py --symbols BTCUSDT --timeout 5
"""

from __future__ import annotations
import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone
from typing import List, Tuple, Optional, Dict

import requests

BINANCE_URL = "https://api.binance.com/api/v3/ticker/price"
KRAKEN_TICKER_URL = "https://api.kraken.com/0/public/Ticker"

def now_local_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def pretty_symbol(symbol: str) -> str:
    s = symbol.upper()
    if len(s) > 3 and s.endswith("USDT"):
        return f"{s[:-4]}/USDT"
    if len(s) > 3 and s.endswith("USD"):
        return f"{s[:-3]}/USD"
    return s

def fetch_price(symbol: str, exchange: str, timeout: int) -> Tuple[Optional[float], Optional[str]]:
    try:
        if exchange.lower() == "binance":
            r = requests.get(BINANCE_URL, params={"symbol": symbol}, timeout=timeout)
            r.raise_for_status()
            data = r.json()
            return float(data["price"]), None
        elif exchange.lower() == "kraken-spot":
            pair = "XBTUSDT" if symbol.upper() == "BTCUSDT" else symbol.upper()
            r = requests.get(KRAKEN_TICKER_URL, params={"pair": pair}, timeout=timeout)
            r.raise_for_status()
            payload = r.json()
            if payload.get("error"):
                return None, f"kraken_error:{payload['error']}"
            key = list(payload["result"].keys())[0]
            price = float(payload["result"][key]["c"][0])
            return price, None
        else:
            return None, f"unsupported_exchange:{exchange}"
    except requests.exceptions.Timeout:
        return None, "timeout"
    except requests.HTTPError as e:
        return None, f"http_error:{e.response.status_code}"
    except Exception as e:
        return None, f"error:{type(e).__name__}:{e}"

def ensure_dir(path: str) -> None:
    d = os.path.dirname(path)
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)

def write_csv(path: str, rows: List[Dict[str, str]]) -> None:
    ensure_dir(path)
    exists = os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ts_local", "ts_utc", "exchange", "symbol", "price"])
        if not exists:
            w.writeheader()
        for r in rows:
            w.writerow(r)

def write_json(path: str, rows: List[Dict[str, str]]) -> None:
    ensure_dir(path)
    with open(path, "a", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

def format_price(p: float) -> str:
    if p >= 1000:
        return f"{p:,.2f}"
    elif p >= 1:
        return f"{p:,.4f}"
    else:
        return f"{p:.8f}"

def sample_once(symbols: List[str], exchange: str, timeout: int, csv_path: Optional[str], json_path: Optional[str]) -> int:
    ts_local = now_local_str()
    ts_utc = datetime.now(timezone.utc).isoformat()
    rows: List[Dict[str, str]] = []

    rc_overall = 0
    for s in symbols:
        price, err = fetch_price(s.upper(), exchange, timeout)
        sym_pretty = pretty_symbol(s)
        if err:
            print(f"{ts_local} {sym_pretty}: ERROR ({err})")
            rc_overall = rc_overall or 2
            continue
        print(f"{ts_local} {sym_pretty}: {format_price(price)}")
        row = {
            "ts_local": ts_local,
            "ts_utc": ts_utc,
            "exchange": exchange,
            "symbol": s.upper(),
            "price": f"{price:.8f}",
        }
        rows.append(row)

    if rows:
        if csv_path:
            write_csv(csv_path, rows)
        if json_path:
            write_json(json_path, rows)

    return rc_overall

def parse_args():
    p = argparse.ArgumentParser(description="Helios Layer-1 multi-symbol probe")
    p.add_argument("--symbols", required=True, help="Comma-separated symbols, e.g. BTCUSDT,ETHUSDT,SOLUSDT")
    p.add_argument("--exchange", default="binance", help='Exchange: "binance" (default) or "kraken-spot"')
    p.add_argument("--timeout", type=int, default=10, help="HTTP timeout seconds")
    p.add_argument("--loop", type=int, default=0, help="Poll every N seconds (0 = run once)")
    p.add_argument("--count", type=int, default=0, help="Stop after K iterations when looping (0 = infinite)")
    p.add_argument("--csv", default="data/l1_probe.csv", help="Append to CSV path (default: data/l1_probe.csv)")
    p.add_argument("--json", default="data/l1_probe.json", help="Append to JSON path (default: data/l1_probe.json)")
    return p.parse_args()

def main() -> int:
    args = parse_args()
    symbols = [s.strip() for s in args.symbols.split(",") if s.strip()]
    if not symbols:
        print("No symbols provided.", file=sys.stderr)
        return 2
    if args.loop < 0 or args.count < 0:
        print("--loop and --count must be >= 0", file=sys.stderr)
        return 2

    if args.loop == 0:
        return sample_once(symbols, args.exchange, args.timeout, args.csv, args.json)

    i = 0
    try:
        while True:
            rc = sample_once(symbols, args.exchange, args.timeout, args.csv, args.json)
            i += 1
            if args.count and i >= args.count:
                return rc
            time.sleep(args.loop)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        return 130

if __name__ == "__main__":
    raise SystemExit(main())
