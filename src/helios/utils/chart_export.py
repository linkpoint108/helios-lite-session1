import pathlib
def save_chart(df, out_path="reports/last_chart.png"):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        # Matplotlib not installed; skip gracefully
        return
    if df is None or len(df)==0:
        return
    outp = pathlib.Path(out_path)
    outp.parent.mkdir(parents=True, exist_ok=True)

    x = df["ts_utc"]
    plt.figure(figsize=(8,4))
    try:
        plt.plot(x, df["price"], label="Price")
    except Exception:
        return
    if "mean" in df:  plt.plot(x, df["mean"],  label="Mean")
    if "upper" in df: plt.plot(x, df["upper"], "--", label="Upper")
    if "lower" in df: plt.plot(x, df["lower"], "--", label="Lower")
    plt.title("Helios-Lite Z-Score Strategy"); plt.legend(); plt.xticks(rotation=30)
    plt.savefig(outp, bbox_inches="tight"); plt.close()
