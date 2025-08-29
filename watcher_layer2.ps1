param([switch]$RunOnce=$false)
$ErrorActionPreference = "Stop"
$proj   = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$target = Join-Path $proj "logs\layer2_decisions.csv"
$log    = Join-Path $proj "logs\watcher.log"

function Stamp([string]$msg){
  $ts = (Get-Date).ToUniversalTime().ToString("s") + "Z"
  Add-Content -Path $log -Value "[$ts] $msg" -Encoding UTF8
}

Set-Location $proj
. .\.venv-agent311\Scripts\Activate.ps1

# Use MessageData to pass vars into the event action
$action = {
  $p = $event.MessageData.proj
  $l = $event.MessageData.log
  try {
    & python (Join-Path $p "layer3_cortex.py") 2>&1 | Tee-Object -FilePath $l -Append
    & python (Join-Path $p "notify_on_change.py") 2>&1 | Tee-Object -FilePath $l -Append
    $ts = (Get-Date).ToUniversalTime().ToString("s") + "Z"
    Add-Content -Path $l -Value "[$ts] watcher:ok" -Encoding UTF8
  } catch {
    $ts = (Get-Date).ToUniversalTime().ToString("s") + "Z"
    Add-Content -Path $l -Value "[$ts] watcher:error $($_.Exception.Message)" -Encoding UTF8
  }
}

# Run once at start if the file exists
if (Test-Path $target) {
  & python .\layer3_cortex.py 2>&1 | Tee-Object -FilePath $log -Append
  & python .\notify_on_change.py 2>&1 | Tee-Object -FilePath $log -Append
}

if ($RunOnce) { exit 0 }

# Watch for changes/creates
$fsw = New-Object IO.FileSystemWatcher (Split-Path $target), (Split-Path $target -Leaf)
$fsw.IncludeSubdirectories = $false
$fsw.EnableRaisingEvents = $true

Register-ObjectEvent -InputObject $fsw -EventName Changed -Action $action -MessageData @{proj=$proj;log=$log} | Out-Null
Register-ObjectEvent -InputObject $fsw -EventName Created -Action $action -MessageData @{proj=$proj;log=$log} | Out-Null

Stamp "watcher:started"
while ($true) { Start-Sleep -Seconds 2 }
