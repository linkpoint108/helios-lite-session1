param()
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$pyb  = "$proj\.venv-agent\Scripts\pythonw.exe"
$log  = Join-Path $proj ("logs\runlogs\queue_backfill_{0}.log" -f (Get-Date -Format "yyyyMMddTHHmmss"))
$cmd  = "`"$pyb`" `"$proj\tools\enqueue_from_inbox.py`" *>> `"$log`""
Start-Process -FilePath powershell.exe -ArgumentList "-NoProfile","-ExecutionPolicy","Bypass","-Command",$cmd -WindowStyle Hidden
