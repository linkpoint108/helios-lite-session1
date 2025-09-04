Set sh = CreateObject("WScript.Shell")
cmd = """C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\.venv-agent\Scripts\pythonw.exe"" ""C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\tools\worker_guard.py"""
sh.Run cmd, 0, False
