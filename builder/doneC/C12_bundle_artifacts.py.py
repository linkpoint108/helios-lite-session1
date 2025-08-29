import pathlib, zipfile, datetime
ROOT=pathlib.Path(".")
STAMP=datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
out=ROOT/"dist"/f"helios_lite_artifacts_{STAMP}.zip"
with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_DEFLATED) as z:
    for folder in ("reports","docs","logs"):
        p=ROOT/folder
        if p.exists():
            for f in p.rglob("*"):
                if f.is_file():
                    z.write(f, f.relative_to(ROOT))
print(f"Bundled -> {out}")
