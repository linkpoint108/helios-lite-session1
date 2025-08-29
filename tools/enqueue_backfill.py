import os, sqlite3, time, glob
PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")
now  = time.time()
pairs = []
for letter in ("A","B","C"):
    done = os.path.join(PROJ, f"builder\\done{letter}")
    for p in sorted(glob.glob(os.path.join(done, "*.py.py")))[:1]:
        name = os.path.basename(p).replace(".py.py", ".py")
        pairs.append((letter, fr"builder\inbox{letter}\{name}"))
con = sqlite3.connect(DB); cur = con.cursor()
cur.executemany("""INSERT INTO tasks (grp, path, status, attempts, created_at, started_at, finished_at, last_error)
                  VALUES (?, ?, 'queued', 0, ?, NULL, NULL, NULL)""", [(g,p,now) for g,p in pairs])
con.commit(); print("backfill enqueued:", len(pairs))
