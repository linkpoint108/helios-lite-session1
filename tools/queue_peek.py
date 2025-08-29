import os, sqlite3, json

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")

out = {"db": DB, "schema": {}, "sample": []}
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
cur = con.cursor()

# tables
tabs = [r["name"] for r in cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
out["tables"] = tabs

# schema for tasks
if "tasks" in tabs:
    cols = list(cur.execute("PRAGMA table_info(tasks)"))
    out["schema"]["tasks"] = [{"cid":c[0],"name":c[1],"type":c[2]} for c in cols]
    # try to show a few rows with likely columns
    likely = ["id","task_id","status","state","phase","worker","owner","updated_at","created_at","payload","args","params"]
    names = [c[1] for c in cols]
    projcols = [n for n in likely if n in names]
    rows = cur.execute("SELECT * FROM tasks LIMIT 10").fetchall()
    for r in rows:
        d = {k:r[k] for k in names}
        # shrink payload-ish fields so output stays short
        for k in ("payload","args","params"):
            if k in d and isinstance(d[k], (str,bytes)) and d[k]:
                s = d[k] if isinstance(d[k], str) else d[k].decode("utf-8","ignore")
                d[k] = (s[:120] + "...") if len(s) > 120 else s
        out["sample"].append(d)

print(json.dumps(out, indent=2))
