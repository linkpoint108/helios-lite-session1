import csv, pathlib
LOGS=pathlib.Path("logs"); DOCS=pathlib.Path("docs"); DOCS.mkdir(exist_ok=True)
dec = LOGS/"decisions.csv"
rows = list(csv.DictReader(dec.open("r",encoding="utf-8",errors="ignore"))) if dec.exists() else []
last = rows[-1] if rows else {}
md = DOCS/"SUMMARY.md"
md.write_text("# Helios-Lite Summary\n\nLast Decision:\n\n```\n"+str(last)+"\n```\n", encoding="utf-8")
print("docs/SUMMARY.md written")
