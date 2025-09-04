import csv, pathlib
rows=list(csv.DictReader(pathlib.Path("logs/decisions.csv").open("r",encoding="utf-8",errors="ignore"))) if pathlib.Path("logs/decisions.csv").exists() else []
tail=rows[-50:]
low=[r for r in tail if r.get("action") in ("LONG","SHORT") and float(r.get("confidence","0"))<0.12]
pathlib.Path("reports/low_conf_audit.txt").write_text("\n".join(str(r) for r in low) if low else "none", encoding="utf-8")
print("low_conf_audit.txt written")
