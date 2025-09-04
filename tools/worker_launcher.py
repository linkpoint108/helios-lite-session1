# -*- coding: utf-8 -*-
import os, sys, subprocess, sqlite3
from datetime import datetime

PROJ  = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
PY    = os.path.join(PROJ, ".venv-agent", "Scripts", "python.exe")
TARGET= os.path.join(PROJ, "tools", "sqlite_queue_consumer.py")
LOGD  = os.path.join(PROJ, "logs", "runlogs")
os.makedirs(LOGD, exist_ok=True)

def pick_group():
    try:
        db = os.path.join(PROJ, ".helios", "queue.db")
        con = sqlite3.connect(db); cur = con.cursor()
        cur.execute("SELECT grp, COUNT(*) AS n FROM tasks WHERE status='queued' GROUP BY grp ORDER BY n DESC LIMIT 1")
        row = con.cursor().fetchone() if False else cur.fetchone()
        con.close()
        if row and row[0]: return row[0]
    except Exception:
        pass
    return "A"

WORKER = (sys.argv[1].strip().upper()[:1] if len(sys.argv) > 1 else pick_group())
ts = datetime.now().strftime("%Y%m%dT%H%M%S")
log = os.path.join(LOGD, f"worker_{WORKER}_{ts}.log")

CREATE_NO_WINDOW = 0x08000000
# keep workers alive to process multiple tasks
cmd = [PY, TARGET, WORKER, "--loop"]
with open(log, "w", encoding="utf-8", errors="ignore") as f:
    f.write("[spawn] {0}\n".format(" ".join(cmd)))
    subprocess.Popen(cmd, cwd=PROJ, stdout=f, stderr=f, creationflags=CREATE_NO_WINDOW)
