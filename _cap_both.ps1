Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class W4 {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, IntPtr extra);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  public static List<IntPtr> ForPid(uint want) {
    var list = new List<IntPtr>();
    EnumWindows((h, l) => {
      uint pid; GetWindowThreadProcessId(h, out pid);
      if (pid == want && IsWindowVisible(h)) {
        RECT r; GetWindowRect(h, out r);
        if (r.R - r.L > 300 && r.B - r.T > 200) list.Add(h);
      }
      return true;
    }, IntPtr.Zero);
    return list;
  }
  public static void ShowDesktop() {
    keybd_event(0x5B, 0, 0, IntPtr.Zero);
    keybd_event(0x44, 0, 0, IntPtr.Zero);
    keybd_event(0x44, 0, 2, IntPtr.Zero);
    keybd_event(0x5B, 0, 2, IntPtr.Zero);
  }
}
"@
function Shot($hwnd, $path) {
  $r = New-Object W4+RECT
  [W4]::GetWindowRect($hwnd, [ref]$r) | Out-Null
  $w = $r.R - $r.L; $ht = $r.B - $r.T
  if ($w -le 0 -or $ht -le 0) { Write-Output "bad rect $path"; return }
  $bmp = New-Object System.Drawing.Bitmap $w, $ht
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($r.L, $r.T, 0, 0, (New-Object System.Drawing.Size $w, $ht))
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  Write-Output "saved $path ${w}x${ht}"
}
function Find-Win($pidNum) {
  $hits = [W4]::ForPid([uint32]$pidNum)
  if ($hits.Count -gt 0) { return $hits[0] }
  return [IntPtr]::Zero
}

Get-Process wayra_build -ErrorAction SilentlyContinue | ForEach-Object { $_.Kill() }
Start-Sleep -Milliseconds 500
[W4]::ShowDesktop()
Start-Sleep -Milliseconds 600
$p = Start-Process -FilePath ".\wayra_build.exe" -PassThru
$hwnd = [IntPtr]::Zero
for ($i = 0; $i -lt 160; $i++) {
  Start-Sleep -Milliseconds 50
  $hwnd = Find-Win $p.Id
  if ($hwnd -ne [IntPtr]::Zero) { break }
}
if ($hwnd -eq [IntPtr]::Zero) { Write-Output "no window"; exit 1 }
Write-Output "hwnd=$hwnd at poll $i"
[W4]::ShowWindow($hwnd, 9) | Out-Null
[W4]::SetWindowPos($hwnd, [IntPtr](-1), 0, 0, 0, 0, 0x0001 -bor 0x0002 -bor 0x0040) | Out-Null
[W4]::SetForegroundWindow($hwnd) | Out-Null
Start-Sleep -Milliseconds 800
Shot $hwnd "_cap_splash1.png"
Start-Sleep -Milliseconds 800
Shot $hwnd "_cap_splash2.png"
Start-Sleep -Milliseconds 800
Shot $hwnd "_cap_splash3.png"
Start-Sleep -Milliseconds 2400
Shot $hwnd "_cap_app.png"
Write-Output "pid=$($p.Id)"
