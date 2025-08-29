import os, argparse, datetime as dt

parser = argparse.ArgumentParser(description="Append one Layer2 decision row.")
parser.add_argument("--action", choices=["LONG","SHORT","FLAT"], default="SHORT")
parser.add_argument("--path", default="logs/layer2_decisions.csv")
args = parser.parse_args()

os.makedirs(os.path.dirname(args.path) or ".", exist_ok=True)
need_header = (not os.path.exists(args.path)) or (os.path.getsize(args.path) == 0)

ts = dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
with open(args.path, "a", encoding="utf-8") as f:
    if need_header:
        f.write("ts_utc,action\n")
    f.write(f"{ts},{args.action}\n")

print("Appended:", ts, args.action, "->", args.path)
