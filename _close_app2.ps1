Add-Type @"
using System;
using System.Runtime.InteropServices;
public class M2 {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, int d, int e);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@
$p = Get-Process wayra_build -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { "no process"; exit 0 }
$h = $p.MainWindowHandle
$r = New-Object M2+RECT
[M2]::GetWindowRect($h, [ref]$r) | Out-Null
"rect $($r.L),$($r.T) - $($r.R),$($r.B)"
$cx = [int](($r.L + $r.R) / 2); $cy = $r.T + 14
[M2]::SetCursorPos($cx, $cy) | Out-Null
Start-Sleep -Milliseconds 200
[M2]::mouse_event(0x0002, 0, 0, 0, 0)
Start-Sleep -Milliseconds 80
[M2]::mouse_event(0x0004, 0, 0, 0, 0)
Start-Sleep -Milliseconds 700
$fg = [M2]::GetForegroundWindow()
"fg=$fg hwnd=$h match=$($fg -eq $h)"
if ($fg -eq $h) {
  $w = New-Object -ComObject WScript.Shell
  $w.SendKeys('%{F4}')
  Start-Sleep -Seconds 3
  $p.Refresh()
  "alive=$(-not $p.HasExited)"
} else { "not foreground" }
