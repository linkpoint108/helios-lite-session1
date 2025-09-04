import sqlite3, pathlib, time
ROOT=pathlib.Path("."); DB=ROOT/".helios/queue.db"
con = sqlite3.connect(DB); cur = con.cursor()
def enqueue(grp, folder):
    p = ROOT / folder
    p.mkdir(parents=True, exist_ok=True)
    for f in sorted(p.glob("*.py")):
        cur.execute("SELECT COUNT(1) FROM tasks WHERE path=? AND status IN ('queued','running')", (str(f),))
        if cur.fetchone()[0]==0:
            cur.execute("INSERT INTO tasks(grp,path,status,created_at) VALUES (?,?,?,?)",
                        (grp, str(f), "queued", time.time()))
            print(f"+ queued {grp}:{f}")
for grp, folder in (("A","builder/inboxA"),("B","builder/inboxB"),("C","builder/inboxC")):
    enqueue(grp, folder)
con.commit(); con.close()
