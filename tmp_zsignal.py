from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

@dataclass
class ZScoreResult:
    price: float
    mean: float
    std: float
    z: float
    decision: str

class ZScoreSignal:
    def __init__(self, window: int, z_thr: float) -> None:
        if window < 2: raise ValueError("window must be >= 2")
        self.window = int(window)
        self.z_thr = float(z_thr)

    def compute(self, series: pd.Series) -> ZScoreResult:
        s = series.astype(float)
        rm = s.rolling(window=self.window, min_periods=self.window).mean()
        rs = s.rolling(window=self.window, min_periods=self.window).std(ddof=0)
        last_price = float(s.iloc[-1])
        last_mean  = float(rm.iloc[-1]) if pd.notna(rm.iloc[-1]) else last_price
        last_std   = float(rs.iloc[-1]) if pd.notna(rs.iloc[-1]) else 0.0
        z = (last_price - last_mean) / last_std if last_std > 0 else 0.0
        if last_std == 0:
            decision = "FLAT"
        elif last_price < (last_mean - self.z_thr*last_std):
            decision = "LONG"
        elif last_price > (last_mean + self.z_thr*last_std):
            decision = "SHORT"
        else:
            decision = "FLAT"
        return ZScoreResult(last_price,last_mean,last_std,z,decision)
