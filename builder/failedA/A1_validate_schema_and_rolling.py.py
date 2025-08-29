import sys, csv, pathlib, statistics as st
from helios.layer1.ingest import load_prices
p = pathlib.Path("data/data_probe.csv")
df = load_prices(str(p))
assert {"price","mean","std","z"}.issubset(df.columns)
# basic sanity: rolling mean near last 20 median
w = min(20, len(df))
tail = df.tail(w)
m = float(tail["mean"].iloc[-1])
med = float(tail["price"].median())
assert abs(m - med)/max(1.0, med) < 0.05
print("OK: csv+rolling sanity; mean≈median within 5%")
