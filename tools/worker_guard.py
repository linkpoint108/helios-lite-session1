# -*- coding: utf-8 -*-
import os, subprocess, sys

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
PYW  = os.path.join(PROJ, ".venv-agent", "Scripts", "pythonw.exe")
LAUNCHER = os.path.join(PROJ, "tools", "worker_launcher.py")

def running_for(group):
    import psutil  # optional; fallback to wmic if missing
    try:
        for p in psutil.process_iter(["name","cmdline"]):
            try:
                if p.info["name"] and "python" in p.info["name"].lower():
                    cmd = " ".join(p.info.get("cmdline") or [])
                    if "plain_queue_worker.py" in cmd and f" {group}" in cmd:
                        return True
            except Exception: pass
        return False
    except Exception:
        # fallback heuristic using wmic via powershell
        return False

def start_group(g):
    CREATE_NO_WINDOW = 0x08000000
    subprocess.Popen([PYW, LAUNCHER, g], cwd=PROJ, creationflags=CREATE_NO_WINDOW)

def main():
    restarted = []
    for g in ("A","B","C"):
        if not running_for(g):
            start_group(g)
            restarted.append(g)
    if restarted:
        print("restarted:", ",".join(restarted))
    else:
        print("all ok")
    return 0

if __name__ == "__main__":
    sys.exit(main())
