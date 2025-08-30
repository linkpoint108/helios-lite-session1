import os, time, json, sqlite3
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]
DB   = PROJ/".helios"/"queue.db"
INBOXES = {"A": PROJ/"builder"/"inboxA",
           "B": PROJ/"builder"/"inboxB",
           "C": PROJ/"builder"/"inboxC"}

def ensure_db():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      grp TEXT, path TEXT UNIQUE,
      status TEXT, attempts INTEGER,
      created_at REAL, started_at REAL, finished_at REAL,
      last_error TEXT
    )""")
    con.commit()
    return con

def main():
    con = ensure_db()
    cur = con.cursor()
    cur.execute("SELECT path FROM tasks")
    existing = {r[0] for r in cur.fetchall()}
    now = time.time()
    inserted = []
    for grp, folder in INBOXES.items():
        if not folder.exists(): continue
        for p in sorted(folder.glob("*.py")):
            rel = str(p.relative_to(PROJ)).replace("/", "\\")
            if rel in existing: continue
            cur.execute("""INSERT OR IGNORE INTO tasks
                (grp,path,status,attempts,created_at,started_at,finished_at,last_error)
                VALUES (?,?,?,?,?,?,?,?)""",
                (grp, rel, "queued", 0, now, None, None, None))
            if cur.rowcount: inserted.append({"grp": grp, "path": rel})
    con.commit()
    print(json.dumps({"db": str(DB), "n_inserted": len(inserted), "inserted": inserted[:20]}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
