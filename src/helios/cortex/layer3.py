from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json

STATE_FILE = "state\\cortex_state.json"

@dataclass
class Decision:
    base: str
    final: str
    confidence: float
    reason: str
    sl_price: float
    tp_price: float

def _load_state(root: Path) -> dict:
    p = root / STATE_FILE
    if not p.exists(): return {}
    try: return json.loads(p.read_text(encoding="utf-8"))
    except Exception: return {}

def _save_state(root: Path, st: dict):
    p = root / STATE_FILE
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(st, indent=2), encoding="utf-8")

def apply_risk(base_decision: str, price: float, z: float, z_thr: float, cfg: dict, root: Path) -> Decision:
    confidence = max(0.0, min(1.0, abs(z)/max(z_thr,1e-9)))
    cooldown_min = int(cfg["layer3"]["cooldown_minutes"])
    now = datetime.now(timezone.utc)

    state = _load_state(root)
    last_change = state.get("last_change_ts")
    last_change = datetime.fromisoformat(last_change) if last_change else None
    under_cooldown = last_change and (now - last_change) < timedelta(minutes=cooldown_min)

    sl_pct = float(cfg["layer3"]["sl_pct"]); tp_pct = float(cfg["layer3"]["tp_pct"])
    sl_price = price * (1 - sl_pct) if base_decision == "LONG" else price * (1 + sl_pct)
    tp_price = price * (1 + tp_pct) if base_decision == "LONG" else price * (1 - tp_pct)

    final = base_decision; reason=[]
    if under_cooldown and base_decision in ("LONG","SHORT") and state.get("open_side") not in (None, base_decision):
        final = "FLAT"; reason.append(f"cooldown:{cooldown_min}m")

    open_side = state.get("open_side")
    if final in ("LONG","SHORT") and open_side != final:
        state["open_side"] = final; state["entry_price"] = price; state["last_change_ts"] = now.isoformat(); reason.append("open")
    elif final == "FLAT" and open_side is not None:
        state["open_side"] = None; state["entry_price"] = None; state["last_change_ts"] = now.isoformat(); reason.append("close_or_hold")

    _save_state(root, state)
    return Decision(base_decision, final, confidence, (";".join(reason) if reason else "ok"), sl_price, tp_price)
