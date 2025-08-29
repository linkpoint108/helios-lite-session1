# --- HELIOS_DB_OVERRIDE START ---
# Force queue DB to absolute path if HELIOS_QUEUE_DB is set (or use our known default)
import os as _os
try:
    _DEFAULT_DB = DB  # keep original if present
except NameError:
    _DEFAULT_DB = None
DB = _os.environ.get("HELIOS_QUEUE_DB", _DEFAULT_DB) or r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\.helios\queue.db"
# --- HELIOS_DB_OVERRIDE END ---
import os, sqlite3, time, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
DB   = ROOT / ".helios" / "queue.db"
LOGS = ROOT / "logs"; LOGS.mkdir(exist_ok=True)
FAILED = ROOT / "builder" / "failedA"
DONEA  = ROOT / "builder" / "doneA"
DONEB  = ROOT / "builder" / "doneB"
DONEC  = ROOT / "builder" / "doneC"

def claim(con, grp):
    con.isolation_level = None
    cur = con.cursor()
    cur.execute("BEGIN IMMEDIATE")
    cur.execute("SELECT id, path FROM tasks WHERE status='queued' AND grp=? ORDER BY id LIMIT 1", (grp,))
    row = cur.fetchone()
    if not row:
        cur.execute("COMMIT"); return None
    tid, path = row
    cur.execute("UPDATE tasks SET status='running', started_at=? WHERE id=?", (time.time(), tid))
    cur.execute("COMMIT")
    return tid, path

def complete(con, tid, ok, err=""):
    cur = con.cursor()
    cur.execute("UPDATE tasks SET status=?, finished_at=?, last_error=?, attempts=attempts+1 WHERE id=?",
                ("done" if ok else "failed", time.time(), err[:4000], tid))
    con.commit()

def dst_for(grp):
    return DONEA if grp=="A" else (DONEB if grp=="B" else DONEC)

def main():
    grp = (sys.argv[1] if len(sys.argv)>1 else "A").upper()
    con = sqlite3.connect(DB)
    while True:
        job = claim(con, grp)
        if not job:
            time.sleep(1.0); continue
        tid, path = job
        try:
            # run file in a subprocess (same venv as caller)
            p = subprocess.run([sys.executable, path], capture_output=True, text=True)
            ok = (p.returncode == 0)
            if not ok:
                errf = (ROOT/"builder"/f"failed{grp}"/(pathlib.Path(path).stem + ".err.txt"))
                errf.parent.mkdir(parents=True, exist_ok=True)
                errf.write_text(p.stdout + "\n---ERR---\n" + p.stderr, encoding="utf-8")
            # move to done/failed
            dst = dst_for(grp) if ok else (ROOT/"builder"/f"failed{grp}")
            dst.mkdir(parents=True, exist_ok=True)
            try:
                pathlib.Path(path).rename(dst / pathlib.Path(path).name)
            except Exception:
                pass
            complete(con, tid, ok, p.stderr if not ok else "")
        except Exception as e:
            complete(con, tid, False, repr(e))
        # loop tight

if __name__ == "__main__":
    main()

