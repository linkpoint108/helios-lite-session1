import os, sys
import pandas as pd

PATH = "logs/layer2_decisions.csv"
if not os.path.exists(PATH):
    print(f"Error: missing {PATH}")
    sys.exit(1)

df = pd.read_csv(PATH)
if df.empty or "action" not in df.columns:
    print("Error: CSV has no rows or missing 'action' column")
    sys.exit(1)

print("=== Cortex Summary ===")
try:
    print(df.tail(1).to_string(index=False))
except Exception:
    print(df.tail(1))

window = 21 if len(df) >= 21 else len(df)
recent = df.tail(window)

counts = recent["action"].value_counts()
long_n  = int(counts.get("LONG", 0))
short_n = int(counts.get("SHORT", 0))
flat_n  = int(counts.get("FLAT", 0))

if long_n > short_n and long_n > flat_n:
    final = "LONG"
elif short_n > long_n and short_n > flat_n:
    final = "SHORT"
else:
    final = "FLAT"

print(f"Final Portfolio Decision: {final}")
