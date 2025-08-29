import pathlib, os
LOGS=pathlib.Path("logs"); LOGS.mkdir(exist_ok=True)
patterns=["pipeline_run.*.bad","*.err.txt","*.tmp"]
keep=5
for pat in patterns:
    files=sorted(LOGS.glob(pat), key=lambda p: p.stat().st_mtime, reverse=True)
    for f in files[keep:]:
        try: f.unlink()
        except Exception: pass
print("Log cleanup done")
