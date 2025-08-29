param([ValidateSet("LONG","SHORT","FLAT")][string]$Action = "LONG")

New-Item -ItemType Directory -Force logs | Out-Null
$ts = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
$p  = ".\logs\layer2_decisions.csv"

if (!(Test-Path $p) -or (Get-Item $p).Length -eq 0) {
  "ts_utc,action" | Out-File -Encoding utf8 $p
}
Add-Content -Encoding utf8 $p ("{0},{1}" -f $ts, $Action)

python .\layer3_cortex_stub.py
