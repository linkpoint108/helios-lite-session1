from __future__ import annotations
import argparse, sys, pathlib, json

def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    p = argparse.ArgumentParser(prog="helios")
    sub = p.add_subparsers(dest="cmd", required=True)

    rp = sub.add_parser("pipeline", help="Run the pipeline once")
    rp.add_argument("--strategy", default=None, help="Strategy preset name (default/fast/slow)")

    rb = sub.add_parser("backtest", help="Run backtest against decisions.csv")
    rb.add_argument("--decisions", default="logs/decisions.csv", help="Path to decisions.csv")
    rb.add_argument("--out", default="reports/backtests/last", help="Output dir")

    rs = sub.add_parser("status", help="Print quick status")
    rs.add_argument("--show", action="store_true", help="Print recent lines")

    args = p.parse_args(argv)
    root = pathlib.Path(__file__).resolve().parents[2]

    if args.cmd == "pipeline":
        if args.strategy:
            import os
            os.environ["HELIOS_STRATEGY"] = args.strategy
        import helios.pipeline as pipe
        pipe.main()
        return 0

    if args.cmd == "backtest":
        from helios.backtest.backtester import backtest_from_decisions, BTConfig
        res = backtest_from_decisions(str(root / args.decisions), out_dir=str(root / args.out))
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "status":
        log = root/"logs"/"pipeline_run.log"
        print("pipeline_run.log exists:", log.exists())
        if args.show and log.exists():
            try:
                print((log.read_text(encoding="utf-8", errors="ignore")).splitlines()[-20:])
            except Exception:
                pass
        return 0

if __name__ == "__main__":
    raise SystemExit(main())
