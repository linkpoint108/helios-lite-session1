$ErrorActionPreference = "Stop"
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$py   = "$proj\.venv-agent311\Scripts\python.exe"
Set-Location $proj

# Freeze runtime deps
& $py -m pip freeze | Set-Content "$proj\requirements.lock.txt"

# Health snapshot
$health = [ordered]@{
  ts_local = (Get-Date).ToString("s")
  ts_utc   = (Get-Date).ToUniversalTime().ToString("s")
  last_minutely_commit = (git log -1 --pretty=format:'%h %cI %s')
  decisions_exists = Test-Path "$proj\logs\decisions.csv"
  daily_count = (Get-ChildItem "$proj\logs\daily" -Filter "*_decisions.csv" -ErrorAction SilentlyContinue | Measure-Object).Count
  reports_count = (Get-ChildItem "$proj\reports" -File -ErrorAction SilentlyContinue | Measure-Object).Count
}
$health | ConvertTo-Json -Depth 4 | Set-Content "$proj\reports\health_snapshot.json"

# Tag (safe: tag name by date; ignore errors if exists)
$tag = "nightly_" + (Get-Date -Format "yyyyMMdd")
try { git tag -a $tag -m "Nightly snapshot $tag" } catch {}

# Commit snapshot artifacts if changed
$dirty = git status --porcelain
if ($dirty) { git add -A; git commit -m "nightly snapshot :: $(Get-Date -Format s)" }
