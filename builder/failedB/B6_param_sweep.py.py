from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal
import pathlib
df = load_prices("data/data_probe.csv")
lines=["z,action,z_now"]
for z in [x/10 for x in range(5,31,5)]:
    s=zscore_signal(df,z)
    lines.append(f"{z},{s.action},{s.z:.3f}")
path=pathlib.Path("reports/param_sweep.csv")
path.write_text("\n".join(lines),encoding="utf-8")
print("param_sweep.csv written")
