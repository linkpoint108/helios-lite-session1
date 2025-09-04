import pathlib, json, csv
REP=pathlib.Path("reports"); LOGS=pathlib.Path("logs"); DOCS=pathlib.Path("docs")
metrics = {}
m = REP/"backtest_metrics.json"
if m.exists():
    metrics = json.loads(m.read_text(encoding="utf-8"))
actions = []
p = LOGS/"decisions.csv"
if p.exists():
    rows = list(csv.DictReader(p.open("r",encoding="utf-8",errors="ignore")))
    actions = [r.get("action","") for r in rows]
html = f"""<!doctype html><html><head><meta charset='utf-8'><title>Helios-Lite Dashboard</title>
<style>body{{font-family:Segoe UI,Arial;margin:2rem}} pre{{background:#f5f5f5;padding:1rem}}</style></head>
<body><h1>Helios-Lite Dashboard</h1>
<h2>Backtest Metrics</h2><pre>{json.dumps(metrics, indent=2)}</pre>
<h2>Action Distribution</h2><pre>{ {a:actions.count(a) for a in set(actions)} }</pre>
<p>Artifacts in /reports and /logs.</p></body></html>"""
path = DOCS/"dashboard.html"
path.write_text(html, encoding="utf-8")
print("docs/dashboard.html written")
