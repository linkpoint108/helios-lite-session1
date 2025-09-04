from __future__ import annotations
import json, base64
from pathlib import Path

def apply_tasks(queue_file: str):
    q = Path(queue_file)
    if not q.exists():
        print(f"No queue at {q}"); return
    for line in q.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        task = json.loads(line)
        path = Path(task["path"]); content = task["content"]
        mode = task.get("mode","text")
        path.parent.mkdir(parents=True, exist_ok=True)
        if mode == "base64":
            data = base64.b64decode(content.encode("utf-8"))
            path.write_bytes(data)
        else:
            path.write_text(content, encoding="utf-8")
        print(f"Wrote {path}")

if __name__ == "__main__":
    import sys
    apply_tasks(sys.argv[1] if len(sys.argv)>1 else "builder\\queue.jsonl")
