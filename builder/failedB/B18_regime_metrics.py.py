import csv, pathlib, statistics as st, json
from helios.layer1.ingest import load_prices
p_dec=pathlib.Path("logs/decisions.csv")
rows=list(csv.DictReader(p_dec.open("r",encoding="utf-8",errors="ignore"))) if p_dec.exists() else []
prices=[float(r.get("price","0") or 0) for r in rows] if rows else []
rets=[(prices[i]-prices[i-1])/max(1.0,prices[i-1]) for i in range(1,len(prices))]
if not rets:
    pathlib.Path("reports/regime_metrics.json").write_text("{}", encoding="utf-8"); print("no data"); raise SystemExit(0)
vals=sorted(abs(x) for x in rets)
q1=vals[int(0.33*(len(vals)-1))]; q2=vals[int(0.66*(len(vals)-1))]
def bucket(v):
    a=abs(v)
    return "low" if a<=q1 else ("mid" if a<=q2 else "high")
bmap={"low":[],"mid":[],"high":[]}
for r,ret in zip(rows[1:],rets):
    b=bucket(ret); bmap[b].append(r)
out={}
for k,v in bmap.items():
    conf=[float(x.get("confidence","0") or 0) for x in v if x.get("confidence")]
    z=[float(x.get("z","0") or 0) for x in v if x.get("z")]
    out[k]={"n":len(v),"mean_conf":(st.mean(conf) if conf else 0.0),"mean_abs_z":(st.mean([abs(x) for x in z]) if z else 0.0)}
pathlib.Path("reports/regime_metrics.json").write_text(json.dumps(out,indent=2), encoding="utf-8")
print("regime_metrics.json written")
