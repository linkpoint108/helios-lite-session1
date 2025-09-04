from __future__ import annotations
from pathlib import Path
from typing import Sequence
import pandas as pd

def load_prices(path: str | Path, prefer: Sequence[str] = ("price","close")) -> pd.Series:
    """Load a CSV and return a float Series of prices.
    Prefers columns in `prefer`, else falls back to last numeric column.
    Raises FileNotFoundError / ValueError on issues."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"CSV not found: {p}")
    df = pd.read_csv(p)
    for c in prefer:
        if c in df.columns:
            return pd.to_numeric(df[c], errors="coerce").astype(float).dropna()
    for c in reversed(df.columns.tolist()):
        if pd.api.types.is_numeric_dtype(df[c]):
            return pd.to_numeric(df[c], errors="coerce").astype(float).dropna()
    raise ValueError("No numeric price column found")

if __name__ == "__main__":
    try:
        s = load_prices("data_probe.csv")
        print("loaded", len(s), "prices. last=", float(s.iloc[-1]))
    except Exception as e:
        print("demo:", e)
