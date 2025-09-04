import csv, collections, pathlib
rows = []
p = pathlib.Path("logs/decisions.csv")
if p.exists():
    rows = list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore")))
cnt = collections.Counter(r.get("reason","").strip() for r in rows)
path = pathlib.Path("reports/reasons_count.txt")
path.write_text("\n".join(f"{k or '<empty>'}: {v}" for k,v in cnt.items()), encoding="utf-8")
print("reasons_count.txt written")
