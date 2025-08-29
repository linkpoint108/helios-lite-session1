$proj = Split-Path -Parent $MyInvocation.MyCommand.Path
$names = @("builder-A-L12","builder-B-L34","builder-C-L56")
foreach ($n in $names) {
  $job = Get-Job -Name $n -ErrorAction SilentlyContinue
  if (-not $job -or $job.State -ne "Running") {
    Write-Host "Watchdog: restarting $n"
    switch ($n) {
      "builder-A-L12" { Start-Job -Name $n -ArgumentList @($proj,"$proj\builder\inboxA","$proj\builder\doneA","$proj\builder\failedA") -ScriptBlock {
          param($proj,$inbox,$done,$failed)
          $ErrorActionPreference="SilentlyContinue"; Set-Location $proj; . ".\.venv-agent\Scripts\Activate.ps1"
          while ($true) { try { $f = Get-ChildItem $inbox -Filter *.py -File | Sort-Object LastWriteTime | Select-Object -First 1
            if ($f) { $tmp="$($f.FullName).running"; Rename-Item $f.FullName (Split-Path $tmp -Leaf); & python $tmp 2>&1 | Out-Null;
              if ($LASTEXITCODE -eq 0) { Move-Item $tmp (Join-Path $done ((Split-Path $tmp -Leaf) -replace '\.running$','')) -Force }
              else { (Get-Content $tmp -Raw) | Out-Null; Move-Item $tmp (Join-Path $failed ((Split-Path $tmp -Leaf) -replace '\.running$','.py')) -Force } }
            else { Start-Sleep 3 } } catch { Start-Sleep 2 } } } | Out-Null }
      "builder-B-L34" { Start-Job -Name $n -ArgumentList @($proj,"$proj\builder\inboxB","$proj\builder\doneB","$proj\builder\failedB") -ScriptBlock { param($proj,$inbox,$done,$failed)
          $ErrorActionPreference="SilentlyContinue"; Set-Location $proj; . ".\.venv-agent\Scripts\Activate.ps1"
          while ($true) { try { $f = Get-ChildItem $inbox -Filter *.py -File | Sort-Object LastWriteTime | Select-Object -First 1
            if ($f) { $tmp="$($f.FullName).running"; Rename-Item $f.FullName (Split-Path $tmp -Leaf); & python $tmp 2>&1 | Out-Null;
              if ($LASTEXITCODE -eq 0) { Move-Item $tmp (Join-Path $done ((Split-Path $tmp -Leaf) -replace '\.running$','')) -Force }
              else { (Get-Content $tmp -Raw) | Out-Null; Move-Item $tmp (Join-Path $failed ((Split-Path $tmp -Leaf) -replace '\.running$','.py')) -Force } }
            else { Start-Sleep 3 } } catch { Start-Sleep 2 } } } | Out-Null }
      "builder-C-L56" { Start-Job -Name $n -ArgumentList @($proj,"$proj\builder\inboxC","$proj\builder\doneC","$proj\builder\failedC") -ScriptBlock { param($proj,$inbox,$done,$failed)
          $ErrorActionPreference="SilentlyContinue"; Set-Location $proj; . ".\.venv-agent\Scripts\Activate.ps1"
          while ($true) { try { $f = Get-ChildItem $inbox -Filter *.py -File | Sort-Object LastWriteTime | Select-Object -First 1
            if ($f) { $tmp="$($f.FullName).running"; Rename-Item $f.FullName (Split-Path $tmp -Leaf); & python $tmp 2>&1 | Out-Null;
              if ($LASTEXITCODE -eq 0) { Move-Item $tmp (Join-Path $done ((Split-Path $tmp -Leaf) -replace '\.running$','')) -Force }
              else { (Get-Content $tmp -Raw) | Out-Null; Move-Item $tmp (Join-Path $failed ((Split-Path $tmp -Leaf) -replace '\.running$','.py')) -Force } }
            else { Start-Sleep 3 } } catch { Start-Sleep 2 } } } | Out-Null }
    }
  }
}
