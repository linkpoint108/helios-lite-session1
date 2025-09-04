import os, sys, runpy

# This wrapper ensures no GUI popups: it re-runs the real script via safe_run.py
BASE = os.path.dirname(os.path.abspath(__file__))
SAFE = os.path.join(BASE, "safe_run.py")
BODY = os.path.join(BASE, "enqueue_from_inbox_body.py")

# Execute: pythonw safe_run.py <body> <args...>
sys.argv = [SAFE, BODY] + sys.argv[1:]
runpy.run_path(SAFE, run_name="__main__")
