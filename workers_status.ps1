param([int]$Minutes=30)

$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$now  = Get-Date
Write-Host "== Helios Workers Status @ $now ==" -ForegroundColor Cyan

# 1) Schedulers (task result + last/next run)
"--- Schedulers ---"
$names = @("Helios-Pipeline-Minutely","Helios-Perf-Hourly","Helios-Daily-Rollup")
foreach ($n in $names) {
  try {
    $info = schtasks /Query /TN $n /V /FO LIST
    $lastRes = ($info | Select-String "Last Run Result").ToString().Split(":")[-1].Trim()
    $lastRun = ($info | Select-String "Last Run Time").ToString().Split(":")[-1].Trim()
    $nextRun = ($info | Select-String "Next Run Time").ToString().Split(":")[-1].Trim()
    "{0,-26}  Last={1,-18}  Next={2,-18}  Result={3}" -f $n,$lastRun,$nextRun,$lastRes
  } catch { "{0,-26}  <not found>" -f $n }
}

# 2) Heartbeat recency
"`n--- Heartbeat ---"
$hb = Join-Path $proj "reports\heartbeat.json"
if (Test-Path $hb) {
  $j = Get-Content $hb | ConvertFrom-Json
  $ts = Get-Date $j.ts_local
  $age = [int]((New-TimeSpan -Start $ts -End $now).TotalMinutes)
  "last: $($j.ts_local)  (age: ${age}m)  last_commit: $($j.last_commit)"
} else { "no heartbeat.json yet" }

# 3) Latest runlogs in last $Minutes min
"`n--- Recent runlogs (last $Minutes min) ---"
$cut = $now.AddMinutes(-$Minutes)
Get-ChildItem "$proj\logs\runlogs" -File -ErrorAction SilentlyContinue |
  Where-Object { $_.LastWriteTime -ge $cut } |
  Sort-Object LastWriteTime -Desc |
  Select-Object -First 6 Name,Length,LastWriteTime |
  Format-Table -AutoSize

# 4) Worker processes (from this project)
"`n--- Worker processes (wscript/python) ---"
Get-CimInstance Win32_Process |
  Where-Object { $_.CommandLine -match 'helios-lite-session1\\agent_hub' -and ($_.Name -match 'wscript|pythonw|python') } |
  Select-Object ProcessId, Name, @{n='Started';e={$_.CreationDate}}, CommandLine |
  Format-Table -Wrap

# 5) Latest artifacts in reports
"`n--- Recent reports ---"
Get-ChildItem "$proj\reports" -File -ErrorAction SilentlyContinue |
  Sort-Object LastWriteTime -Desc | Select-Object -First 6 Name,Length,LastWriteTime |
  Format-Table -AutoSize
