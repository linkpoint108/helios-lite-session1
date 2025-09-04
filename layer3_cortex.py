from __future__ import annotations
import csv, json
from datetime import datetime, timezone, timedelta
from pathlib import Path
import pandas as pd
from config_loader import load_config

STATE_FILE = "state\\cortex_state.json"

def load_last_layer2(cfg: dict) -> dict | None:
    f = Path(cfg["paths"]["layer2_decisions"])
    if not f.exists(): return None
    df = pd.read_csv(f)
    if df.empty: return None
    last = df.iloc[-1]
    cols = {c.lower() for c in df.columns}
    if {"ts_utc","price","mean","std","z","decision"} <= cols:
        return {
            "ts_utc": str(last["ts_utc"]),
            "price": float(last["price"]),
            "mean": float(last["mean"]),
            "std": float(last["std"]),
            "z": float(last["z"]),
            "base_decision": str(last["decision"]).upper(),
            "z_thr": float(getattr(last, "z_thr", 2.0)),
        }
    if {"ts_utc","action"} <= cols:
        return {
            "ts_utc": str(last["ts_utc"]),
            "price": float("nan"),
            "mean": float("nan"),
            "std":  float("nan"),
            "z":    0.0,
            "base_decision": str(last["action"]).upper(),
            "z_thr": 2.0,
        }
    raise ValueError("Unrecognized Layer2 schema")

def load_state(root: Path) -> dict:
    p = root / STATE_FILE
    if not p.exists(): return {}
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return {}

def save_state(root: Path, st: dict):
    p = root / STATE_FILE
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(st, indent=2), encoding="utf-8")

def apply_risk(layer2_row: dict, cfg: dict, state: dict):
    price = layer2_row["price"]
    base  = layer2_row["base_decision"]
    z     = layer2_row["z"]
    z_thr = max(layer2_row["z_thr"], 1e-9)
    confidence = max(0.0, min(1.0, abs(z)/z_thr))
    cooldown_min = int(cfg["layer3"]["cooldown_minutes"])
    now = datetime.now(timezone.utc)
    last_change = state.get("last_change_ts")
    last_change = datetime.fromisoformat(last_change) if last_change else None
    under_cooldown = last_change and (now - last_change) < timedelta(minutes=cooldown_min)
    sl_pct = float(cfg["layer3"]["sl_pct"])
    tp_pct = float(cfg["layer3"]["tp_pct"])
    sl_price = price * (1 - sl_pct) if base == "LONG" else price * (1 + sl_pct)
    tp_price = price * (1 + tp_pct) if base == "LONG" else price * (1 - tp_pct)
    final = base; reason=[]
    if under_cooldown and base in ("LONG","SHORT") and state.get("open_side") not in (None, base):
        final = "FLAT"; reason.append(f"cooldown:{cooldown_min}m")
    open_side = state.get("open_side")
    if final in ("LONG","SHORT") and open_side != final:
        state["open_side"] = final; state["entry_price"] = price; state["last_change_ts"] = now.isoformat(); reason.append("open")
    elif final == "FLAT" and open_side is not None:
        state["open_side"] = None; state["entry_price"] = None; state["last_change_ts"] = now.isoformat(); reason.append("close_or_hold")
    return final, (";".join(reason) if reason else "ok"), confidence, {"sl_price": sl_price, "tp_price": tp_price}

def main():
    cfg = load_config()
    root = Path(cfg["paths"]["root"])
    l2 = load_last_layer2(cfg)
    if not l2: print("No Layer2 rows yet."); return
    state = load_state(root)
    final, reason, conf, extras = apply_risk(l2, cfg, state)
    save_state(root, state)
    out_path = Path(cfg["paths"]["cortex_decisions"])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not out_path.exists()
    row = {
        "ts_utc": datetime.now(timezone.utc).isoformat(),
        "price": f"{l2['price']:.8f}",
        "mean": f"{l2['mean']:.8f}",
        "std": f"{l2['std']:.8f}",
        "z": f"{l2['z']:.6f}",
        "base_decision": l2["base_decision"],
        "final_decision": final,
        "confidence": f"{conf:.3f}",
        "reason": reason,
        "sl_price": f"{extras['sl_price']:.8f}",
        "tp_price": f"{extras['tp_price']:.8f}"
    }
    with out_path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=row.keys())
        if write_header: w.writeheader()
        w.writerow(row)
    print(f"Cortex -> {final} (conf={conf:.2f}) reason={reason}")
    print(f"Wrote row -> {out_path}")

if __name__ == "__main__":
    main()
