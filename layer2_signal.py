from __future__ import annotations
import argparse, csv, sys
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from config_loader import load_config

def find_price_column(df: pd.DataFrame) -> str:
    for c in ("close","price","last_price","Last Price"):
        if c in df.columns: return c
    for c in reversed(df.columns.tolist()):
        if pd.api.types.is_numeric_dtype(df[c]): return c
    raise ValueError("No numeric price column found")

def compute_signal(input_file: Path, window: int, zthr: float):
    df = pd.read_csv(input_file)
    col = find_price_column(df)
    s = df[col].astype(float)
    rm = s.rolling(window=window, min_periods=window).mean()
    rs = s.rolling(window=window, min_periods=window).std(ddof=0)
    last_price = float(s.iloc[-1])
    last_mean  = float(rm.iloc[-1])
    last_std   = float(rs.iloc[-1]) if pd.notna(rs.iloc[-1]) else 0.0
    z = (last_price - last_mean) / last_std if last_std > 0 else 0.0
    if last_std == 0 or not pd.notna(last_mean):
        decision = "FLAT"
    elif last_price < (last_mean - zthr*last_std):
        decision = "LONG"
    elif last_price > (last_mean + zthr*last_std):
        decision = "SHORT"
    else:
        decision = "FLAT"
    return last_price, last_mean, last_std, z, decision

def append_csv(out_csv: Path, row: dict):
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    write_header = not out_csv.exists()
    with out_csv.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=row.keys())
        if write_header: w.writeheader()
        w.writerow(row)

def main():
    cfg = load_config()
    p = argparse.ArgumentParser(description="Layer2 rolling-mean z-score signal (mean reversion).")
    p.add_argument("--input", default=str((Path(cfg["paths"]["root"]) / cfg["layer2"]["input_csv"]).resolve()))
    p.add_argument("--window", type=int, default=cfg["layer2"]["window"])
    p.add_argument("--z", type=float, default=cfg["layer2"]["z"])
    args = p.parse_args()

    input_file = Path(args.input)
    if not input_file.exists():
        print(f"ERROR: CSV not found: {input_file}", file=sys.stderr)
        sys.exit(2)

    price, mean, std, z, decision = compute_signal(input_file, args.window, args.z)
    row = {
        "ts_utc": datetime.now(timezone.utc).isoformat(),
        "price": f"{price:.8f}",
        "mean": f"{mean:.8f}",
        "std": f"{std:.8f}",
        "z": f"{z:.6f}",
        "decision": decision,
        "window": args.window,
        "z_thr": args.z,
        "source": input_file.name
    }
    out_csv = Path(cfg["paths"]["layer2_decisions"])
    append_csv(out_csv, row)
    print(f"Wrote row -> {out_csv}")

if __name__ == "__main__":
    main()
