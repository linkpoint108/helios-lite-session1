import os
import pandas as pd
from datetime import datetime, timezone

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
LOG = os.path.join(PROJ, "logs", "decisions.csv")
OUTDIR = os.path.join(PROJ, "logs", "daily")
os.makedirs(OUTDIR, exist_ok=True)

now_utc = datetime.now(timezone.utc)
today_str = now_utc.strftime("%Y-%m-%d")
outfile = os.path.join(OUTDIR, now_utc.strftime("%Y%m%d") + "_decisions.csv")

try:
    if not os.path.exists(LOG):
        print("No decisions.csv found. Nothing to roll up.")
        raise SystemExit(0)

    df = pd.read_csv(LOG)
    if "ts_utc" not in df.columns:
        print("ts_utc missing; copying all rows.")
        df_today = df
    else:
        df_today = df[df["ts_utc"].astype(str).str.startswith(today_str)]

    df_today.to_csv(outfile, index=False)
    print(f"Rolled up {len(df_today)} rows to {outfile}")
except Exception as e:
    print("Rollup failed:", e)
