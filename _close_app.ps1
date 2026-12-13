Add-Type @"
using System;
using System.Runtime.InteropServices;
public class M {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, int dx, int dy, int d, int e);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@
$p = Get-Process wayra_build -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { "no process"; exit 0 }
$h = $p.MainWindowHandle
[M]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 600
$r = New-Object M+RECT
[M]::GetWindowRect($h, [ref]$r) | Out-Null
$x = $r.R - 21; $y = $r.T + 17
"click $x,$y"
[M]::SetCursorPos($x, $y) | Out-Null
Start-Sleep -Milliseconds 250
[M]::mouse_event(0x0002, 0, 0, 0, 0)
Start-Sleep -Milliseconds 80
[M]::mouse_event(0x0004, 0, 0, 0, 0)
Start-Sleep -Seconds 3
$p.Refresh()
"alive=$(-not $p.HasExited)"
