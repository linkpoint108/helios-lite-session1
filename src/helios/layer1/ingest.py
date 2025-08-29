import os
import pathlib
import pandas as pd

DEFAULT_FILE = os.environ.get("HELIOS_INPUT", "data\\data_probe.csv")

def load_prices(path: str | None = None) -> pd.DataFrame:
    """Load CSV with at least a 'price' column; add rolling mean/std/z."""
    path = path or DEFAULT_FILE
    p = pathlib.Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Layer1: missing input CSV: {p}")
    df = pd.read_csv(p)
    if "price" not in df.columns:
        raise ValueError("Layer1: CSV must contain a 'price' column")
    if "ts_utc" not in df.columns:
        # tolerate missing ts_utc by synthesizing index-based timestamps
        df["ts_utc"] = pd.RangeIndex(len(df), name="i").astype(str)
    window = int(os.environ.get("HELIOS_WINDOW", "20"))
    if len(df) < window:
        window = max(5, min(len(df), window))
    df["mean"] = df["price"].rolling(window=window, min_periods=max(5, window//2)).mean()
    df["std"]  = df["price"].rolling(window=window, min_periods=max(5, window//2)).std(ddof=0)
    df["z"] = (df["price"] - df["mean"]) / df["std"].replace(0, pd.NA)
    return df.dropna(subset=["mean","std","z"]).reset_index(drop=True)
