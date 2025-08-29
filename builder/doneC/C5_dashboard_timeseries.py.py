import csv, pathlib
LOGS=pathlib.Path("logs"); REP=pathlib.Path("reports"); REP.mkdir(exist_ok=True)
dec = LOGS/"decisions.csv"; eq = LOGS/"equity_v2.csv"; out = REP/"dashboard_timeseries.csv"
rows_dec = list(csv.DictReader(dec.open("r",encoding="utf-8",errors="ignore"))) if dec.exists() else []
rows_eq  = list(csv.DictReader(eq.open("r",encoding="utf-8",errors="ignore")))  if eq.exists()  else []
by_ts_eq = {r["ts_utc"]: r for r in rows_eq if "ts_utc" in r}
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["ts_utc","action","confidence","z","equity"])
    for r in rows_dec:
        ts = r.get("ts_utc","")
        e = by_ts_eq.get(ts, {})
        w.writerow([ts, r.get("action",""), r.get("confidence",""), r.get("z",""), e.get("equity","")])
print("dashboard_timeseries.csv written")
