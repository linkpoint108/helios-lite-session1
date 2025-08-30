Add-Type -Namespace Win -Name Native -MemberDefinition @"
  using System;
  using System.Runtime.InteropServices;
  public static class Native {
    [DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
  }
"@
$ES_CONTINUOUS       = 0x80000000
$ES_SYSTEM_REQUIRED  = 0x00000001
$ES_DISPLAY_REQUIRED = 0x00000002  # remove this from the OR below to let the screen turn off
while ($true) {
  [Win.Native]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED ) | Out-Null
  Start-Sleep -Seconds 30
}

