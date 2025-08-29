import pandas as pd
from helios.layer1.ingest import load_prices
df = load_prices("data/data_probe.csv")
df["ema9"] = df["price"].ewm(span=9, adjust=False).mean()
df["ema21"] = df["price"].ewm(span=21, adjust=False).mean()
delta = df["price"].diff()
up = (delta.clip(lower=0)).ewm(alpha=1/14, adjust=False).mean()
down = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
rs = up / (down.replace(0, 1e-9))
df["rsi14"] = 100 - (100/(1+rs))
df.tail(1).to_csv("reports/features_tail.csv", index=False)
print("features_tail.csv written")
