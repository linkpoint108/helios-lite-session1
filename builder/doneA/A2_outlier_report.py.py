import csv, pathlib, math
from datetime import datetime, timezone
IN = pathlib.Path("data/data_probe.csv")
OUT = pathlib.Path("reports/outlier_report.txt")
rows = list(csv.DictReader(IN.open("r",encoding="utf-8")))
prices = [float(r["price"]) for r in rows]
mu = sum(prices)/len(prices)
var = sum((x-mu)**2 for x in prices)/len(prices)
sd = var**0.5
bad = [(i,p) for i,p in enumerate(prices) if abs(p-mu) > 3*sd]
txt = f"mean={mu:.2f} sd={sd:.2f} outliers>{len(bad)}\n" + "\n".join(f"{i},{p:.2f}" for i,p in bad[:50])
tmp = OUT.with_suffix(".tmp"); tmp.write_text(txt,encoding="utf-8"); tmp.replace(OUT)
print(f"Outlier report -> {OUT}")
