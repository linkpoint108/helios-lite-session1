import pathlib, csv, json
DOCS=pathlib.Path("docs"); REP=pathlib.Path("reports"); LOGS=pathlib.Path("logs")
svg = (DOCS/"equity_curve.svg").read_text(encoding="utf-8") if (DOCS/"equity_curve.svg").exists() else "<!-- no chart -->"
opt = REP/"z_optimizer.csv"
top = []
if opt.exists():
    rows=list(csv.DictReader(opt.open("r",encoding="utf-8",errors="ignore")))
    top=rows[:5]
html = ["<!doctype html><html><head><meta charset='utf-8'><title>Helios-Lite Dashboard</title>",
        "<style>body{font-family:Segoe UI,Arial;margin:2rem} table{border-collapse:collapse} td,th{border:1px solid #ddd;padding:6px}</style>",
        "</head><body><h1>Helios-Lite Dashboard</h1>",
        "<h2>Equity Curve</h2>", svg,
        "<h2>Top Z Settings (proxy score)</h2>",
        "<table><tr><th>z</th><th>action</th><th>z_now</th><th>score</th></tr>"]
for r in top:
    html.append(f"<tr><td>{r['z']}</td><td>{r['action']}</td><td>{r['z_now']}</td><td>{r['score']}</td></tr>")
html.append("</table><p>See reports/ and logs/ for more artifacts.</p></body></html>")
(DOCS/"dashboard.html").write_text("\n".join(html), encoding="utf-8")
print("dashboard.html refreshed")
