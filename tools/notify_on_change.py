import csv, json, os, pathlib, sys, time, urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOGS = ROOT / "logs"
DECISIONS = LOGS / "decisions.csv"
STATE = LOGS / "last_action.txt"
WATCHLOG = LOGS / "watcher.log"

TEAMS = os.environ.get("HELIOS_TEAMS_WEBHOOK", "").strip()
SLACK = os.environ.get("HELIOS_SLACK_WEBHOOK", "").strip()

def write_log(msg: str):
    t = datetime.now(timezone.utc).isoformat()
    with WATCHLOG.open("a", encoding="utf-8", errors="ignore") as f:
        f.write(f"{t} | {msg}\n")

def http_post(url: str, payload: dict):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            r.read()
        return True
    except Exception as e:
        write_log(f"notify_error {e!r}")
        return False

def notify(action: str, z: str = "", conf: str = "", reason: str = ""):
    title = f"Helios Decision: {action}"
    text  = f"Action: {action}\nZ: {z}\nConfidence: {conf}\nReason: {reason}"
    ok = False
    if TEAMS:
        ok |= http_post(TEAMS, {"@type":"MessageCard","@context":"http://schema.org/extensions","summary":title,"themeColor":"0076D7","title":title,"text":text})
    if SLACK:
        ok |= http_post(SLACK, {"text": f"*{title}*\n{text}"})
    if not (TEAMS or SLACK):
        write_log("notify_skip: no webhook configured")
    else:
        write_log("notify_ok" if ok else "notify_fail")

def last_row():
    if not DECISIONS.exists(): return {}
    rows = list(csv.DictReader(DECISIONS.open("r", encoding="utf-8", errors="ignore")))
    return rows[-1] if rows else {}

def last_action():
    r = last_row()
    return r.get("action","").strip(), r

def load_state():
    return STATE.read_text(encoding="utf-8", errors="ignore").strip() if STATE.exists() else ""

def save_state(action: str):
    STATE.write_text(action or "", encoding="utf-8")

def main():
    write_log("watcher:start")
    prev = load_state()
    while True:
        try:
            cur, row = last_action()
            if cur and cur != prev:
                write_log(f"action_change {prev} -> {cur}")
                save_state(cur)
                notify(cur, z=row.get("z",""), conf=row.get("confidence",""), reason=row.get("reason",""))
                prev = cur
        except Exception as e:
            write_log(f"ERROR {e!r}")
        time.sleep(10)

if __name__ == "__main__":
    main()
