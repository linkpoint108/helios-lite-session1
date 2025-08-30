param()
$ErrorActionPreference = "Stop"
$proj   = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$py     = Join-Path $proj ".venv-agent\Scripts\python.exe"
$script = Join-Path $proj "rollup_daily.py"
$logd   = Join-Path $proj "logs\runlogs"
New-Item -ItemType Directory -Force -Path $logd | Out-Null
$log    = Join-Path $logd ("rollup_{0}.log" -f (Get-Date -Format 'yyyyMMddTHHmmss'))
$env:HELIOS_PROJ = $proj

$pi = Start-Process -FilePath $py -ArgumentList "`"$script`"" `
      -WorkingDirectory $proj -RedirectStandardOutput $log -RedirectStandardError $log `
      -PassThru -WindowStyle Hidden
$pi.WaitForExit()
exit $pi.ExitCode
