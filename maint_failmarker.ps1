param([string]$msg="Generic failure")
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$alerts = Join-Path $proj "reports\alerts"
New-Item -ItemType Directory -Force -Path $alerts | Out-Null
$ts = Get-Date -Format "yyyyMMddTHHmmss"
$alert = Join-Path $alerts ("FAIL_" + $ts + ".txt")
$msg | Set-Content $alert -Encoding UTF8
Write-Warning "Helios failure marker written: $alert"
