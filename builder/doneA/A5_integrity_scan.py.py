import pathlib
p = pathlib.Path("data/data_probe.csv")
txt = p.read_text(encoding="utf-8", errors="ignore")
assert txt.count("\n") > 50, "Too few rows"
print("OK: CSV basic integrity (>50 lines)")
