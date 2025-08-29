from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal
import csv, pathlib, statistics as st
import pandas as pd
df = load_prices("data/data_probe.csv")
zs = [x/10 for x in range(5,31)]  # 0.5..3.0 step 0.1
rows=[]
for z in zs:
    s=zscore_signal(df, z)
    # proxy: higher |z| -> fewer trades but higher conf; toy objective: (abs(z_now)/z)
    znow=abs(float(df["z"].iloc[-1]))
    score = (znow / max(0.1, z))
    rows.append({"z":z,"action":s.action,"z_now":round(znow,3),"score":round(float(score),4)})
out=pathlib.Path("reports/z_optimizer.csv")
with out.open("w",newline="",encoding="utf-8") as f:
    w=csv.DictWriter(f, fieldnames=["z","action","z_now","score"]); w.writeheader(); w.writerows(sorted(rows,key=lambda r:-r["score"]))
print("z_optimizer.csv written")
