from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal
import pathlib
df = load_prices("data/data_probe.csv")
lastz = float(df["z"].iloc[-1])
zs = [x/10 for x in range(5,31,5)]
rows = [f"{z},{zscore_signal(df,z).action}" for z in zs]
path = pathlib.Path("reports/flip_points.csv")
path.write_text("z,action\n" + "\n".join(rows) + f"\ncurrent_z,{lastz:.3f}\n", encoding="utf-8")
print("flip_points.csv written")
