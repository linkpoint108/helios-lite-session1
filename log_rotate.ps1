$proj  = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$logs  = Join-Path $proj "logs"
$stamp = Get-Date -Format "yyyyMMdd"

function Rotate($name){
  $path = Join-Path $logs $name
  if (Test-Path $path) {
    $archive = Join-Path $logs "$stamp-$name"
    Copy-Item $path $archive -Force
    Clear-Content $path -ErrorAction SilentlyContinue
  }
}

Rotate "pipeline_run.log"
Rotate "health_check.log"
Rotate "watcher.log"
Rotate "layer2_decisions.csv"
Rotate "cortex_decisions.csv"
