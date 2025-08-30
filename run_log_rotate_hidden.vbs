Set sh = CreateObject("WScript.Shell")
cmd = "powershell -NoProfile -ExecutionPolicy Bypass -File ""C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\run_log_rotate.ps1"""
sh.Run cmd, 0, False
