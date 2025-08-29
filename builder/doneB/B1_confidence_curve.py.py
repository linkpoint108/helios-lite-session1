from helios.layer3.cortex_engine import decide
from types import SimpleNamespace as NS
lines=["|z|, conf"]
for z in (0.1,0.5,1.0,2.0,3.0,4.0):
    s=NS(action="FLAT", price=0, mean=0, std=1, z=z, reason="")
    d=decide(s)
    lines.append(f"{z}, {d.confidence:.3f}")
open("reports/confidence_curve.csv","w",encoding="utf-8").write("\n".join(lines))
print("confidence_curve.csv written")
