import csv, pathlib, statistics as st
p = pathlib.Path("logs/decisions.csv")
rows = list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore"))) if p.exists() else []
conf = [float(r.get("confidence","0") or 0) for r in rows if r.get("confidence")]
dist = {}
for r in rows:
    a=(r.get("action","") or "").upper()
    dist[a]=dist.get(a,0)+1
path = pathlib.Path("reports/conf_dist.txt")
txt = f"dist={dist}\n"
if conf:
    txt += f"conf_mean={st.mean(conf):.3f} conf_p95={st.quantiles(conf,n=20)[-1]:.3f}\n"
path.write_text(txt,encoding="utf-8")
print("conf_dist.txt written")
