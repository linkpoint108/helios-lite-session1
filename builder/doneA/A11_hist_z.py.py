import csv, pathlib, statistics as st
p = pathlib.Path("logs/decisions.csv")
rows=list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore"))) if p.exists() else []
zs=[float(r.get("z","0") or 0) for r in rows]
hist=[0]*8
for z in zs:
    b=min(7, int(abs(z)//0.5))
    hist[b]+=1
out=pathlib.Path("reports/z_hist.txt")
out.write_text("bins(|z| in 0.5s):\n"+"\n".join(f"{i*0.5:.1f}-{(i+1)*0.5:.1f}: {c}" for i,c in enumerate(hist)), encoding="utf-8")
print("z_hist.txt written")
