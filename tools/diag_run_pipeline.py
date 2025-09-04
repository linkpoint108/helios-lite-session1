import runpy, traceback, pathlib, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
LOG  = ROOT / "logs" / "pipeline_run.log"
def log(msg):
    ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8", errors="ignore") as f:
        f.write(f"{ts} | DIAG {msg}\n")
log("about to run runpy.run_module(helios.pipeline)")
try:
    runpy.run_module("helios.pipeline", run_name="__main__")
    log("run_module returned cleanly")
except BaseException as e:
    tb = "".join(traceback.format_exception(type(e), e, e.__traceback__))
    print("=== PIPELINE TRACEBACK START ===")
    print(tb)
    print("=== PIPELINE TRACEBACK END ===")
    log("TRACEBACK " + tb.replace("\n"," | "))
    sys.exit(1)
