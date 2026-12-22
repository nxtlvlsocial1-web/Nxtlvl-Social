# Renders the 3D plates of both Option School reels on the laptop, unattended, then encodes them.
#   powershell -NoProfile -ExecutionPolicy Bypass -File build\render_plates.ps1
# Frames: plates\r1, plates\r2 (skips what exists, so it resumes). Progress: plates\status.txt, plates\blender_<n>.log
$ErrorActionPreference = "Continue"
$B = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
$P = Split-Path -Parent $PSScriptRoot
Set-Location $P
New-Item -ItemType Directory -Force "plates\r1", "plates\r2" | Out-Null
$st = Join-Path $P "plates\status.txt"
Add-Type -Namespace Sn -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Sn.Power]::SetThreadExecutionState([uint32]"0x80000001")
$want = @{ 1 = 1296; 2 = 1650 }
foreach ($r in 1, 2) {
  for ($try = 1; $try -le 5; $try++) {
    Get-ChildItem "plates\r$r" -Filter "f_*.jpg" | Where-Object { $_.Length -eq 0 } | ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force }
    $n = @(Get-ChildItem "plates\r$r" -Filter "f_*.jpg").Count
    if ($n -ge $want[$r]) { break }
    "RENDERING reel $r, $n of $($want[$r]), attempt $try, $(Get-Date -Format s)" | Out-File $st -Encoding ascii
    & $B -b --factory-startup -P blender\tos.py -- --reel $r --mode render --out "plates\r$r" *> "plates\blender_$r.log"
    Start-Sleep -Seconds 5
  }
}
"FRAMES DONE $(Get-Date -Format s)" | Out-File $st -Encoding ascii
