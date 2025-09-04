import os, sqlite3, time
PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")
now  = time.time()
rows = [
  ("A", r"builder\inboxA\A14_data_csv_to_parquet.py"),
  ("B", r"builder\inboxB\B23_logs_csv_to_parquet.py"),
]
con = sqlite3.connect(DB)
cur = con.cursor()
cur.executemany("""INSERT INTO tasks (grp, path, status, attempts, created_at, started_at, finished_at, last_error)
                  VALUES (?, ?, 'queued', 0, ?, NULL, NULL, NULL)""",
                [(g,p,now) for g,p in rows])
con.commit()
print("enqueued:", cur.rowcount)
