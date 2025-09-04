from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

@dataclass
class L2Result:
    price: float
    mean: float
    std: float
    z: float
    decision: str

def compute_zscore_signal(series: pd.Series, window: int, z_thr: float) -> L2Result:
    s = series.astype(float)
    rm = s.rolling(window=window, min_periods=window).mean()
    rs = s.rolling(window=window, min_periods=window).std(ddof=0)
    last_price = float(s.iloc[-1])
    last_mean  = float(rm.iloc[-1])
    last_std   = float(rs.iloc[-1]) if pd.notna(rs.iloc[-1]) else 0.0
    z = (last_price - last_mean) / last_std if last_std > 0 else 0.0
    if last_std == 0 or not pd.notna(last_mean):
        decision = "FLAT"
    elif last_price < (last_mean - z_thr*last_std):
        decision = "LONG"
    elif last_price > (last_mean + z_thr*last_std):
        decision = "SHORT"
    else:
        decision = "FLAT"
    return L2Result(last_price,last_mean,last_std,z,decision)
