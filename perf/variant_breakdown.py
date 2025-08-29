import os, json
import pandas as pd
from datetime import datetime, timezone

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG  = os.path.join(PROJ, "logs", "decisions.csv")
OUTD = os.path.join(PROJ, "reports")
os.makedirs(OUTD, exist_ok=True)

def main():
    if not os.path.exists(LOG):
        print("No decisions.csv")
        return 0
    df = pd.read_csv(LOG)
    if df.empty:
        print("decisions empty")
        return 0

    key = "strategy" if "strategy" in df.columns else ("reason" if "reason" in df.columns else None)
    if key is None:
        print("No strategy/reason column; nothing to break down.")
        return 0

    # Simple counts and action distribution
    g = df.groupby(key)
    summary = []
    for k, d in g:
        counts = d["action"].value_counts(dropna=False).to_dict()
        row = {"variant": str(k), "rows": int(len(d))}
        row.update({f"action_{a}": int(v) for a, v in counts.items()})
        summary.append(row)

    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_csv = os.path.join(OUTD, f"variant_summary_{ts}.csv")
    pd.DataFrame(summary).sort_values("rows", ascending=False).to_csv(out_csv, index=False)

    print("Wrote", out_csv)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
