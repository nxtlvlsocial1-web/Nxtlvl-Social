# HyperFrames render of zurel-urban-canyon-9x16 on the Windows laptop, over the Blender plates.
#   powershell -File build\render_hf.ps1 -Plate preview -Quality draft  -Name zurel_urban-canyon_reels_9x16_preview
#   powershell -File build\render_hf.ps1 -Plate final   -Quality high   -Name zurel_urban-canyon_reels_9x16_v1_final
# Copies plates\plate_<Plate>.mp4 to plates\plate.mp4 (what index.html plays), renders with the CLI run straight through
# node (the npx shim cannot find node on this machine), then makes an upload copy under 100 MB.
# Writes renders\<Name>.log and renders\<Name>.status (DONE or FAILED).
param([string]$Plate = "preview", [string]$Quality = "draft", [string]$Name = "zurel_urban-canyon_reels_9x16_preview")
$ErrorActionPreference = "Continue"
$P = Split-Path -Parent $PSScriptRoot
Set-Location $P
New-Item -ItemType Directory -Force "renders" | Out-Null
$log = Join-Path $P "renders\$Name.log"
$err = Join-Path $P "renders\$Name.err.log"
$status = Join-Path $P "renders\$Name.status"
Remove-Item $status -ErrorAction SilentlyContinue
Copy-Item (Join-Path $P "plates\plate_$Plate.mp4") (Join-Path $P "plates\plate.mp4") -Force
$hf = Get-ChildItem "$env:LOCALAPPDATA\npm-cache\_npx\*\node_modules\hyperframes\package.json" |
  Where-Object { (Get-Content $_.FullName -Raw | ConvertFrom-Json).version -eq "0.8.203" } | Select-Object -First 1
$cli = Join-Path (Split-Path $hf.FullName) "bin\hyperframes.mjs"
$env:HYPERFRAMES_NO_TELEMETRY = "1"
$env:HYPERFRAMES_RENDER_DETACHED = "1"
$out = Join-Path $P "renders\$Name.mp4"
$argv = @("`"$cli`"", "render", "`"$P`"", "--quality", $Quality, "--workers", "4", "--fps", "35", "-o", "`"$out`"")
$pr = Start-Process -FilePath "C:\Program Files\nodejs\node.exe" -ArgumentList $argv -NoNewWindow -Wait -PassThru `
  -RedirectStandardOutput $log -RedirectStandardError $err
if ($pr.ExitCode -eq 0 -and (Test-Path $out)) {
  $up = Join-Path $P "renders\$($Name)_upload.mp4"
  if ($Quality -eq "high") {
    ffmpeg -v error -y -i $out -c:v libx264 -preset slow -b:v 12M -maxrate 18M -bufsize 26M -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 256k $up
  } else {
    ffmpeg -v error -y -i $out -c:v libx264 -preset veryfast -crf 22 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k $up
  }
  "DONE" | Out-File -Encoding ascii $status
} else {
  "FAILED $($pr.ExitCode)" | Out-File -Encoding ascii $status
}
