import os, sys, importlib.util

PROJ = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
DB   = os.path.join(PROJ, ".helios", "queue.db")

# worker name comes as argv[1] ("A"/"B"/"C"); default to "A"
WORKER = sys.argv[1] if len(sys.argv) > 1 else "A"

# Load queue_worker.py from file (not via package import)
qw_path = os.path.join(PROJ, "tools", "queue_worker.py")
spec = importlib.util.spec_from_file_location("queue_worker", qw_path)
qw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qw)

# Force its globals + argv to what we want
try:
    qw.DB = DB
except Exception:
    pass

# Ensure the script's own argparse sees the right flags
sys.argv = [qw_path, "--worker", WORKER, "--db", DB]

# Also set env, in case it prefers that route
os.environ["HELIOS_QUEUE_DB"] = DB
os.environ["HELIOS_PROJ"] = PROJ

# Call its main()
if hasattr(qw, "main"):
    raise SystemExit(qw.main())
# Fallback: if it was meant to run top-level, simulate __main__
if hasattr(qw, "__dict__"):
    # nothing else to do; but make sure process doesn't error silently
    raise SystemExit(0)
