import os, pathlib
try:
    import tomllib
except Exception:
    tomllib = None

ROOT = pathlib.Path(__file__).resolve().parents[3]

def _load_toml(path: pathlib.Path):
    if tomllib and path.exists():
        with path.open("rb") as f:
            return tomllib.load(f)
    return {}

def get_strategy(name: str = "default") -> dict:
    cfg = {}
    strat_file = ROOT / "config" / "strategies.toml"
    data = _load_toml(strat_file)
    if "strategy" in data and name in data["strategy"]:
        cfg.update(data["strategy"][name])
    # env override e.g. HELIOS_STRATEGY=fast
    env_name = os.environ.get("HELIOS_STRATEGY")
    if env_name and "strategy" in data and env_name in data["strategy"]:
        cfg = data["strategy"][env_name] | cfg
    return cfg
