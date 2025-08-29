$ErrorActionPreference = "Stop"
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$pyw  = "$proj\.venv-agent311\Scripts\pythonw.exe"
$logD = Join-Path $proj "logs\runlogs"
New-Item -ItemType Directory -Force -Path $logD | Out-Null
$ts = (Get-Date).ToString("yyyyMMddTHHmmss").Replace(":","")
$log = Join-Path $logD "perf_$ts.log"

try {
  Set-Location $proj
  & $pyw "$proj\perf\compute_equity.py" *>> $log
  & $pyw "$proj\perf\plot_equity.py" *>> $log
  & $pyw "$proj\perf\variant_breakdown.py" *>> $log
  "OK $ts" | Add-Content $log
  exit 0
}
catch {
  $_ | Out-String | Add-Content $log
  if (Test-Path (Join-Path $proj "maint_failmarker.ps1")) {
    & (Join-Path $proj "maint_failmarker.ps1") -msg "perf runner failure $ts" | Out-Null
  }
  exit 1
}
