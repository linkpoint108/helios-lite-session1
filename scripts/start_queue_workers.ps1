param([string[]]$Names = @("A","B","C"))

$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$pyw  = "$proj\.venv-agent\Scripts\pythonw.exe"

foreach ($n in $Names) {
  $args = "`"$proj\tools\worker_launcher.py`" `"$n`""
  try {
    Start-Process -FilePath $pyw -ArgumentList $args -WorkingDirectory $proj
    Write-Host ("started worker {0}" -f $n)
  } catch {
    Write-Warning ("failed to start worker {0}: {1}" -f $n, $_.Exception.Message)
  }
}
