import os, glob
import pandas as pd

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTD = os.path.join(PROJ, "reports")

def latest_csv(pattern: str):
    files = glob.glob(os.path.join(OUTD, pattern))
    return max(files, key=os.path.getmtime) if files else None

def main():
    eq_csv = latest_csv("equity_curve_*.csv")
    if not eq_csv:
        print("No equity curve CSV found.")
        return 0

    df = pd.read_csv(eq_csv, parse_dates=["ts_utc"], infer_datetime_format=True)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:
        print("matplotlib not available, skipping plot:", e)
        return 0

    # Simple single-axis plot
    fig = plt.figure()
    plt.plot(df["ts_utc"], df["equity"])
    plt.title("Helios Equity Curve")
    plt.xlabel("UTC Time")
    plt.ylabel("Equity (start=1.0)")
    png = os.path.join(OUTD, "equity_curve.png")
    fig.savefig(png, bbox_inches="tight")
    print("Saved", png)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
