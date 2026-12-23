# Exports build\tracks.json (overlay screen points per frame) from the same cameras the plates use. No crowd needed.
#   powershell -NoProfile -ExecutionPolicy Bypass -File build\tracks.ps1
$P = Split-Path -Parent $PSScriptRoot
Set-Location $P
$env:UC_PEOPLE = "0"
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P blender\urban.py -- --mode tracks --out build\tracks.json *> build\tracks.log
"DONE" | Out-File -Encoding ascii build\tracks.status
