# -*- coding: utf-8 -*-
import os, time, sqlite3, glob, sys
PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")

LIMIT_PER_GROUP = int(os.environ.get("HELIOS_BACKFILL_LIMIT", "8"))  # tune as you like

def ensure_db():
    con = sqlite3.connect(DB); cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY,
        grp TEXT, path TEXT, status TEXT,
        attempts INTEGER DEFAULT 0,
        created_at REAL, started_at REAL, finished_at REAL,
        last_error TEXT
    )""")
    # helpful indexes
    cur.execute("CREATE INDEX IF NOT EXISTS ix_tasks_status_grp ON tasks(status, grp)")
    cur.execute("CREATE INDEX IF NOT EXISTS ix_tasks_created ON tasks(created_at)")
    con.commit(); con.close()

def main():
    ensure_db()
    con = sqlite3.connect(DB); cur = con.cursor()
    added_total = 0
    for letter in ("A","B","C"):
        done_dir = os.path.join(PROJ, f"builder", f"done{letter}")
        if not os.path.isdir(done_dir): continue
        candidates = sorted(glob.glob(os.path.join(done_dir, "*.py.py")))[:LIMIT_PER_GROUP*3]
        added = 0
        for p in candidates:
            base = os.path.basename(p).replace(".py.py", ".py")
            # enqueue using the canonical inbox path (worker resolver maps it to doneX/.py.py)
            rel_inbox = rf"builder\inbox{letter}\{base}"
            # skip if already queued/in_progress (avoid dup churn)
            cur.execute("SELECT 1 FROM tasks WHERE grp=? AND path=? AND status IN ('queued','in_progress')", (letter, rel_inbox))
            if cur.fetchone(): continue
            # optionally limit per call
            if added >= LIMIT_PER_GROUP: break
            cur.execute("""INSERT INTO tasks (grp, path, status, attempts, created_at, started_at, finished_at, last_error)
                           VALUES (?, ?, 'queued', 0, ?, NULL, NULL, NULL)""",
                        (letter, rel_inbox, time.time()))
            added += 1
        con.commit()
        print(f"[{letter}] enqueued {added}")
        added_total += added
    con.close()
    print("TOTAL enqueued:", added_total)

if __name__ == "__main__":
    sys.exit(main())
