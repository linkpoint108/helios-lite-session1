# -*- coding: utf-8 -*-
import os, sys, subprocess
from datetime import datetime

PROJ  = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
PY    = os.path.join(PROJ, ".venv-agent", "Scripts", "python.exe")
TARGET= os.path.join(PROJ, "tools", "plain_queue_worker.py")
LOGD  = os.path.join(PROJ, "logs", "runlogs")
os.makedirs(LOGD, exist_ok=True)

WORKER = sys.argv[1] if len(sys.argv) > 1 else "A"
ts = datetime.now().strftime("%Y%m%dT%H%M%S")
log = os.path.join(LOGD, "worker_{0}_{1}.log".format(WORKER, ts))

CREATE_NO_WINDOW = 0x08000000
cmd = [PY, TARGET, WORKER]
with open(log, "w", encoding="utf-8", errors="ignore") as f:
    f.write("[spawn] {0}\n".format(" ".join(cmd)))
    subprocess.Popen(cmd, cwd=PROJ, stdout=f, stderr=f, creationflags=CREATE_NO_WINDOW)
