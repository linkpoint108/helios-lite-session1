import math, pathlib, csv
WINP=0.55; RR=1.2  # placeholders
kelly = max(0.0, WINP - (1-WINP)/RR)
f = min(0.02, kelly)  # cap at 2%
path = pathlib.Path("reports/kelly_sizing.txt")
path.write_text(f"winp={WINP} rr={RR} kelly={kelly:.4f} size_cap={f:.4f}", encoding="utf-8")
print("kelly_sizing.txt written")
