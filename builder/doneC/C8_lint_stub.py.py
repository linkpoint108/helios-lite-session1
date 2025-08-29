from pathlib import Path
src = Path("src"); out = Path("reports/lint_stub.txt")
viol = []
for p in src.rglob("*.py"):
    for i, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if len(line) > 120:
            viol.append(f"{p}:{i}: E501 line too long ({len(line)} > 120)")
out.write_text("\n".join(viol) if viol else "clean", encoding="utf-8")
print("lint_stub.txt written")
