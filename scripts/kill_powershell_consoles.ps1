Add-Type -Namespace Win32 -Name Native -MemberDefinition @"
    using System;
    using System.Runtime.InteropServices;
    public static class User32 {
        public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
        [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
        [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
        [DllImport("user32.dll")] public static extern int GetClassName(IntPtr hWnd, System.Text.StringBuilder lpClassName, int nMaxCount);
        [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    }
"@

function Get-ConsoleWindows {
    $list = New-Object System.Collections.Generic.List[pscustomobject]
    $cb = [Win32.Native+User32+EnumWindowsProc]{
        param([IntPtr]$hWnd,[IntPtr]$lParam)
        if ([Win32.Native+User32]::IsWindowVisible($hWnd)) {
            $sb = New-Object System.Text.StringBuilder 256
            [void][Win32.Native+User32]::GetClassName($hWnd, $sb, $sb.Capacity)
            if ($sb.ToString() -eq 'ConsoleWindowClass') {
                [uint32]$pid = 0
                [void][Win32.Native+User32]::GetWindowThreadProcessId($hWnd, [ref]$pid)
                $list.Add([pscustomobject]@{ Handle=$hWnd; PID=$pid })
            }
        }
        $true
    }
    [Win32.Native+User32]::EnumWindows($cb, [IntPtr]::Zero) | Out-Null
    $list
}

# Kill loop — find console windows owned by powershell.exe and terminate quickly.
while ($true) {
    try {
        $consoles = Get-ConsoleWindows
        foreach ($c in $consoles) {
            try {
                $p = Get-Process -Id $c.PID -ErrorAction SilentlyContinue
                if ($p -and ($p.Name -ieq 'powershell')) {
                    Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
                }
            } catch {}
        }
    } catch {}
    Start-Sleep -Milliseconds 200
}
