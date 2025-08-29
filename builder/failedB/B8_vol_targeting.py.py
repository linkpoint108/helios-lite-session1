import pandas as pd, pathlib, math
from helios.layer1.ingest import load_prices
df = load_prices("data/data_probe.csv")
ret = df["price"].pct_change().dropna()
vol = ret.rolling(20).std().iloc[-1] if len(ret)>20 else ret.std()
target_vol = 0.02  # daily 2% target (toy)
size = 0.0 if pd.isna(vol) or vol==0 else min(0.02, target_vol / float(vol))
path = pathlib.Path("reports/vol_target.txt")
path.write_text(f"realized_vol={vol}\nsize={size}\n", encoding="utf-8")
print("vol_target.txt written")
