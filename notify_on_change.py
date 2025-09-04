from __future__ import annotations
import os, sys, csv, json
from pathlib import Path
from datetime import datetime, timezone
import smtplib, ssl
import requests
from email.message import EmailMessage
import pandas as pd
from config_loader import load_config

def _tail_two(csv_path: Path):
    if not csv_path.exists(): return None, None
    df = pd.read_csv(csv_path)
    if len(df) == 0: return None, None
    if len(df) == 1: return df.iloc[-1].to_dict(), None
    return df.iloc[-1].to_dict(), df.iloc[-2].to_dict()

def send_email(cfg, subject: str, body: str):
    host = cfg["email"]["smtp_host"]; port = int(cfg["email"]["smtp_port"])
    use_tls = bool(cfg["email"]["use_tls"])
    from_addr = cfg["email"]["from_addr"]
    to_addrs = cfg["email"]["to_addrs"]

    user = os.getenv("HELIOS_SMTP_USER", "")
    pwd  = os.getenv("HELIOS_SMTP_PASS", "")

    if not (user and pwd):
        print("Email: skipped (missing HELIOS_SMTP_USER/HELIOS_SMTP_PASS)")
        return

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = ", ".join(to_addrs)
    msg.set_content(body)

    if use_tls:
        ctx = ssl.create_default_context()
        with smtplib.SMTP(host, port) as s:
            s.starttls(context=ctx)
            s.login(user, pwd)
            s.send_message(msg)
    else:
        with smtplib.SMTP(host, port) as s:
            s.login(user, pwd)
            s.send_message(msg)
    print("Email: sent")

def send_teams(cfg, title: str, text: str):
    url = cfg["teams"]["webhook_url"]
    if not url:
        print("Teams: skipped (no webhook_url)")
        return
    card = {
        "@type": "MessageCard",
        "@context": "http://schema.org/extensions",
        "summary": title,
        "themeColor": "0076D7",
        "title": title,
        "text": text
    }
    try:
        r = requests.post(url, json=card, timeout=10)
        print(f"Teams: {r.status_code}")
    except Exception as e:
        print(f"Teams: error {e}")

def main():
    cfg = load_config()
    if not (cfg["notifications"]["enable_email"] or cfg["notifications"]["enable_teams"]):
        print("Notifications disabled in config.")
        return

    cortex_csv = Path(cfg["paths"]["cortex_decisions"])
    last, prev = _tail_two(cortex_csv)
    if last is None:
        print("No cortex decisions yet.")
        return

    last_dec = str(last.get("final_decision","")).upper()
    prev_dec = str(prev.get("final_decision","")).upper() if prev else ""

    # notify only on change or first decision
    if prev is None or last_dec != prev_dec:
        price = last.get("price")
        conf  = last.get("confidence")
        ts    = last.get("ts_utc")
        reason= last.get("reason","")
        title = f"Helios decision: {last_dec}"
        body  = f"{ts}\nprice={price}\nconfidence={conf}\nreason={reason}"
        if cfg["notifications"]["enable_email"]:
            send_email(cfg, title, body)
        if cfg["notifications"]["enable_teams"]:
            send_teams(cfg, title, body)
        print("Notification: dispatched")
    else:
        print("No change -> no notification")

if __name__ == "__main__":
    main()
