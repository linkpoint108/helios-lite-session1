from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass
class Decision:
    action: str
    confidence: float
    decided_utc: str
    reason: str

def decide(signal, confidence_floor: float = 0.1) -> Decision:
    """Map Layer2 signal to a decision with a minimal confidence heuristic."""
    # Confidence: grow with |z|, capped in [0.1, 0.99]
    conf = max(confidence_floor, min(0.99, abs(signal.z) / 4.0))
    return Decision(
        action=signal.action,
        confidence=conf,
        decided_utc=datetime.now(timezone.utc).isoformat(),
        reason=signal.reason
    )
