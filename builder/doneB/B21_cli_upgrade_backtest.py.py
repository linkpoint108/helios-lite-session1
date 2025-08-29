import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
MP = ROOT / "src" / "helios" / "__main__.py"
CODE = r"""
import argparse, os, json, pathlib, subprocess, sys

def run_pipeline():
    from helios.pipeline import main as run
    run()

def run_backtest_v4():
    # call the builder-style backtester v4 script in-process if present, else import fallback
    # We assume logs/decisions.csv exists.
    import runpy, pathlib
    ROOT = pathlib.Path(__file__).resolve().parents[2]
    script = ROOT / "builder" / "doneB" / "B17_backtest_v4_voltarget.running.py"  # unlikely name, fallback below
    # fallback: locate by name in any builder folder
    if not script.exists():
        for p in (ROOT/"builder").rglob("B17_backtest_v4_voltarget.py"):
            script = p; break
    if script.exists():
        runpy.run_path(str(script))
    else:
        # minimal fallback: import reports if already generated
        pass
    rpt = ROOT/"reports"/"backtest_v4_metrics.json"
    if rpt.exists():
        print(rpt.read_text(encoding="utf-8"))
    else:
        print("backtest_v4_metrics.json not found (generate via builder task)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="pipeline", choices=["pipeline","backtest"])
    ap.add_argument("--input", help="CSV input path")
    ap.add_argument("--z", type=float, help="z threshold")
    ap.add_argument("--window", type=int, help="rolling window")
    args = ap.parse_args()
    if args.input: os.environ["HELIOS_INPUT"]=args.input
    if args.z is not None: os.environ["HELIOS_Z"]=str(args.z)
    if args.window is not None: os.environ["HELIOS_WINDOW"]=str(args.window)
    if args.cmd=="pipeline":
        run_pipeline()
    elif args.cmd=="backtest":
        run_backtest_v4()

if __name__ == "__main__":
    main()
"""
MP.write_text(CODE, encoding="utf-8")
print(f"Wrote {MP}")
