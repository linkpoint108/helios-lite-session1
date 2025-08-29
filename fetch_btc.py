#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_btc.py — Simple market probe for Helios Layer-1

Features:
- --symbol SYMBOL       (default: BTCUSDT) e.g. ETHUSDT, SOLUSDT
- --timeout SECONDS     (HTTP timeout; default: 10)
- --loop N              (poll every N seconds; Ctrl+C to stop)
- --count K             (# of iterations when looping; default: infinite unless set)
- --csv PATH            (append results as CSV with header on first write)
- --json PATH           (append line-delimited JSON)
- --exchange EX         ("binance" [default] or "kraken-spot" ticker map)

Print format:
YYYY-MM-DD HH:MM:SS BTC/USDT: 111,592.85
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone
from typing import Tuple, Optional

import requests

BINANCE_URL = "https://api.binance.com/api/v3/ticker/price"
KRAKEN_TICKER_URL = "https://api.kraken.com/0/public/Ticker"

def now_local_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def fetch_price(symbol: str, exchange: str, timeout: int) -> Tuple[Optional[float], Optional[str]]:
    try:
        if exchange.lower() == "binance":
            r = requests.get(BINANCE_URL, params={"symbol": symbol}, timeout=timeout)
            r.raise_for_status()
            data = r.json()
            return float(data["price"]), None
        elif exchange.lower() == "kraken-spot":
            if symbol.upper() == "BTCUSDT":
                pair = "XBTUSDT"
            else:
                pair = symbol.upper()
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

def pretty_symbol(symbol: str) -> str:
    s = symbol.upper()
    if len(s) > 3 and s.endswith("USDT"):
        return f"{s[:-4]}/USDT"
    if len(s) > 3 and s.endswith("USD"):
        return f"{s[:-3]}/USD"
    return s

def write_csv(path: str, ts_local: str, exchange: str, symbol: str, price: float) -> None:
    exists = os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if not exists:
            w.writerow(["ts_local", "exchange", "symbol", "price"])
        w.writerow([ts_local, exchange, symbol.upper(), f"{price:.8f}"])

def write_json(path: str, ts_local: str, exchange: str, symbol: str, price: float) -> None:
    record = {
        "ts_local": ts_local,
        "exchange": exchange,
        "symbol": symbol.upper(),
        "price": price,
        "ts_utc": datetime.now(timezone.utc).isoformat()
    }
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

def run_once(args) -> int:
    ts = now_local_str()
    price, err = fetch_price(args.symbol.upper(), args.exchange, args.timeout)
    sym_pretty = pretty_symbol(args.symbol)
    if err:
        print(f"{ts} {sym_pretty}: ERROR ({err})")
        return 2
    if price >= 1000:
        price_str = f"{price:,.2f}"
    elif price >= 1:
        price_str = f"{price:,.4f}"
    else:
        price_str = f"{price:.8f}"
    line = f"{ts} {sym_pretty}: {price_str}"
    print(line)
    if args.csv:
        write_csv(args.csv, ts, args.exchange, args.symbol, price)
    if args.json:
        write_json(args.json, ts, args.exchange, args.symbol, price)
    return 0

def main():
    p = argparse.ArgumentParser(description="Lightweight market probe")
    p.add_argument("--symbol", default="BTCUSDT", help="Symbol like BTCUSDT, ETHUSDT")
    p.add_argument("--timeout", type=int, default=10, help="HTTP timeout seconds")
    p.add_argument("--loop", type=int, default=0, help="Poll every N seconds (0 = run once)")
    p.add_argument("--count", type=int, default=0, help="Stop after K iterations when looping (0 = infinite)")
    p.add_argument("--csv", help="Append results to CSV file")
    p.add_argument("--json", help="Append results to line-delimited JSON file")
    p.add_argument("--exchange", default="binance", help='Exchange: "binance" or "kraken-spot"')
    args = p.parse_args()

    if args.loop and args.loop < 0:
        print("--loop must be >= 0", file=sys.stderr)
        sys.exit(2)
    if args.count and args.count < 0:
        print("--count must be >= 0", file=sys.stderr)
        sys.exit(2)

    if args.loop == 0:
        sys.exit(run_once(args))

    i = 0
    try:
        while True:
            rc = run_once(args)
            i += 1
            if args.count and i >= args.count:
                sys.exit(rc)
            time.sleep(args.loop)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        sys.exit(130)

if __name__ == "__main__":
    main()
