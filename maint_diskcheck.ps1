$drive = Get-PSDrive C
$freeGB = [math]::Round($drive.Free/1GB,2)
$out = "Free space on C: ${freeGB} GB"
$out | Set-Content "$env:TEMP\helios_diskcheck.txt"
if ($freeGB -lt 5) {
  "WARNING: Low disk space ($freeGB GB) on C:" | Set-Content "$proj\reports\disk_warning.txt"
  Write-Warning "Low disk space"
}
