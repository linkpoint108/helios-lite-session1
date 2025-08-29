import pathlib, re
p = pathlib.Path("src/helios/pipeline.py")
txt = p.read_text(encoding="utf-8")
if "RISK_HALT_PATCH" in txt:
    print("risk-halt patch already present"); raise SystemExit(0)

def insert_after_def_main(s):
    pat = r"def\s+main\(\):\s*\n"
    m = re.search(pat, s)
    if not m:
        print("could not find def main()"); return s
    i = m.end()
    patch = """    # RISK_HALT_PATCH
    try:
        import pathlib
        ROOT = pathlib.Path(__file__).resolve().parents[2]
        if (ROOT / "logs" / "risk_halt.flag").exists():
            log("HALT risk_halt.flag present; skipping")
            print("HALT: risk halt flag present")
            return
    except Exception:
        pass

"""
    return s[:i] + patch + s[i:]

new = insert_after_def_main(txt)
if new != txt:
    p.write_text(new, encoding="utf-8")
    print("Inserted risk-halt guard into pipeline.py")
else:
    print("no change")
