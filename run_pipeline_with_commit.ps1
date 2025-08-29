$ErrorActionPreference = "Stop"
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$py   = "$proj\.venv-agent311\Scripts\pythonw.exe"  # windowless
$runlogDir = Join-Path $proj "logs\runlogs"
New-Item -ItemType Directory -Force -Path $runlogDir | Out-Null

# Concurrency lock (Global Mutex)
$mutex = New-Object System.Threading.Mutex($false, "Global\HeliosPipelineLock")
if (-not $mutex.WaitOne(0)) { exit 0 }

try {
    Set-Location $proj
    $ts = (Get-Date).ToString("yyyyMMddTHHmmssK").Replace(":","")
    $log = Join-Path $runlogDir "pipeline_$ts.log"

    # Run the pipeline and capture output to file
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $py
    $psi.Arguments = "-m helios.pipeline"
    $psi.WorkingDirectory = $proj
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError  = $true
    $psi.UseShellExecute = $false
    $p = New-Object System.Diagnostics.Process
    $p.StartInfo = $psi
    [void]$p.Start()
    $out = $p.StandardOutput.ReadToEnd()
    $err = $p.StandardError.ReadToEnd()
    $p.WaitForExit()
    ($out + "`n" + $err) | Set-Content -Encoding UTF8 $log

    $code = $p.ExitCode
    if ($code -eq 0) {
        # Build commit message with decisions row count
        $decisions = Join-Path $proj "logs\decisions.csv"
        $rows = 0
        if (Test-Path $decisions) {
            try {
                $rows = (Get-Content $decisions | Measure-Object -Line).Lines - 1
                if ($rows -lt 0) { $rows = 0 }
            } catch { $rows = 0 }
        }
        $msg = "pipeline OK (rows: $rows)"

        # DIRECT invoke (no new powershell.exe window)
        & (Join-Path $proj "git_autocommit.ps1") -msg $msg | Out-Null

        # Heartbeat (no new powershell.exe)
        $lc = (git log -1 --pretty=format:'%h %cI %s' 2>$null); if (-not $lc) { $lc = "none" }
        $hb = Join-Path $proj "reports\heartbeat.json"
        $hbObj = [ordered]@{
          ts_local    = (Get-Date).ToString("s")
          ts_utc      = (Get-Date).ToUniversalTime().ToString("s")
          last_commit = $lc
        }
        $hbObj | ConvertTo-Json -Depth 4 | Set-Content $hb -Encoding UTF8

        exit 0
    } else {
        # On failure, write a marker without spawning a new pwsh
        if (Test-Path (Join-Path $proj "maint_failmarker.ps1")) {
          & (Join-Path $proj "maint_failmarker.ps1") -msg "pipeline failure $ts" | Out-Null
        }
        exit $code
    }
}
finally {
    if ($mutex) { $mutex.ReleaseMutex(); $mutex.Dispose() }
}
