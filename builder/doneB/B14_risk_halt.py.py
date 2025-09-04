import csv, pathlib
from helios.utils.io_utils import write_text_atomic
E = pathlib.Path("logs/equity_v3.csv")
rows=list(csv.DictReader(E.open("r",encoding="utf-8",errors="ignore"))) if E.exists() else []
eq=[float(r["equity"]) for r in rows] if rows else []
halt="OK"
if eq:
    peak=max(eq); cur=eq[-1]; mdd=(peak-cur)/peak if peak>0 else 0
    if mdd>0.15:  # 15% toy threshold
        halt="HALT"
write_text_atomic("logs/risk_state.txt", f"state={halt}\n")
if halt=="HALT":
    write_text_atomic("logs/risk_halt.flag","1")
print(f"risk_state={halt}")
