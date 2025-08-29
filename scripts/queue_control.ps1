param([ValidateSet("start","stop","status","enqueue")]$Action = "status")

# project root = parent of the /scripts folder
$proj = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $proj

$venv_builders = Join-Path $proj ".venv-agent\Scripts\Activate.ps1"
$venv_runtime  = Join-Path $proj ".venv-agent311\Scripts\Activate.ps1"

function Use-Venv($path) {
  if (Test-Path $path) { . $path } else { Write-Warning "Venv not found: $path — using system Python"; }
}

function Start-Worker($name,$grp) {
  $job = Get-Job -Name $name -ErrorAction SilentlyContinue
  if ($job -and $job.State -eq "Running") { return }
  Start-Job -Name $name -ArgumentList @($proj,$grp) -ScriptBlock {
    param($proj,$grp)
    Set-Location $proj
    $venv = Join-Path $proj ".venv-agent\Scripts\Activate.ps1"
    if (Test-Path $venv) { . $venv }
    python (Join-Path $proj "tools\queue_worker.py") $grp
  } | Out-Null
}

switch ($Action) {
  "start" {
    Start-Worker "queue-A" "A"
    Start-Worker "queue-B" "B"
    Start-Worker "queue-C" "C"
    Write-Host "Queue workers started (A/B/C)."
  }
  "stop" {
    Get-Job queue-A,queue-B,queue-C -ErrorAction SilentlyContinue | ForEach-Object {
      Stop-Job -Id $_.Id -ErrorAction SilentlyContinue
      Wait-Job -Id $_.Id -Any -Timeout 5
      Remove-Job -Id $_.Id -Force -ErrorAction SilentlyContinue
    }
    Write-Host "Queue workers stopped."
  }
  "status" {
    Write-Host "Queue worker jobs:"
    Get-Job queue-A,queue-B,queue-C -ErrorAction SilentlyContinue | Format-Table Id,Name,State
  }
  "enqueue" {
    Use-Venv $venv_runtime   # use the runtime venv to run the seeders
    python (Join-Path $proj "builder\inboxC\C17_queue_init_db.py")
    python (Join-Path $proj "builder\inboxC\C18_queue_enqueue_backlog.py")
    Write-Host "Enqueue complete."
  }
}
