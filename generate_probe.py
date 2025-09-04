import csv, math, random
from datetime import datetime, timedelta, timezone

out = r"data\data_probe.csv"
N = 120
base = 111432.5
ts0 = datetime.now(timezone.utc) - timedelta(minutes=N)

with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ts_utc","price"])
    price = base
    for i in range(N):
        ts = ts0 + timedelta(minutes=i)
        # gentle random walk with tiny sine to keep it lively
        price += random.uniform(-35, 35) + 10*math.sin(i/12)
        w.writerow([ts.isoformat(), round(price, 2)])

print(f"Wrote {N} rows -> {out}")
