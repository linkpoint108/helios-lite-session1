#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
commander_agent.py — Boss-Mode Commander (single-paste)

What this is:
- A minimal, reliable commander console with a SINGLE confirmation step.
- No more "paste the same task again".
- Prints clear instructions and routes each task once per Enter.

What it does today:
- Accepts a natural-language task or a literal command.
- If the task starts with "Run this command..." it extracts the next line as the command.
- Otherwise it treats the whole input line as the command.
- It prints a clean "Task accepted" echo so you can paste the command into the ToolExecutor (Window C at Task>).

Why this design:
- Your ToolExecutor (commander_toolexec.py) is now the stable runner.
- This Commander keeps the UX tight and future-proofs us to insert AutoGen/LangChain later without changing your flow.

Usage:
  Window B:
    python commander_agent.py
    User> Run this command and return stdout/stderr as a code block:
    User> python fetch_btc.py --symbol ETHUSDT --timeout 5

  Window C (ToolExecutor already running at Task>):
    (Paste exactly what Commander prints under ">>> SEND TO Task>")

Later:
- We can swap the planner with AutoGen team (Coder/Reviewer) and let Commander talk to ToolExecutor over a queue/IPC.
"""

from __future__ import annotations
import sys
import textwrap

BANNER = """[startup] Helios Commander (single-paste)
Windows:
  A = Admin PS (optional)
  B = Commander (this console)
  C = ToolExecutor (Task>)

How to use:
  1) At 'User>' type ONE of these:
     a) Two-line style:
        Run this command and return stdout/stderr as a code block:
        python <whatever you want to run>
     b) Direct command (one line):
        python <whatever you want to run>
  2) Commander will print a clean payload to paste into Window C at Task>.
Type 'exit' to quit.
"""

TRIGGER = "run this command and return stdout/stderr as a code block:"

def main() -> int:
    print(BANNER)
    pending_two_line = False
    first_line_seen = ""

    while True:
        try:
            line = input("User> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if not line:
            continue

        L = line.strip()
        if L.lower() in {"exit", "quit"}:
            print("Bye.")
            return 0

        # Mode A: user typed the trigger. Next line is the command.
        if L.lower().startswith(TRIGGER):
            pending_two_line = True
            first_line_seen = L
            print("OK. Now paste the command to execute.")
            continue

        if pending_two_line:
            cmd = L
            pending_two_line = False
            print("\nTask accepted.\n")
            print(">>> SEND TO Task>")
            print(first_line_seen)
            print(cmd)
            print()
            # Reset for next input
            first_line_seen = ""
            continue

        # Mode B: user typed a one-line command directly (no trigger).
        # We’ll format it into the 2-line payload the ToolExecutor supports.
        cmd = L
        print("\nTask accepted.\n")
        print(">>> SEND TO Task>")
        print("Run this command and return stdout/stderr as a code block:")
        print(cmd)
        print()

if __name__ == "__main__":
    raise SystemExit(main())
