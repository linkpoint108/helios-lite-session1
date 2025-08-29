Get-CimInstance Win32_Process |
  Where-Object { $_.Name -match "python|pythonw" -and $_.CommandLine -match "queue_worker\.py" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
"stopped queue workers" | Write-Host
