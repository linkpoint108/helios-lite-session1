from datetime import datetime, timezone
import pandas as pd, pathlib
from helios.layer1.ingest import load_prices
df = load_prices("data/data_probe.csv")
ts = pd.to_datetime(df["ts_utc"].iloc[-1], errors="coerce", utc=True)
age = (datetime.now(timezone.utc) - ts.to_pydatetime()).total_seconds()/60 if ts is not pd.NaT else -1
path = pathlib.Path("reports/data_freshness.txt")
path.write_text(f"last_ts={ts}\nage_min={age:.2f}\n", encoding="utf-8")
print("data_freshness.txt written")
