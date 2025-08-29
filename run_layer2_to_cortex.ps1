param([switch]$VerboseLog=$false)

$ErrorActionPreference = "Stop"
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$log  = Join-Path $proj "logs\pipeline_run.log"

function Write-Stamp([string]$msg) {
  $ts = (Get-Date).ToUniversalTime().ToString("s") + "Z"
  $line = "[$ts] $msg"
  if ($VerboseLog) { Write-Host $line }
  Add-Content -Path $log -Value $line -Encoding UTF8
}

try {
  Set-Location $proj
  . .\.venv-agent311\Scripts\Activate.ps1

  Write-Stamp "pipeline:start"
  python layer2_log.py        2>&1 | Tee-Object -FilePath $log -Append
  python layer3_cortex.py     2>&1 | Tee-Object -FilePath $log -Append
  python notify_on_change.py  2>&1 | Tee-Object -FilePath $log -Append
  Write-Stamp "pipeline:ok"
}
catch {
  Write-Stamp ("pipeline:error " + $_.Exception.Message)
  throw
}
