import os, sys, json, subprocess
PROJ    = r"C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
MANIFEST= os.path.join(PROJ, "builder", "manifest.json")
VENV_PY = os.path.join(PROJ, ".venv-agent", "Scripts", "python.exe")

def main():
    grp = (sys.argv[1] if len(sys.argv) > 1 else "A").strip().upper()[:1]
    try:
        with open(MANIFEST, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        sys.exit(2)  # bad/missing manifest

    for e in data.get("entries", []):
        v = e.get("vars", {})
        group = (v.get("group") or e.get("group") or "").strip().upper()[:1]
        file  = (v.get("file")  or e.get("file"))
        args  = (v.get("args")  or e.get("args") or "").strip()
        if group != grp or not file:
            continue
        file_path = os.path.join(PROJ, *file.split("\\"))
        if not os.path.exists(file_path):
            continue
        cmd = [VENV_PY, file_path] + ([a for a in args.split(" ") if a] if args else [])
        subprocess.run(cmd, check=False)
        sys.exit(0)   # ran one job
    sys.exit(2)      # nothing to do

if __name__ == "__main__":
    main()