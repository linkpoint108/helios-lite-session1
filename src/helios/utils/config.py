import os, pathlib
try:
    import tomllib
except Exception:  # Python <3.11 won't have tomllib
    tomllib = None

DEFAULTS = {
    "input": r"data\data_probe.csv",
    "window": 20,
    "z": 2.0,
    "fee_bps": 5,
    "slip_bps": 3,
}

ROOT = pathlib.Path(__file__).resolve().parents[3]

def _safe_load_toml(path: pathlib.Path) -> dict:
    if not (tomllib and path.exists()):
        return {}
    try:
        data = path.read_bytes()
        # strip UTF-8 BOM if present
        if data[:3] == b"\xef\xbb\xbf":
            data = data[3:]
        text = data.decode("utf-8", "ignore")
        return tomllib.loads(text)
    except Exception:
        # Any parse error: return empty so we fall back to defaults/env
        return {}

def get_config() -> dict:
    cfg = dict(DEFAULTS)
    toml_cfg = _safe_load_toml(ROOT / "config" / "helios.toml")
    cfg.update({k: toml_cfg.get(k, cfg[k]) for k in DEFAULTS.keys() if k in toml_cfg})

    # env overrides
    if os.getenv("HELIOS_INPUT"):  cfg["input"]  = os.environ["HELIOS_INPUT"]
    if os.getenv("HELIOS_WINDOW"): cfg["window"] = int(os.environ["HELIOS_WINDOW"])
    if os.getenv("HELIOS_Z"):      cfg["z"]      = float(os.environ["HELIOS_Z"])
    return cfg
