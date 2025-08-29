import pathlib, sys
try:
    import pandas as pd
except Exception as e:
    print("pandas missing, skipping"); raise SystemExit(0)

src = pathlib.Path("data/data_probe.csv")
dst = pathlib.Path("data/data_probe.parquet")
if not src.exists():
    print("no data_probe.csv; skip"); raise SystemExit(0)

df = pd.read_csv(src)
try:
    df.to_parquet(dst, index=False)  # pyarrow/fastparquet needed
    print(f"wrote {dst}")
except Exception as e:
    print(f"parquet unavailable: {e!r} — keeping CSV only")
