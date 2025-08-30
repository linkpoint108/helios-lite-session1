$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$py   = "$proj\.venv-agent\Scripts\python.exe"
Start-Process -FilePath $py -ArgumentList "`"$proj\tools\worker_guard.py`"" -WindowStyle Hidden -Wait
