# Kills any new powershell.exe spawned in the interactive session.
# Reversible: stop with Unregister-Event and exit this script.
$ErrorActionPreference = "SilentlyContinue"

$action = {
  try {
    $e = $Event.SourceEventArgs.NewEvent
    if ($e.ProcessName -ieq 'powershell.exe') {
      $pid = [int]$e.ProcessID
      # avoid killing THIS guard (not powershell.exe anyway) and services
      $p = Get-Process -Id $pid -ErrorAction SilentlyContinue
      if ($p -and $p.MainWindowHandle -ne 0) {  # only kill visible consoles
        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
      }
    }
  } catch {}
}

$ev = Register-WmiEvent -Class Win32_ProcessStartTrace -Action $action -ErrorAction SilentlyContinue

# Sit quietly; keep the handler alive. Exit with Ctrl+C or kill the host.
while ($true) { Start-Sleep -Seconds 1 }
