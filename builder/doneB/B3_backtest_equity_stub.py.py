import csv, pathlib
from datetime import datetime, timezone
LOGS = pathlib.Path("logs")
dec = LOGS / "decisions.csv"
out = LOGS / "equity.csv"
equity = 10000.0
rows = list(csv.DictReader(dec.open("r", encoding="utf-8", errors="ignore"))) if dec.exists() else []
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["ts_utc","equity"])
    for r in rows:
        a = (r.get("action") or "").upper()
        z = float(r.get("z","0") or 0)
        # toy PnL: SHORT/LONG change equity slightly by z; FLAT no change
        if a=="LONG":  equity *= (1.0 + min(0.001, abs(z)/100))
        elif a=="SHORT": equity *= (1.0 + min(0.001, abs(z)/100))
        w.writerow([r.get("ts_utc",""), f"{equity:.2f}"])
print(f"Equity curve -> {out}")
