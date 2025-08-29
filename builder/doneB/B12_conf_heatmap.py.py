from helios.layer3.cortex_engine import decide
from types import SimpleNamespace as NS
lines=["z,conf"]
for z in [x/10 for x in range(0,51)]:
    d=decide(NS(action="FLAT", price=0, mean=0, std=1, z=z, reason=""))
    lines.append(f"{z},{d.confidence:.3f}")
open("reports/conf_heatmap.csv","w",encoding="utf-8").write("\n".join(lines))
print("conf_heatmap.csv written")
