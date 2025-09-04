import csv, pathlib
LOGS = pathlib.Path("logs"); DOCS = pathlib.Path("docs"); DOCS.mkdir(exist_ok=True)
dec = LOGS/"decisions.csv"; md = DOCS/"LATEST_DECISION.md"
rows = list(csv.DictReader(dec.open("r",encoding="utf-8",errors="ignore"))) if dec.exists() else []
last = rows[-1] if rows else {}
tmp = md.with_suffix(".tmp")
tmp.write_text("# Latest Decision\n\n```\n"+str(last)+"\n```\n", encoding="utf-8"); tmp.replace(md)
print("Docs: LATEST_DECISION.md updated")
