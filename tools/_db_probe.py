import os, sqlite3
db = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\.helios\queue.db"
print("DB exists:", os.path.exists(db), db)
try:
    con = sqlite3.connect(db, timeout=3)
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("CREATE TABLE IF NOT EXISTS __probe__(id INTEGER)")
    con.close()
    print("OPEN OK")
except Exception as e:
    print("OPEN FAIL:", e)
