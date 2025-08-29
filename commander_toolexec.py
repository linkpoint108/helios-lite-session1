#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
commander_toolexec.py — Helios Tool Executor (direct mode)

- Paste commands at the prompt to execute them.
- Supports either:
    1) Single-line command, e.g.:
       python fetch_btc.py --symbol ETHUSDT --timeout 5
    2) Two-line style:
       Run this command and return stdout/stderr as a code block:
       python fetch_btc.py --loop 3 --count 5 --csv data_probe.csv --json data_probe.json
- Returns stdout/stderr in a Markdown code block with exit code + timing.
- No LLM required. No API key needed.
"""

from __future__ import annotations
import os
import subprocess
import sys
import time

BANNER = "[startup] Commander/Worker (direct) ToolExecutor in ./sandbox_runs\nType a task or 'exit' to quit."

def _extract_command(line: str) -> tuple[bool, str]:
    trigger = "run this command and return stdout/stderr as a code block:"
    L = line.strip()
    if not L:
        return (False, "")
    if L.lower().startswith(trigger):
        return (True, "")
    return (False, L)

def _run_command(cmd: str) -> tuple[int, str, str, float]:
    start = time.time()
    try:
        completed = subprocess.run(
            cmd,
            shell=True,               # cross-platform convenience
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        elapsed = time.time() - start
        out = completed.stdout or ""
        err = completed.stderr or ""
        return completed.returncode, out, err, elapsed
    except FileNotFoundError as e:
        elapsed = time.time() - start
        return 127, "", f"FileNotFoundError: {e}", elapsed
    except Exception as e:
        elapsed = time.time() - start
        return 1, "", f"{type(e).__name__}: {e}", elapsed

def _print_result(cmd: str, rc: int, out: str, err: str, elapsed: float) -> None:
    sys.stdout.write(f"\n=== EXECUTE ===\n$ {cmd}\n")
    sys.stdout.write(f"exit_code: {rc}  elapsed: {elapsed:.3f}s\n")
    sys.stdout.write("```text\n")
    if out:
        sys.stdout.write(out)
        if not out.endswith("\n"):
            sys.stdout.write("\n")
    if err:
        if out:
            sys.stdout.write("\n--- stderr ---\n")
        sys.stdout.write(err)
        if not err.endswith("\n"):
            sys.stdout.write("\n")
    sys.stdout.write("```\n\n")
    sys.stdout.flush()

def main() -> int:
    os.makedirs("sandbox_runs", exist_ok=True)
    print(BANNER)
    while True:
        try:
            line = input("\nTask> ").rstrip("\n")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if not line:
            continue
        if line.strip().lower() in {"exit", "quit"}:
            print("Bye.")
            return 0

        needs_second, cmd = _extract_command(line)
        if needs_second:
            try:
                cmd = input("cmd> ").rstrip("\n")
            except (EOFError, KeyboardInterrupt):
                print()
                return 0

        if not cmd:
            print("No command provided. Try again.")
            continue

        rc, out, err, elapsed = _run_command(cmd)
        _print_result(cmd, rc, out, err, elapsed)

if __name__ == "__main__":
    raise SystemExit(main())
