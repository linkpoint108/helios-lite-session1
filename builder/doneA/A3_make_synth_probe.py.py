import csv, pathlib, random, math
from datetime import datetime, timedelta, timezone
OUT = pathlib.Path("data/synth_probe.csv")
if OUT.exists():
    print("synth_probe exists; skip"); raise SystemExit(0)
N=240; ts0 = datetime.now(timezone.utc)-timedelta(minutes=N)
price=111000.0
with OUT.open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["ts_utc","price"])
    for i in range(N):
        price += random.uniform(-40,40) + 10*math.sin(i/20)
        w.writerow([(ts0+timedelta(minutes=i)).isoformat(), round(price,2)])
print(f"Wrote {N} rows -> {OUT}")
