# -*- coding: utf-8 -*-
import os, time, pathlib
PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
RUNLOGS = pathlib.Path(PROJ)/"logs"/"runlogs"
KEEP_DAYS = int(os.environ.get("HELIOS_LOG_KEEP_DAYS","10"))
NOW = time.time()
cutoff = NOW - KEEP_DAYS*86400
n=0
if RUNLOGS.exists():
    for p in RUNLOGS.iterdir():
        if p.is_file() and p.stat().st_mtime < cutoff:
            try: p.unlink(); n+=1
            except Exception: pass
print("deleted_old_logs:", n)
