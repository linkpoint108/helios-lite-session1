import os, sqlite3, json, sys

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")

def main():
    if not os.path.exists(DB):
        print("queue.db not found:", DB); return 1
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    cur = con.cursor()

    # discover tables
    tabs = [r["name"] for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
    out = {"db": DB, "tables": tabs, "counts": {}}

    for t in tabs:
        # generic rowcount
        c = cur.execute(f"SELECT COUNT(*) as n FROM {t}").fetchone()["n"]
        out["counts"][t] = {"rows": c}

        # try to break down by common status cols
        cols = [r["name"].lower() for r in cur.execute(f"PRAGMA table_info({t})")]
        for sc in ("status","state","phase","queue_status"):
            if sc in cols:
                rows = cur.execute(f"SELECT {sc}, COUNT(*) n FROM {t} GROUP BY {sc}").fetchall()
                out["counts"][t]["by_status"] = {str(r[0]): r[1] for r in rows}
                break

    print(json.dumps(out, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
