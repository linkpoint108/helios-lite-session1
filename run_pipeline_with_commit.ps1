$ErrorActionPreference = "Stop"
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$py   = "$proj\.venv-agent311\Scripts\python.exe"
$runlogDir = Join-Path $proj "logs\runlogs"
New-Item -ItemType Directory -Force -Path $runlogDir | Out-Null

# Concurrency lock (Global Mutex)
$mutex = New-Object System.Threading.Mutex($false, "Global\HeliosPipelineLock")
if (-not $mutex.WaitOne(0)) {
    Write-Host "Another run is active. Exiting."
    exit 0
}

try {
    Set-Location $proj
    $ts = (Get-Date).ToString("yyyyMMddTHHmmssK").Replace(":","")
    $log = Join-Path $runlogDir "pipeline_$ts.log"

    # Capture output to file while streaming to console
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

    $stdOut = $p.StandardOutput.ReadToEndAsync()
    $stdErr = $p.StandardError.ReadToEndAsync()
    $p.WaitForExit()

    $out = $stdOut.GetAwaiter().GetResult()
    $err = $stdErr.GetAwaiter().GetResult()
    ($out + "`n" + $err) | Set-Content -Encoding UTF8 $log
    Write-Host $out
    if ($err) { Write-Warning $err }

    $code = $p.ExitCode
    if ($code -eq 0) {
        $decisions = Join-Path $proj "logs\decisions.csv"
        $rows = 0
        if (Test-Path $decisions) {
            try {
                $rows = (Get-Content $decisions | Measure-Object -Line).Lines - 1
                if ($rows -lt 0) { $rows = 0 }
            } catch { $rows = 0 }
        }
        $msg = "pipeline OK (rows: $rows)"
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $proj "git_autocommit.ps1") -msg $msg
        exit $LASTEXITCODE
    } else {
        Write-Host "Pipeline failed with exit code $code — skipping commit."
        exit $code
    }
}
finally {
    if ($mutex) { $mutex.ReleaseMutex(); $mutex.Dispose() }
}
