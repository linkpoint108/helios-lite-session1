from __future__ import annotations
import pandas as pd

def has_ts(df: pd.DataFrame) -> bool:
    return any(c in df.columns for c in ("ts","timestamp","time","datetime"))

def ensure_numeric(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce").astype(float)

def find_price_column(df: pd.DataFrame) -> str:
    for c in ("price","close","last_price","Last Price"):
        if c in df.columns: return c
    for c in reversed(df.columns.tolist()):
        if pd.api.types.is_numeric_dtype(df[c]): return c
    raise ValueError("No numeric price-like column found")
