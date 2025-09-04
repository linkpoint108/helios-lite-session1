param(
  [string]$Inbox = ".\builder\inbox1",
  [string]$Name  = "builder1"
)
$ErrorActionPreference = "Stop"
$proj  = Split-Path -Path $MyInvocation.MyCommand.Path -Parent | Split-Path -Parent
$inbox = Join-Path $proj $Inbox
$proc  = Join-Path $proj "builder\processed"
$fail  = Join-Path $proj "builder\failed"
$log   = Join-Path $proj "builder\logs\$Name.log"
New-Item -ItemType Directory -Force -Path $inbox,$proc,$fail,(Split-Path $log -Parent) | Out-Null
Set-Location $proj
. .\.venv-agent311\Scripts\Activate.ps1
function Stamp([string]$msg){ $ts=(Get-Date).ToUniversalTime().ToString("s")+'Z'; Add-Content -Path $log -Value "[$ts] $msg" -Encoding UTF8 }
Stamp "[$Name] started; watching $Inbox"
while ($true) {
  try {
    $files = Get-ChildItem $inbox -Filter *.jsonl -File | Sort-Object LastWriteTime
    foreach ($f in $files) {
      Stamp "[$Name] processing $($f.Name)"
      $r = & python ".\builder\code_builder.py" $f.FullName 2>&1
      $r | Add-Content -Path $log -Encoding UTF8
      if ($LASTEXITCODE -eq 0) { Move-Item $f.FullName (Join-Path $proc $f.Name) -Force; Stamp "[$Name] ok -> $($f.Name)" }
      else { Move-Item $f.FullName (Join-Path $fail $f.Name) -Force; Stamp "[$Name] fail -> $($f.Name) exit=$LASTEXITCODE" }
    }
  } catch { Stamp "[$Name] error: $($_.Exception.Message)" }
  Start-Sleep -Seconds 2
}
