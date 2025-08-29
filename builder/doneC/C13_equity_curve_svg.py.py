import csv, pathlib
DOCS=pathlib.Path("docs"); DOCS.mkdir(exist_ok=True)
E4=pathlib.Path("logs/equity_v4.csv")
E3=pathlib.Path("logs/equity_v3.csv")
src = E4 if E4.exists() else E3
rows=list(csv.DictReader(src.open("r",encoding="utf-8",errors="ignore"))) if src and src.exists() else []
eq=[float(r["equity"]) for r in rows] if rows else []
W,H=800,300
if not eq:
    (DOCS/"equity_curve.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg' width='800' height='300'><text x='20' y='150'>No equity data</text></svg>", encoding="utf-8")
else:
    mn, mx = min(eq), max(eq)
    rng = (mx-mn) or 1.0
    pts=[]
    for i,y in enumerate(eq):
        x = int(i * (W-40)/(max(1,len(eq)-1)) + 20)
        yy= int((1 - (y-mn)/rng)*(H-40) + 20)
        pts.append(f"{x},{yy}")
    svg = f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}'>" \
          f"<rect width='100%' height='100%' fill='#ffffff'/>" \
          f"<polyline fill='none' stroke='#1f77b4' stroke-width='2' points='{' '.join(pts)}'/>" \
          f"</svg>"
    (DOCS/'equity_curve.svg').write_text(svg, encoding='utf-8')
print("docs/equity_curve.svg written")
