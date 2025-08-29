import os, csv, pathlib, traceback
from datetime import datetime, timezone

from helios.layer1.ingest import load_prices
from helios.layer2.zsignal import zscore_signal
from helios.layer3.cortex_engine import decide
from helios.utils.config import get_config
from helios.utils.strategy import get_strategy
from helios.risk.risk_toggle import apply_risk
from helios.utils.chart_export import save_chart

ROOT   = pathlib.Path(__file__).resolve().parents[2]
LOGDIR = ROOT / "logs"
LOGDIR.mkdir(parents=True, exist_ok=True)
REP    = ROOT / "reports"; REP.mkdir(parents=True, exist_ok=True)

DECISIONS_CSV = LOGDIR / "decisions.csv"
PIPELINE_LOG  = LOGDIR / "pipeline_run.log"
STATE_ENTRY   = LOGDIR / "entry.state"   # stores last entry price when not FLAT

def log(msg: str) -> None:
    t = datetime.now(timezone.utc).isoformat()
    with PIPELINE_LOG.open("a", encoding="utf-8", errors="ignore") as f:
        f.write(f"{t} | {msg}\n")

def log_tb(prefix: str, exc: BaseException) -> None:
    tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    log(f"{prefix} {tb.strip()}")

def write_decision_row(row: dict) -> None:
    write_header = not DECISIONS_CSV.exists()
    with DECISIONS_CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row.keys()))
        if write_header:
            w.writeheader()
        w.writerow(row)

def set_entry_price(px, action: str):
    if action in ("LONG","SHORT") and px:
        STATE_ENTRY.write_text(f"{px}", encoding="utf-8")
    elif action == "FLAT":
        try: STATE_ENTRY.unlink()
        except FileNotFoundError: pass

def get_entry_price():
    try:
        if STATE_ENTRY.exists():
            txt = STATE_ENTRY.read_text(encoding="utf-8").strip()
            return float(txt) if txt else None
    except Exception:
        pass
    return None

def enrich_for_chart(df_rows: list[dict], window: int, z_thresh: float):
    """
    Try pandas if available; otherwise return a minimal rolling dict list that chart_export can still use.
    df_rows: list of dicts with keys ts_utc, price
    """
    try:
        import pandas as pd  # lazy import
    except Exception:
        # fallback: compute simple rolling mean/std in pure Python (windowed)
        out = []
        prices = []
        for r in df_rows:
            try:
                p = float(r.get("price", 0) or 0)
            except Exception:
                p = 0.0
            prices.append(p)
            tail = prices[-max(2, window):]
            mean = sum(tail)/len(tail) if tail else 0.0
            # population std
            var = (sum((x-mean)**2 for x in tail)/len(tail)) if tail else 0.0
            std = var**0.5
            upper = mean + z_thresh*std
            lower = mean - z_thresh*std
            out.append({
                "ts_utc": r.get("ts_utc",""),
                "price": p,
                "mean": mean,
                "std": std,
                "upper": upper,
                "lower": lower
            })
        return out, False  # not a DataFrame
    # pandas path
    import pandas as pd  # type: ignore
    d = pd.DataFrame(df_rows).copy()
    d["price"] = d["price"].astype(float)
    d["mean"]  = d["price"].rolling(window=window, min_periods=max(2, window//2)).mean()
    d["std"]   = d["price"].rolling(window=window, min_periods=max(2, window//2)).std(ddof=0)
    d["z"]     = (d["price"] - d["mean"]) / d["std"].replace(0, pd.NA)
    d["upper"] = d["mean"] + z_thresh * d["std"]
    d["lower"] = d["mean"] - z_thresh * d["std"]
    return d, True  # DataFrame

def main():
    # RISK_HALT_PATCH
    try:
        if (ROOT / "logs" / "risk_halt.flag").exists():
            log("HALT risk_halt.flag present; skipping")
            print("HALT: risk halt flag present")
            return
    except Exception:
        pass

    cfg = get_config()
    strat_name = os.environ.get("HELIOS_STRATEGY", "default")
    strat = get_strategy(strat_name) or {}

    window   = int(strat.get("window", cfg.get("window", 20)))
    z_thresh = float(strat.get("z",      cfg.get("z", 2.0)))
    stop_loss_pct   = float(strat.get("stop_loss_pct", -0.05))
    take_profit_pct = float(strat.get("take_profit_pct", 0.08))
    halt_on_loss    = bool(strat.get("halt_on_loss", True))

    in_csv = cfg.get("input", os.environ.get("HELIOS_INPUT", r"data\data_probe.csv"))

    try:
        # Load rows (no pandas required here)
        df = load_prices(in_csv)
        # convert to rows for chart enrichment (works both ways)
        df_rows = df.to_dict(orient="records") if hasattr(df, "to_dict") else df  # our load_prices returns DataFrame; be safe
        chart_data, is_df = enrich_for_chart(df_rows, window=window, z_thresh=z_thresh)

        # Compute signal & decision
        sig = zscore_signal(df, z_thresh=z_thresh)  # uses pandas internally in L2; that venv already has it or we'll see tb
        dec = decide(sig)

        # Risk based on entry
        entry_px = get_entry_price() or (float(sig.price) if dec.action in ("LONG","SHORT") else None)
        risk_event = ""; risk_note = ""
        if entry_px:
            r = apply_risk(price=float(sig.price), entry=float(entry_px),
                           stop_loss_pct=stop_loss_pct, take_profit_pct=take_profit_pct, halt_on_loss=halt_on_loss)
            if r:
                risk_event, risk_note = r
        final_action = "FLAT" if risk_event == "STOP" else dec.action
        set_entry_price(float(sig.price), final_action)

        # Persist decision
        last_ts = str(df.iloc[-1].get("ts_utc", "")) if hasattr(df, "iloc") else df_rows[-1].get("ts_utc","")
        row = {
            "ts_utc": last_ts,
            "price": f"{sig.price:.8g}",
            "mean": f"{sig.mean:.8g}",
            "std": f"{sig.std:.8g}",
            "z": f"{sig.z:.6g}",
            "action": final_action,
            "confidence": f"{dec.confidence:.3f}",
            "reason": dec.reason,
            "strategy": strat_name,
            "window": window,
            "z_thresh": z_thresh,
            "risk_event": risk_event,
            "risk_note": risk_note
        }
        write_decision_row(row)

        # Chart export (works with list-of-dicts or DataFrame)
        try:
            if is_df:
                save_chart(chart_data.tail(min(300, len(chart_data))), out_path=str(REP/"last_chart.png"))
            else:
                # chart_export expects something sliceable with column keys; pass list of dicts
                # We keep it simple: if matplotlib missing, save_chart itself no-ops.
                import pandas as _pd
                _pd.DataFrame(chart_data[-300:]).to_csv(REP/"last_chart_fallback.csv", index=False)  # optional breadcrumb
                # Try chart anyway via DataFrame
                try:
                    import pandas as pd
                    save_chart(pd.DataFrame(chart_data[-300:]), out_path=str(REP/"last_chart.png"))
                except Exception:
                    pass
        except Exception as ce:
            log_tb("chart:error", ce)

        log(f"OK strat={strat_name} action={final_action} conf={dec.confidence:.3f} z={sig.z:.3f} file={in_csv} risk={risk_event or 'NONE'}")
        print(f"DECISION {final_action} conf={dec.confidence:.3f} z={sig.z:.3f} risk={risk_event or 'NONE'} reason='{dec.reason}'")

    except Exception as e:
        log_tb("ERROR", e)
        raise

if __name__ == "__main__":
    main()
