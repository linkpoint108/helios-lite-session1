from __future__ import annotations
from pathlib import Path
import os, tomllib

def load_config(path: str | None = None) -> dict:
    proj = Path(__file__).resolve().parent
    cfg_path = Path(path or proj / "config" / "helios.toml")
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config not found: {cfg_path}")
    with cfg_path.open("rb") as f:
        cfg = tomllib.load(f)

    root = Path(cfg["paths"]["root"])
    def _abs(p: str) -> str:
        return str((root / p).resolve()) if not os.path.isabs(p) else p

    cfg["paths"]["logs_dir"] = _abs(cfg["paths"]["logs_dir"])
    cfg["paths"]["layer2_decisions"] = _abs(cfg["paths"]["layer2_decisions"])
    cfg["paths"]["cortex_decisions"] = _abs(cfg["paths"]["cortex_decisions"])

    Path(cfg["paths"]["logs_dir"]).mkdir(parents=True, exist_ok=True)
    (root / "state").mkdir(parents=True, exist_ok=True)
    return cfg
