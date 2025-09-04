param([ValidateSet("start","stop")]$Action)

$proj = Split-Path -Parent $MyInvocation.MyCommand.Path
$taskPipe = "Helios-Pipeline-Minutely"
$taskHealth = "Helios-Health-5min"

function Start-Watcher {
  $job = Get-Job -Name "helios-watcher" -ErrorAction SilentlyContinue
  if ($job -and $job.State -eq "Running") { return }
  Start-Job -Name "helios-watcher" -ArgumentList $proj -ScriptBlock {
    param($proj)
    $ErrorActionPreference = "SilentlyContinue"
    Set-Location $proj
    . ".\.venv-agent311\Scripts\Activate.ps1"
    while ($true) { try { python ".\tools\notify_on_change.py" } catch {}; Start-Sleep -Seconds 10 }
  } | Out-Null
}

function Stop-Watcher {
  $job = Get-Job -Name "helios-watcher" -ErrorAction SilentlyContinue
  if ($job) { Stop-Job -Id $job.Id -ErrorAction SilentlyContinue; Wait-Job -Id $job.Id -Any -Timeout 5; Remove-Job -Id $job.Id -Force -ErrorAction SilentlyContinue }
}

switch ($Action) {
  "start" {
    schtasks /Change /TN $taskPipe /ENABLE > $null 2>&1
    schtasks /Change /TN $taskHealth /ENABLE > $null 2>&1
    Start-Watcher
    Write-Host "Helios: started (pipeline+watcher+health)"
  }
  "stop" {
    schtasks /Change /TN $taskPipe /DISABLE > $null 2>&1
    schtasks /Change /TN $taskHealth /DISABLE > $null 2>&1
    Stop-Watcher
    Write-Host "Helios: stopped (pipeline+watcher+health)"
  }
}
