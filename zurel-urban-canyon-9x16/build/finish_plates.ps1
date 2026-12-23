# Renders the ZUREL reel 5 (Urban canyon) final Blender plates with no supervision (retrying after a crash), then encodes the plate.
# Keeps the laptop awake while it runs.
#   powershell -NoProfile -ExecutionPolicy Bypass -File build\finish_plates.ps1
# Progress: plates\finish.log ; stage in plates\finish.status (RENDERING n/1155, ENCODING, DONE, FAILED ...).
param([string]$Blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe", [int]$Total = 1155)
$ErrorActionPreference = "Continue"
$env:UC_SAMPLES = "36"
$env:UC_HYBRID = "0"
$P = Split-Path -Parent $PSScriptRoot
Set-Location $P
$out = Join-Path $P "plates\final"
New-Item -ItemType Directory -Force $out | Out-Null
$log = Join-Path $P "plates\finish.log"
$st = Join-Path $P "plates\finish.status"
function Write-Log([string]$m) { "$(Get-Date -Format s) $m" | Out-File $log -Append -Encoding utf8 }
function Set-Stage([string]$m) { $m | Out-File $st -Encoding ascii; Write-Log $m }

Add-Type -Namespace Sn -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Sn.Power]::SetThreadExecutionState([uint32]"0x80000001")

function Get-GoodCount { @(Get-ChildItem $out -Filter "f_*.jpg" | Where-Object { $_.Length -gt 0 }).Count }

Write-Log "start, good frames $(Get-GoodCount)"
for ($try = 1; $try -le 8; $try++) {
  Get-ChildItem $out -Filter "f_*.jpg" | Where-Object { $_.Length -eq 0 } | ForEach-Object { Write-Log "remove empty $($_.Name)"; Remove-Item -LiteralPath $_.FullName -Force }
  $n = Get-GoodCount
  if ($n -ge $Total) { break }
  Set-Stage "RENDERING $n/$Total (attempt $try)"
  & $Blender -b --factory-startup -P blender\urban.py -- --mode render --shot all --quality final --out $out 2>&1 |
    Where-Object { $_ -match "^(Saved|shot |built|device|people|traffic|Error|Traceback)" -or $_ -match "line \d+" } |
    ForEach-Object { "$(Get-Date -Format s) $_" | Out-File $log -Append -Encoding utf8; if ($_ -match "^Saved") { "RENDERING $(Get-GoodCount)/$Total (attempt $try)" | Out-File $st -Encoding ascii } }
  Write-Log "blender exited $LASTEXITCODE"
  Start-Sleep -Seconds 20
}
Get-ChildItem $out -Filter "f_*.jpg" | Where-Object { $_.Length -eq 0 } | ForEach-Object { Remove-Item -LiteralPath $_.FullName -Force }
$n = Get-GoodCount
if ($n -lt $Total) { Set-Stage "FAILED frames $n/$Total"; exit 1 }

Set-Stage "ENCODING"
# the two darkest night shots (S11 orbit, S12 map view) are lifted so they read on a phone
$grade = "curves=all='0/0 0.06/0.085 0.15/0.24 0.35/0.50 0.7/0.82 1/1':enable='between(n,780,979)',eq=saturation=1.08:enable='between(n,780,979)'"
& ffmpeg -hide_banner -loglevel error -y -framerate 35 -start_number 0 -i (Join-Path $out "f_%04d.jpg") `
  -vf "$grade,noise=c0s=3:c0f=t,vignette=angle=PI/6" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -movflags +faststart (Join-Path $P "plates\plate_final.mp4")
if (-not (Test-Path (Join-Path $P "plates\plate_final.mp4"))) { Set-Stage "FAILED encode"; exit 1 }
Set-Stage "DONE"
