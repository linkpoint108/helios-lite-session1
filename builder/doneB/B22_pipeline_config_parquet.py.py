import pathlib
p = pathlib.Path("src/helios/pipeline.py")
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(r"""
import os, pathlib, csv
from datetime import datetime, timezone

from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal
from helios.layer3.cortex_engine import decide
from helios.utils.config import get_config

ROOT   = pathlib.Path(__file__).resolve().parents[2]
LOGDIR = ROOT / "logs"
LOGDIR.mkdir(parents=True, exist_ok=True)
DECISIONS_CSV = LOGDIR / "decisions.csv"
PIPELINE_LOG  = LOGDIR / "pipeline_run.log"

def log(msg: str) -> None:
    t = datetime.now(timezone.utc).isoformat()
    with PIPELINE_LOG.open("a", encoding="utf-8", errors="ignore") as f:
        f.write(f"{t} | {msg}\n")

def append_decision(row: dict) -> None:
    write_header = not DECISIONS_CSV.exists()
    with DECISIONS_CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if write_header:
            w.writeheader()
        w.writerow(row)

def maybe_write_parquet(row: dict) -> None:
    # optional parquet write (append by read-modify-write; small volumes only)
    try:
        import pandas as pd
        import pyarrow  # noqa: F401
    except Exception:
        return
    dst = LOGDIR / "decisions.parquet"
    import pandas as pd
    import pandas as _pd
    new = pd.DataFrame([row])
    try:
        if dst.exists():
            old = pd.read_parquet(dst)
            pd.concat([old, new], ignore_index=True).to_parquet(dst, index=False)
        else:
            new.to_parquet(dst, index=False)
    except Exception:
        pass

def main():
    # RISK_HALT_PATCH (kept)
    try:
        if (ROOT / "logs" / "risk_halt.flag").exists():
            log("HALT risk_halt.flag present; skipping")
            print("HALT: risk halt flag present")
            return
    except Exception:
        pass

    cfg = get_config()
    in_csv = cfg.get("input", os.environ.get("HELIOS_INPUT", r"data\\data_probe.csv"))
    zth = float(cfg.get("z", 2.0))
    try:
        df = load_prices(in_csv)
        sig = zscore_signal(df, z_thresh=zth)
        dec = decide(sig)
        last_ts = str(df.iloc[-1].get("ts_utc", ""))
        row = {
            "ts_utc": last_ts,
            "price": f"{sig.price:.8g}",
            "mean": f"{sig.mean:.8g}",
            "std": f"{sig.std:.8g}",
            "z": f"{sig.z:.6g}",
            "action": dec.action,
            "confidence": f"{dec.confidence:.3f}",
            "reason": dec.reason
        }
        append_decision(row)
        maybe_write_parquet(row)
        log(f"OK action={dec.action} conf={dec.confidence:.3f} z={sig.z:.3f} file={in_csv}")
        print(f"DECISION {dec.action} conf={dec.confidence:.3f} z={sig.z:.3f} reason='{dec.reason}'")
    except Exception as e:
        log(f"ERROR {e!r}")
        raise

if __name__ == "__main__":
    main()
""", encoding="utf-8")
print("pipeline.py replaced with config+parquet version")
