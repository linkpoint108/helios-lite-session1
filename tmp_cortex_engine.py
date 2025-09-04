from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from pathlib import Path
import json

@dataclass
class CortexDecision:
    base_decision: str
    final_decision: str
    confidence: float
    reason: str
    sl_price: float
    tp_price: float

class CortexEngine:
    def __init__(self, cooldown_minutes: int, sl_pct: float, tp_pct: float, state_path: Path) -> None:
        self.cooldown = int(cooldown_minutes)
        self.sl_pct = float(sl_pct)
        self.tp_pct = float(tp_pct)
        self.state_path = Path(state_path)

    def _load_state(self) -> dict:
        try:
            return json.loads(self.state_path.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _save_state(self, st: dict) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(st, indent=2), encoding="utf-8")

    def apply_risk(self, base_decision: str, price: float, z: float, z_thr: float) -> CortexDecision:
        now = datetime.now(timezone.utc)
        conf = max(0.0, min(1.0, abs(z)/max(z_thr,1e-9)))

        st = self._load_state()
        last_change = st.get("last_change_ts")
        last_change_dt = datetime.fromisoformat(last_change) if last_change else None
        under_cooldown = last_change_dt and (now - last_change_dt) < timedelta(minutes=self.cooldown)

        sl_price = price * (1 - self.sl_pct) if base_decision == "LONG" else price * (1 + self.sl_pct)
        tp_price = price * (1 + self.tp_pct) if base_decision == "LONG" else price * (1 - self.tp_pct)

        final = base_decision
        reason = []

        open_side = st.get("open_side")
        if under_cooldown and base_decision in ("LONG","SHORT") and open_side not in (None, base_decision):
            final = "FLAT"; reason.append(f"cooldown:{self.cooldown}m")

        if final in ("LONG","SHORT") and open_side != final:
            st["open_side"] = final
            st["entry_price"] = price
            st["last_change_ts"] = now.isoformat()
            reason.append("open")
        elif final == "FLAT" and open_side is not None:
            st["open_side"] = None
            st["entry_price"] = None
            st["last_change_ts"] = now.isoformat()
            reason.append("close_or_hold")

        self._save_state(st)
        return CortexDecision(base_decision, final, conf, (";".join(reason) if reason else "ok"),
                              float(sl_price), float(tp_price))
