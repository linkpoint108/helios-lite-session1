import pathlib
from helios.utils.config import get_config
try:
    from helios.utils.strategy import get_strategy
except Exception:
    def get_strategy(name="default"): return {}

ROOT = pathlib.Path(__file__).resolve().parents[1]
DOCS = ROOT/"docs"; DOCS.mkdir(exist_ok=True)

def main():
    cfg = get_config()
    default = get_strategy("default") or {}
    fast = get_strategy("fast") or {}
    slow = get_strategy("slow") or {}
    md = f"""# Helios-Lite Docs

## Config (helios.toml)
- input: `{cfg.get('input')}`
- window: `{cfg.get('window')}`
- z: `{cfg.get('z')}`
- fee_bps: `{cfg.get('fee_bps')}`
- slip_bps: `{cfg.get('slip_bps')}`

## Strategy Presets
### default
{default}

### fast
{fast}

### slow
{slow}
"""
    (DOCS/"CONFIG.md").write_text(md, encoding="utf-8")
    print("Wrote docs\\CONFIG.md")

if __name__ == "__main__":
    main()
