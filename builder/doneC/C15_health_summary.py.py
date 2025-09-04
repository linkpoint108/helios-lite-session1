import pathlib, os, csv, time
ROOT=pathlib.Path("."); LOGS=ROOT/"logs"; REP=ROOT/"reports"
LOGS.mkdir(exist_ok=True); REP.mkdir(exist_ok=True)
def age_min(p): 
    return (time.time() - p.stat().st_mtime)/60 if p.exists() else 1e9
dec = LOGS/"decisions.csv"
pipe= LOGS/"pipeline_run.log"
watch=LOGS/"watcher.log"
fails = list((ROOT/"builder").rglob("*.err.txt"))
txt = []
txt.append(f"decisions.csv age_min={age_min(dec):.2f}")
txt.append(f"pipeline_run.log age_min={age_min(pipe):.2f}")
txt.append(f"watcher.log age_min={age_min(watch):.2f}")
txt.append(f"failed_tasks={len(fails)}")
(REP/"health_summary.txt").write_text("\n".join(txt), encoding="utf-8")
print("health_summary.txt written")
