from __future__ import annotations
import os, smtplib, ssl, requests
from email.message import EmailMessage

def send_email(cfg, subject: str, body: str):
    host = cfg["email"]["smtp_host"]; port = int(cfg["email"]["smtp_port"])
    use_tls = bool(cfg["email"]["use_tls"])
    from_addr = cfg["email"]["from_addr"]; to_addrs = cfg["email"]["to_addrs"]
    user = os.getenv("HELIOS_SMTP_USER",""); pwd = os.getenv("HELIOS_SMTP_PASS","")
    if not (user and pwd): return "Email skipped (missing creds)"
    msg = EmailMessage(); msg["Subject"]=subject; msg["From"]=from_addr; msg["To"]=", ".join(to_addrs); msg.set_content(body)
    if use_tls:
        ctx = ssl.create_default_context()
        with smtplib.SMTP(host, port) as s: s.starttls(context=ctx); s.login(user,pwd); s.send_message(msg)
    else:
        with smtplib.SMTP(host, port) as s: s.login(user,pwd); s.send_message(msg)
    return "Email sent"

def send_teams(cfg, title: str, text: str):
    url = cfg["teams"]["webhook_url"]
    if not url: return "Teams skipped (no webhook)"
    r = requests.post(url, json={"@type":"MessageCard","@context":"http://schema.org/extensions","summary":title,"themeColor":"0076D7","title":title,"text":text}, timeout=10)
    return f"Teams {r.status_code}"
