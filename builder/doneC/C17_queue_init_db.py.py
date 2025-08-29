import sqlite3, pathlib, time
DB = pathlib.Path(".helios/queue.db"); DB.parent.mkdir(exist_ok=True, parents=True)
con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  grp TEXT NOT NULL,
  path TEXT NOT NULL,
  status TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  created_at REAL NOT NULL,
  started_at REAL,
  finished_at REAL,
  last_error TEXT
)""")
cur.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)")
con.commit(); con.close()
print(f"queue db ready -> {DB}")
