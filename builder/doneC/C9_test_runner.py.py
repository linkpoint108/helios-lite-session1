import subprocess, pathlib, sys
REP = pathlib.Path("reports"); REP.mkdir(exist_ok=True)
out = REP/"tests_last.txt"
cmds = [
    [sys.executable, "-m", "pytest", "-q"],
    [sys.executable, "-m", "unittest", "discover", "-q"]
]
ok=False; log=[]
for cmd in cmds:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True)
        log.append(f"$ {' '.join(cmd)}\nRC={p.returncode}\nSTDOUT:\n{p.stdout}\nSTDERR:\n{p.stderr}\n")
        if p.returncode==0: ok=True; break
    except Exception as e:
        log.append(f"exec_error {e!r}\n")
out.write_text(("OK\n" if ok else "FAIL\n") + "\n".join(log), encoding="utf-8")
print("tests_last.txt written")
