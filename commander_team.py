#!/usr/bin/env python
"""
Helios Commander Team (Coder + Reviewer)
- Paste ONE-LINE specs at the "User>" prompt.
- Team does: generate code (JSON) -> review/fix -> write file -> print Task payload.

Output format (for ToolExecutor / Window C):
>>> SEND TO Task>
Run this command and return stdout/stderr as a code block:
python your_script.py --args ...

Env:
  OPENAI_API_KEY         (required)
  HELIOS_CODER_MODEL     (optional; default: gpt-4o-mini)
  HELIOS_REVIEWER_MODEL  (optional; default: same as coder)
"""

import os, sys, json, re
from typing import Dict

try:
    from openai import OpenAI
except Exception:
    print("[startup] Missing openai package. Install with: pip install openai", file=sys.stderr)
    sys.exit(1)

CODER_MODEL    = os.environ.get("HELIOS_CODER_MODEL", "gpt-4o-mini")
REVIEWER_MODEL = os.environ.get("HELIOS_REVIEWER_MODEL", CODER_MODEL)

BANNER = "[startup] Helios Commander Team. Type a one-line spec. Type 'exit' to quit."

SYSTEM_CODER = """You are the Helios Coder.
Return ONLY a JSON object with exactly these keys:
{"filename":"...", "file_content":"...", "run_command":"..."}
Rules:
- filename: a simple relative name (no directories), Windows-safe.
- file_content: complete, self-contained, runnable. Include argparse with good --help, but DO NOT add a manual --help option (argparse already provides -h/--help).
- Prefer stdlib. If you use pandas, import it and handle ModuleNotFoundError with a clear hint to install.
- Robustness: friendly errors for missing files/columns/insufficient rows; print useful metrics.
- run_command: one-line default command using the generated filename and sensible flags.
- Do not include any extra keys or commentary.
"""

USER_CODER = """Spec:
{spec}

Constraints & quality bar:
- If a CSV path is needed, accept BOTH --file and --input as true aliases (same dest).
- Autodetect a price/close column from common headers (e.g., close, price, last) or last numeric column.
- Use UTF-8-safe IO and clean exit codes (2 for missing/insufficient data).
- Keep CLI helpful and consistent with prior Helios scripts.
"""

SYSTEM_REVIEWER = """You are the Helios Reviewer. You will receive this JSON:
{"filename":"...", "file_content":"...", "run_command":"..."}
Your job:
- Validate JSON has exactly the three keys above.
- Check argparse: DO NOT define a manual --help option (argparse already has it).
- If CSV is expected, ensure --file and --input are true aliases to same dest.
- Ensure robust error handling for missing file/columns/too-few-rows and that messages are friendly.
- Ensure run_command is executable on Windows with the generated filename and correct flags.
- Keep dependencies minimal; if pandas is imported, catch ModuleNotFoundError with a friendly hint.
If issues exist, FIX THEM and return corrected JSON. If all good, return the same JSON.
Return ONLY JSON, no commentary.
"""

def require_api_key():
    if not os.environ.get("OPENAI_API_KEY"):
        print("[error] OPENAI_API_KEY is not set in this window. Set it and restart.", file=sys.stderr)
        sys.exit(1)

def find_json(text: str) -> str:
    # Grab the first JSON object; tolerate fences.
    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not m:
        raise ValueError("Model did not return JSON.")
    return m.group(0)

def ask(messages, model: str) -> Dict:
    client = OpenAI()
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.2,
        max_tokens=8192,
    )
    content = resp.choices[0].message.content
    raw = find_json(content)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON parse error: {e}\nRaw:\n{content}")

def coder(spec: str) -> Dict:
    return ask(
        [
            {"role":"system","content": SYSTEM_CODER},
            {"role":"user","content": USER_CODER.format(spec=spec)},
        ],
        CODER_MODEL,
    )

def reviewer(payload: Dict) -> Dict:
    return ask(
        [
            {"role":"system","content": SYSTEM_REVIEWER},
            {"role":"user","content": json.dumps(payload)},
        ],
        REVIEWER_MODEL,
    )

def safe_filename(name: str) -> str:
    name = name.strip().replace("\\","_").replace("/","_")
    if ".." in name or name.startswith((".", "-")):
        name = "generated_" + name.replace(".","_").replace("-","_")
    return name

def write_file(filename: str, content: str) -> str:
    filename = safe_filename(filename)
    path = os.path.abspath(filename)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)
    return path

def print_task_payload(run_cmd: str):
    print(">>> SEND TO Task>")
    print("Run this command and return stdout/stderr as a code block:")
    print(run_cmd)

def main():
    require_api_key()
    print(BANNER)
    while True:
        try:
            spec = input("User> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[exit] Goodbye.")
            return
        if not spec:
            continue
        if spec.lower() in {"q","quit","exit"}:
            print("[exit] Goodbye.")
            return
        try:
            draft = coder(spec)
            for k in ("filename","file_content","run_command"):
                if k not in draft:
                    raise ValueError(f"Coder output missing key: {k}")

            final = reviewer(draft)
            for k in ("filename","file_content","run_command"):
                if k not in final:
                    raise ValueError(f"Reviewer output missing key: {k}")

            saved = write_file(final["filename"], final["file_content"])
            print(f"[write] File saved: {saved}")
            print_task_payload(final["run_command"])
        except Exception as e:
            print(f"[error] {e}", file=sys.stderr)
            print("[hint] Rephrase the spec and try again.", file=sys.stderr)

if __name__ == "__main__":
    main()
