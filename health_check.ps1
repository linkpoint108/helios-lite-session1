$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$log  = Join-Path $proj "logs\health_check.log"
$now  = Get-Date
$cut  = $now.AddMinutes(-3)

function Stamp($msg){
  $ts = (Get-Date).ToUniversalTime().ToString("s") + "Z"
  Add-Content -Path $log -Value "[$ts] $msg" -Encoding UTF8
}

function Parse-Iso8601([string]$s){
  # Accept: 2025-08-29T10:33:04Z  or 2025-08-29T10:33:04.123Z  or with offsets like +10:00
  try {
    return [System.DateTimeOffset]::Parse($s).UtcDateTime
  } catch {
    try {
      return [System.DateTimeOffset]::ParseExact($s, "yyyy-MM-ddTHH:mm:ss'Z'", $null).UtcDateTime
    } catch {
      try {
        return [System.DateTimeOffset]::ParseExact($s, "yyyy-MM-ddTHH:mm:ss.fff'Z'", $null).UtcDateTime
      } catch {
        throw "Unparseable time: $s"
      }
    }
  }
}

try {
  $pipePath = Join-Path $proj "logs\pipeline_run.log"
  if (-not (Test-Path $pipePath)) { Stamp "ALERT: pipeline_run.log missing"; exit 1 }
  $pipeLog = Get-Content $pipePath -Tail 300 -ErrorAction Stop

  # Find the last [<iso>] pipeline:ok
  $okLine = $pipeLog | Where-Object { $_ -match '^\[(?<ts>[^]]+)\]\s+pipeline:ok' } | Select-Object -Last 1
  if (-not $okLine) { Stamp "ALERT: no recent pipeline:ok"; exit 2 }
  $okTs = [regex]::Match($okLine, '^\[(?<ts>[^]]+)\]').Groups['ts'].Value
  $okTime = Parse-Iso8601 $okTs
  if ($okTime -lt $cut.ToUniversalTime()) { Stamp "ALERT: pipeline stale (last ok: $okTs)"; exit 3 }

  $cortexCsv = Join-Path $proj "logs\cortex_decisions.csv"
  if (-not (Test-Path $cortexCsv)) { Stamp "ALERT: cortex_decisions.csv missing"; exit 4 }
  $cortex = Import-Csv $cortexCsv | Select-Object -Last 1
  if (-not $cortex) { Stamp "ALERT: empty cortex_decisions.csv"; exit 5 }

  $rowTime = Parse-Iso8601 $cortex.ts_utc
  if ($rowTime -lt $cut.ToUniversalTime()) { Stamp "ALERT: cortex row stale ($($cortex.ts_utc))"; exit 6 }

  Stamp "health:ok"
} catch {
  Stamp ("health:error " + $_.Exception.Message); exit 10
}
