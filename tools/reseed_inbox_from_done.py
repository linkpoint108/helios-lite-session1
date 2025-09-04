import os, time, shutil, json
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]
def pick(srcs, k):
    srcs = list(srcs)
    if len(srcs) <= k:
        return srcs
    # deterministic-ish pick: newest first
    srcs.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return srcs[:k]

def reseed(group, count):
    done  = PROJ / "builder" / f"done{group}"
    inbox = PROJ / "builder" / f"inbox{group}"
    inbox.mkdir(parents=True, exist_ok=True)
    candidates = list(done.glob("*.py.py"))
    made = []
    if not candidates:
        return made
    ts = time.strftime("%Y%m%dT%H%M%S")
    for src in pick(candidates, count):
        stem = src.name
        # src like NAME.py.py -> base "NAME.py"
        if stem.endswith(".py.py"):
            stem = stem[:-3]
        base = stem[:-3] if stem.endswith(".py") else stem
        dst = inbox / f"{base}_{ts}.py"
        shutil.copyfile(src, dst)
        made.append(str(dst.relative_to(PROJ)).replace("/", "\\"))
    return made

def main():
    count = int(os.environ.get("HELIOS_RESEED_COUNT","3"))
    created = {g: reseed(g, count) for g in ("A","B","C")}
    total = sum(len(v) for v in created.values())
    print(json.dumps({"created_total": total, "created": created}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
