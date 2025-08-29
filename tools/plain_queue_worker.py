# -*- coding: utf-8 -*-
import os, time, sqlite3, subprocess, sys

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")
PY   = os.path.join(PROJ, ".venv-agent", "Scripts", "python.exe")
GROUP = (sys.argv[1] if len(sys.argv) > 1 else "A").upper()

LOGD = os.path.join(PROJ, "logs", "runlogs")
if not os.path.isdir(LOGD):
    os.makedirs(LOGD, exist_ok=True)
logf = os.path.join(LOGD, "worker_plain_{0}_{1}.log".format(GROUP, int(time.time())))

def log(msg):
    with open(logf, "a", encoding="utf-8", errors="ignore") as f:
        f.write(str(msg).rstrip() + "\n")

def connect_db():
    con = sqlite3.connect(DB, timeout=5)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    return con

def resolve_script(script_rel):
    rel = script_rel.replace("/", "\\")
    base = rel
    candidates = [base]
    root, ext = os.path.splitext(base)
    if ext.lower() != ".py":
        candidates.append(root + ".py")
    if not base.endswith(".py.py"):
        candidates.append(base + ".py")
        candidates.append(root + ".py.py")
    for letter in ("A","B","C"):
        inbox = f"builder\\inbox{letter}\\"
        done  = f"builder\\done{letter}\\"
        if base.startswith(inbox):
            stem = base[len(inbox):]
            stem_root, _ = os.path.splitext(stem)
            candidates.append(done + stem_root + ".py.py")
            candidates.append(done + stem)
    for c in candidates:
        full = os.path.normpath(os.path.join(PROJ, c))
        if os.path.isfile(full):
            return full
    return None

def claim_one(con):
    while True:
        cur = con.cursor()
        cur.execute("SELECT id, path, attempts FROM tasks WHERE status='queued' AND grp=? ORDER BY created_at LIMIT 1", (GROUP,))
        row = cur.fetchone()
        if not row:
            return None
        tid, tpath, attempts = row
        now = time.time()
        cur.execute("UPDATE tasks SET status='in_progress', started_at=?, attempts=attempts+1 WHERE id=? AND status='queued'", (now, tid))
        if cur.rowcount == 1:
            con.commit()
            return (tid, tpath, attempts + 1)
        con.rollback()

def run_task(script_rel):
    resolved = resolve_script(script_rel)
    if not resolved:
        return (127, "script not found after resolution: {0}".format(script_rel))
    task_log = os.path.join(LOGD, "task_{0}_{1}_{2}.log".format(GROUP, os.path.basename(resolved), int(time.time())))
    CREATE_NO_WINDOW = 0x08000000
    try:
        with open(task_log, "w", encoding="utf-8", errors="ignore") as f:
            env = os.environ.copy()
            env["HELIOS_PROJ"] = PROJ
            f.write("[resolved] {0} -> {1}\n".format(script_rel, resolved))
            p = subprocess.Popen([PY, resolved], cwd=PROJ, stdout=f, stderr=f, env=env, creationflags=CREATE_NO_WINDOW)
            rc = p.wait()
        return (rc, task_log)
    except Exception as e:
        return (1, "launch error: {0}".format(e))

def complete(con, tid, rc, info):
    now = time.time()
    cur = con.cursor()
    cur.execute("SELECT attempts FROM tasks WHERE id=?", (tid,))
    row = cur.fetchone()
    attempts = (row[0] if row else 1)
    if rc == 0:
        cur.execute("UPDATE tasks SET status='done', finished_at=?, last_error=NULL WHERE id=?", (now, tid))
    else:
        # retry up to 2 times => attempts 1..2 will requeue; attempt>=3 fails
        new_status = 'queued' if attempts < 3 else 'failed'
        cur.execute("UPDATE tasks SET status=?, finished_at=?, last_error=? WHERE id=?", (new_status, now, str(info)[:1000], tid))
        if new_status == 'queued':
            log("[retry] id={0} attempts={1} requeued".format(tid, attempts))
    con.commit()

def main():
    log("[start] plain worker {0} DB={1}".format(GROUP, DB))
    try:
        con = connect_db(); con.close()
        log("[preflight] DB OK")
    except Exception as e:
        log("[preflight] DB FAIL: {0}".format(e))
        return 1
    while True:
        con = connect_db()
        job = claim_one(con)
        con.close()
        if not job:
            time.sleep(3)
            continue
        tid, script_rel, attempts = job
        log("[claim] id={0} path={1} attempts={2}".format(tid, script_rel, attempts))
        rc, info = run_task(script_rel)
        log("[done]  id={0} rc={1} info={2}".format(tid, rc, info))
        con = connect_db()
        complete(con, tid, rc, info)
        con.close()

if __name__ == "__main__":
    raise SystemExit(main())
