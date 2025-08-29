import os, sqlite3
PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")
con = sqlite3.connect(DB)
cur = con.cursor()
cur.execute("""UPDATE tasks
  SET status='queued',
      attempts=0,
      started_at=NULL,
      finished_at=NULL,
      last_error=NULL
  WHERE status='failed'""")
con.commit()
print("requeued:", cur.rowcount)
