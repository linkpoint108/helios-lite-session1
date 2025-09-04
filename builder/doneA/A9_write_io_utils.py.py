import os, time, csv, pathlib, tempfile
from contextlib import contextmanager

ROOT = pathlib.Path(__file__).resolve().parents[2]
UTILS = ROOT / "src" / "helios" / "utils"
UTILS.mkdir(parents=True, exist_ok=True)
PATH = UTILS / "io_utils.py"

CODE = r"""
import os, time, csv, pathlib, tempfile
from contextlib import contextmanager

class FileLock:
    def __init__(self, target: str, poll_s=0.05, timeout_s=5.0):
        self.target = str(target)
        self.lock = self.target + ".lock"
        self.poll_s = poll_s
        self.timeout_s = timeout_s

    def __enter__(self):
        start = time.time()
        while True:
            try:
                # exclusive create
                fd = os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.close(fd)
                break
            except FileExistsError:
                if time.time() - start > self.timeout_s:
                    raise TimeoutError(f"Lock timeout: {self.lock}")
                time.sleep(self.poll_s)
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            os.remove(self.lock)
        except FileNotFoundError:
            pass

def write_text_atomic(path: str, text: str, encoding="utf-8"):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(p)):
        with tempfile.NamedTemporaryFile("w", delete=False, encoding=encoding) as tf:
            tf.write(text)
            tmppath = tf.name
        pathlib.Path(tmppath).replace(p)

def append_csv_atomic(path: str, row: dict, fieldnames: list[str]):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(p)):
        write_header = not p.exists()
        with p.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                w.writeheader()
            w.writerow(row)
"""
PATH.write_text(CODE, encoding="utf-8")
print(f"Wrote {PATH}")
