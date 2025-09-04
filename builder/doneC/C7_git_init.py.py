import subprocess, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
try:
    subprocess.run(["git","rev-parse","--is-inside-work-tree"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("git repo already exists")
except Exception:
    subprocess.run(["git","init"], cwd=ROOT)
    subprocess.run(["git","config","user.email","builder@helios.local"], cwd=ROOT)
    subprocess.run(["git","config","user.name","Helios Builder"], cwd=ROOT)
    print("git repo initialised")
