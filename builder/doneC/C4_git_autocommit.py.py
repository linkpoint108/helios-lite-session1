import subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
try:
    subprocess.run(["git","rev-parse","--is-inside-work-tree"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
except Exception:
    print("not a git repo; skipping"); raise SystemExit(0)
subprocess.run(["git","add","-A"], cwd=ROOT)
subprocess.run(["git","commit","-m","chore: builder batch artifacts"], cwd=ROOT)
print("git commit attempted")
