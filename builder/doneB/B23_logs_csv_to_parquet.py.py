import pathlib
try:
    import pandas as pd
except Exception:
    print("pandas missing; skip"); raise SystemExit(0)

src = pathlib.Path("logs/decisions.csv")
dst = pathlib.Path("logs/decisions.parquet")
if not src.exists():
    print("no decisions.csv; skip"); raise SystemExit(0)

df = pd.read_csv(src)
try:
    df.to_parquet(dst, index=False)
    print(f"wrote {dst}")
except Exception as e:
    print(f"parquet unavailable: {e!r}")
