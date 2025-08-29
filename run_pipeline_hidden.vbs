Set sh = CreateObject("WScript.Shell")
' Launch hidden (0), do NOT wait (False)
sh.Run "powershell -NoProfile -ExecutionPolicy Bypass -File ""C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub\run_pipeline_with_commit.ps1""", 0, False
