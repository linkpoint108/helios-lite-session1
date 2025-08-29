import pandas as pd, pathlib
from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal
df = load_prices("data/data_probe.csv")
outs=[]
for z in (0.5, 1.0, 1.5, 2.0, 2.5):
    s = zscore_signal(df, z)
    outs.append((z, s.action, round(s.z,3)))
path = pathlib.Path("reports/signal_sweep.txt")
path.write_text("\n".join(f"z={z}: {a} (z_now={zn})" for z,a,zn in outs), encoding="utf-8")
print("Wrote reports/signal_sweep.txt")
