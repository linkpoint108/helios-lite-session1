import csv, pathlib, statistics as st
LOGS = pathlib.Path("logs")
fills = LOGS/"fills.csv"; eq = LOGS/"equity.csv"
pnl = []
if fills.exists():
    r=list(csv.DictReader(fills.open("r",encoding="utf-8",errors="ignore")))
    pnl=[float(x.get("pnl","0") or 0) for x in r if x.get("pnl")]
out = pathlib.Path("reports/pnl_summary.txt")
txt = f"fills={len(pnl)} "
if pnl:
    txt+=f"pnl_sum={sum(pnl):.2f} pnl_mean={st.mean(pnl):.2f}"
else:
    txt+="(no pnl yet)"
out.write_text(txt,encoding="utf-8")
print("pnl_summary.txt written")
