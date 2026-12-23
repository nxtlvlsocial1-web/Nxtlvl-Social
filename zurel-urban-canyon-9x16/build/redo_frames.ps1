# Moves the named final frames aside (plates\redo_old\), so finish_plates.ps1 renders them again, then starts it.
#   powershell -NoProfile -ExecutionPolicy Bypass -File build\redo_frames.ps1 -Frames "334-398,532-591,67"
param([Parameter(Mandatory = $true)][string]$Frames)
$ErrorActionPreference = "Stop"
$P = Split-Path -Parent $PSScriptRoot
$old = Join-Path $P "plates\redo_old"
New-Item -ItemType Directory -Force $old | Out-Null
foreach ($part in $Frames.Split(",")) {
  $ab = $part.Trim().Split("-")
  foreach ($f in ([int]$ab[0])..([int]$ab[-1])) {
    $src = Join-Path $P ("plates\final\f_{0:d4}.jpg" -f $f)
    if (Test-Path -LiteralPath $src) { Move-Item -LiteralPath $src -Destination $old -Force }
  }
}
& (Join-Path $PSScriptRoot "finish_plates.ps1")
