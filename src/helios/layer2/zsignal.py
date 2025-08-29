from dataclasses import dataclass

@dataclass
class SignalOut:
    action: str
    price: float
    mean: float
    std: float
    z: float
    reason: str

def zscore_signal(df, z_thresh: float = 2.0) -> SignalOut:
    """LONG if price < mean - z*std, SHORT if price > mean + z*std, else FLAT."""
    row = df.iloc[-1]
    price, mean, std, z = float(row["price"]), float(row["mean"]), float(row["std"]), float(row["z"])
    upper = mean + z_thresh * std
    lower = mean - z_thresh * std
    if price > upper:
        action, reason = "SHORT", f"price>{z_thresh}σ above mean"
    elif price < lower:
        action, reason = "LONG", f"price<{z_thresh}σ below mean"
    else:
        action, reason = "FLAT", f"|z|<{z_thresh}"
    return SignalOut(action, price, mean, std, z, reason)
