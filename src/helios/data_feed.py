from __future__ import annotations
from pathlib import Path
import pandas as pd

def load_prices(csv_path: Path) -> pd.Series:
    df = pd.read_csv(csv_path)
    for c in ("close","price","last_price","Last Price"):
        if c in df.columns:
            return df[c].astype(float)
    # fallback: last numeric column
    for c in reversed(df.columns.tolist()):
        if pd.api.types.is_numeric_dtype(df[c]):
            return df[c].astype(float)
    raise ValueError("No numeric price column found in input CSV")
