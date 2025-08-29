# layer2_batch.py
# One-shot Layer-2 batch runner:
# - Loads a CSV and computes:
#   (1) Z-score signal (rolling mean/std)
#   (2) Trend signal (EMA fast/slow; ADX shown as NA unless OHLC is present and you add a TA lib)
#   (3) Ensemble score and final_decision
# - Prints a compact 1-row summary table.
# - Friendly errors and install hints.

import sys
import argparse
from pathlib import Path

def _install_hint(mod: str):
    print(f"{mod} is not installed. Try:  python -m pip install {mod}")

def main():
    # ---- Imports with friendly hint ----
    try:
        import pandas as pd
    except ModuleNotFoundError:
        _install_hint("pandas")
        sys.exit(2)

    # ---- CLI ----
    p = argparse.ArgumentParser(prog="layer2_batch.py", add_help=True)
    p.add_argument("--file", "--input", dest="file", required=True, help="Path to CSV input file")
    p.add_argument("--close-col", dest="close_col", default=None, help="Column to use as close/price (auto-detect if omitted)")
    p.add_argument("--window", type=int, default=20, help="Rolling window for z-score (default: 20)")
    p.add_argument("--z", type=float, default=2.0, help="Z threshold for LONG/SHORT (default: 2.0)")
    p.add_argument("--ema-fast", type=int, default=12, help="EMA fast span (default: 12)")
    p.add_argument("--ema-slow", type=int, default=26, help="EMA slow span (default: 26)")
    p.add_argument("--w-z", type=float, default=0.5, help="Weight for z-signal in ensemble (default: 0.5)")
    p.add_argument("--w-trend", type=float, default=0.5, help="Weight for trend signal in ensemble (default: 0.5)")
    args = p.parse_args()

    # ---- Load ----
    path = Path(args.file)
    if not path.exists():
        print(f"Error: File not found: {path}")
        sys.exit(2)

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"Error: failed reading CSV: {e}")
        sys.exit(2)

    # ---- Detect close/price column ----
    close_col = args.close_col
    if close_col is None:
        for c in ["close", "price", "last"]:
            if c in df.columns:
                close_col = c
                break
        if close_col is None:
            # fallback = last numeric column
            num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
            if num_cols:
                close_col = num_cols[-1]

    if not close_col or close_col not in df.columns:
        print("Error: could not detect a close/price column. Use --close-col <name>.")
        sys.exit(2)

    # ---- Sanitize ----
    df[close_col] = pd.to_numeric(df[close_col], errors="coerce")
    df = df.dropna(subset=[close_col])

    need = max(args.window, args.ema_fast, args.ema_slow)
    if len(df) < need:
        print(f"Error: insufficient rows ({len(df)}) for rolling/EMA windows (need >= {need}).")
        sys.exit(2)

    # ---- Z-score signal ----
    roll = df[close_col].rolling(args.window)
    roll_mean = roll.mean()
    roll_std = roll.std(ddof=0)
    z = (df[close_col] - roll_mean) / roll_std

    def z_sig_func(val: float, th: float):
        if pd.isna(val):
            return "FLAT"
        if val >= th:
            return "LONG"
        if val <= -th:
            return "SHORT"
        return "FLAT"

    z_signal = z.apply(lambda v: z_sig_func(v, args.z))

    # ---- Trend signal (EMA crossover) ----
    ema_fast = df[close_col].ewm(span=args.ema_fast, adjust=False).mean()
    ema_slow = df[close_col].ewm(span=args.ema_slow, adjust=False).mean()

    # LONG if fast > slow, SHORT if fast < slow, FLAT if equal/NaN
    trend_signal = (ema_fast > ema_slow).map({True: "LONG", False: "SHORT"})
    trend_signal[ema_fast.eq(ema_slow) | ema_fast.isna() | ema_slow.isna()] = "FLAT"

    # ---- ADX placeholder ----
    # Spec says proceed without ADX if OHLC absent (single warning). For simplicity we surface "NA".
    adx_col = "NA"
    if {"high", "low", "close"}.issubset(df.columns):
        # If you want real ADX later, plug in a TA library here.
        adx_col = "NA"

    # ---- Ensemble ----
    def dir_to_num(s):
        return {"LONG": 1, "FLAT": 0, "SHORT": -1}.get(str(s).upper(), 0)

    import pandas as pd  # ensure name is in scope for functions above
    score = args.w_z * z_signal.map(dir_to_num) + args.w_trend * trend_signal.map(dir_to_num)

    # Final decision from score
    def final_from_score(s):
        if s > 0.2:
            return "Buy"
        if s < -0.2:
            return "Sell"
        return "Hold"

    final_decision = score.apply(final_from_score)

    # ---- Build compact 1-row summary from the last row ----
    last = df.index[-1]
    out = {
        "last_price": float(df.loc[last, close_col]),
        "roll_mean": float(roll_mean.loc[last]),
        "roll_std": float(roll_std.loc[last]),
        "z": float(z.loc[last]) if pd.notna(z.loc[last]) else float("nan"),
        "z_signal": str(z_signal.loc[last]),
        "ema_fast": float(ema_fast.loc[last]),
        "ema_slow": float(ema_slow.loc[last]),
        "adx/NA": adx_col,
        "trend_signal": str(trend_signal.loc[last]),
        "weights": f"{args.w_z}:{args.w_trend}",
        "score": float(score.loc[last]),
        "final_decision": str(final_decision.loc[last]),
    }

    # Print as a tiny table
    print(pd.DataFrame([out]))

if __name__ == "__main__":
    main()
