import os, json, subprocess, time, msvcrt, io
from datetime import datetime, timezone

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
LOGD = os.path.join(PROJ, "logs", "runlogs")
os.makedirs(LOGD, exist_ok=True)

def logpath(prefix):
    ts = datetime.now().strftime("%Y%m%dT%H%M%S")
    return os.path.join(LOGD, f"{prefix}_{ts}.log")

def acquire_lock(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fh = open(path, "a+")
    try:
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        return fh
    except OSError:
        fh.close()
        return None

def heartbeat():
    hb = os.path.join(PROJ, "reports", "heartbeat.json")
    os.makedirs(os.path.dirname(hb), exist_ok=True)
    try:
        last = subprocess.run(
            ["git","log","-1","--pretty=format:%h %cI %s"], cwd=PROJ,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True
        )
        lc = last.stdout.strip() or "none"
    except Exception:
        lc = "none"
    data = {
        "ts_local": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "ts_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"),
        "last_commit": lc
    }
    with open(hb, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def main():
    lock = acquire_lock(os.path.join(PROJ, ".locks", "pipeline.lock"))
    if lock is None:
        return 0

    plog = logpath("pipeline")
    with io.open(plog, "w", encoding="utf-8") as lf:
        code = subprocess.call(
            [os.path.join(PROJ, ".venv-agent311", "Scripts", "pythonw.exe"), "-m", "helios.pipeline"],
            cwd=PROJ, stdout=lf, stderr=lf
        )

    if code == 0:
        rows = 0
        dec = os.path.join(PROJ, "logs", "decisions.csv")
        if os.path.exists(dec):
            try:
                with open(dec, "r", encoding="utf-8", errors="ignore") as f:
                    rows = max(0, sum(1 for _ in f) - 1)
            except Exception:
                rows = 0

        try:
            subprocess.run(["git","add","-A"], cwd=PROJ,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            msg = f"pipeline OK (rows: {rows}) :: {datetime.now().isoformat()}"
            subprocess.run(["git","commit","-m", msg], cwd=PROJ,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass

        heartbeat()
        return 0
    else:
        alerts = os.path.join(PROJ, "reports", "alerts")
        os.makedirs(alerts, exist_ok=True)
        with open(os.path.join(alerts, f"FAIL_{int(time.time())}.txt"), "w", encoding="utf-8") as f:
            f.write(f"pipeline failed with code {code}")
        return code

if __name__ == "__main__":
    raise SystemExit(main())
