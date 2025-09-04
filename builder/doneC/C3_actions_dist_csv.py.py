import csv, pathlib, collections
LOGS=pathlib.Path("logs"); REP=pathlib.Path("reports"); REP.mkdir(exist_ok=True)
p=LOGS/"decisions.csv"
rows=list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore"))) if p.exists() else []
cnt=collections.Counter((r.get("action","") or "").upper() for r in rows)
with (REP/"actions_dist.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["action","count"]); w.writerows(sorted(cnt.items()))
print("reports/actions_dist.csv written")
