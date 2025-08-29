$path="logs\layer2_decisions.csv"
$last="" 
while ($true) { 
  if (Test-Path $path) { 
    $c = Get-Content $path -Raw 
    if ($c -ne $last -and $c.Trim().Length -gt 0) { 
      $last = $c 
      python layer3_cortex_stub.py 
    } 
  } 
  Start-Sleep -Seconds 10 
} 
