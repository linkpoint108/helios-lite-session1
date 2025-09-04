import csv, pathlib
from datetime import datetime, timezone
p = pathlib.Path("logs/decisions.csv")
rows = list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore"))) if p.exists() else []
gaps=[]
fmt=lambda s: s
prev=None
for r in rows:
    ts=r.get("ts_utc","")
    if prev:
        try:
            dt0=datetime.fromisoformat(prev.replace("Z","+00:00"))
            dt1=datetime.fromisoformat(ts.replace("Z","+00:00"))
            delta=(dt1-dt0).total_seconds()
            if delta>120: gaps.append((prev,ts,delta))
        except Exception: pass
    prev=ts
out=pathlib.Path("reports/data_gaps.txt")
out.write_text("\n".join(f"{a} -> {b} gap={d:.0f}s" for a,b,d in gaps) if gaps else "no large gaps", encoding="utf-8")
print("data_gaps.txt written")
