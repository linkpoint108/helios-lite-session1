import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
MAIN = ROOT / "src" / "helios" / "__main__.py"
CODE = r"""
import argparse, os
from helios.pipeline import main as run_pipeline

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", default="pipeline")
    ap.add_argument("--input", help="CSV input path")
    ap.add_argument("--z", type=float, help="z threshold")
    ap.add_argument("--window", type=int, help="rolling window")
    args = ap.parse_args()
    if args.input: os.environ["HELIOS_INPUT"]=args.input
    if args.z is not None: os.environ["HELIOS_Z"]=str(args.z)
    if args.window is not None: os.environ["HELIOS_WINDOW"]=str(args.window)
    if args.cmd=="pipeline":
        run_pipeline()
    else:
        print("Unknown cmd. Try: python -m helios [pipeline] [--input ...] [--z ...] [--window ...]")

if __name__ == "__main__":
    main()
"""
MAIN.write_text(CODE, encoding="utf-8")
print(f"Wrote {MAIN}")
