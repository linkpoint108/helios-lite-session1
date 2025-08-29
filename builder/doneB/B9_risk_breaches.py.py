import csv, pathlib
p = pathlib.Path("logs/decisions.csv")
rows = list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore"))) if p.exists() else []
thr = 0.15
breach = [r for r in rows if r.get("action") in ("LONG","SHORT") and float(r.get("confidence","0")) < thr]
path = pathlib.Path("reports/risk_breaches.txt")
path.write_text("\n".join(str(b) for b in breach) if breach else "none", encoding="utf-8")
print("risk_breaches.txt written")
