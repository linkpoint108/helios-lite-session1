param([int]$Days=7)
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
$runlogs = Join-Path $proj "logs\runlogs"
$daily   = Join-Path $proj "logs\daily"
New-Item -ItemType Directory -Force -Path $runlogs,$daily | Out-Null

# Purge old runlogs
Get-ChildItem $runlogs -File -ErrorAction SilentlyContinue |
  Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$Days) } |
  Remove-Item -Force -ErrorAction SilentlyContinue

# Zip old daily CSVs into monthly archives
$groups = Get-ChildItem $daily -Filter "*_decisions.csv" -File -ErrorAction SilentlyContinue |
  Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$Days) } |
  Group-Object { $_.LastWriteTime.ToString("yyyy-MM") }

foreach ($g in $groups) {
  $month = $g.Name
  $zip = Join-Path $daily ("archive_" + $month + ".zip")
  if (Test-Path $zip) { Remove-Item $zip -Force }
  Add-Type -AssemblyName 'System.IO.Compression.FileSystem'
  [System.IO.Compression.ZipFile]::Open($zip, 'Create').Dispose()
  $zipObj = [System.IO.Compression.ZipFile]::Open($zip, 'Update')
  foreach ($f in $g.Group) {
    [System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zipObj, $f.FullName, $f.Name)
    Remove-Item $f.FullName -Force
  }
  $zipObj.Dispose()
}
