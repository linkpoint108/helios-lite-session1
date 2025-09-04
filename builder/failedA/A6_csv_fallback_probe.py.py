import pathlib, chardet
p = pathlib.Path("data/data_probe.csv")
raw = p.read_bytes()
enc = chardet.detect(raw).get("encoding","utf-8") if raw else "utf-8"
txt = raw.decode(enc, errors="ignore") if raw else ""
hdr = txt.splitlines()[0] if txt else ""
path = pathlib.Path("reports/csv_probe.txt")
path.write_text(f"encoding={enc}\nheader={hdr}\nsize_bytes={len(raw)}\n", encoding="utf-8")
print("csv_probe.txt written")
