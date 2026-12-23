# HyperFrames final render of one Option School reel on the Windows laptop, over the encoded Blender plates.
# Runs the CLI through node; makes an upload copy under 100 MB.
# Writes renders\<Name>.log and renders\<Name>.status (DONE or FAILED).
param([string]$Project, [string]$Quality = "high", [string]$Name, [int]$Workers = 4)
$ErrorActionPreference = "Continue"
$P = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) $Project
Set-Location $P
New-Item -ItemType Directory -Force "renders" | Out-Null
$log = Join-Path $P "renders\$Name.log"
$err = Join-Path $P "renders\$Name.err.log"
$status = Join-Path $P "renders\$Name.status"
Remove-Item $status -ErrorAction SilentlyContinue
$hf = Get-ChildItem "$env:LOCALAPPDATA\npm-cache\_npx\*\node_modules\hyperframes\package.json" |
  Where-Object { (Get-Content $_.FullName -Raw | ConvertFrom-Json).version -eq "0.8.203" } | Select-Object -First 1
$cli = Join-Path (Split-Path $hf.FullName) "bin\hyperframes.mjs"
$env:HYPERFRAMES_NO_TELEMETRY = "1"
$env:HYPERFRAMES_RENDER_DETACHED = "1"
$out = Join-Path $P "renders\$Name.mp4"
$argv = @("`"$cli`"", "render", "`"$P`"", "--quality", $Quality, "--workers", "$Workers", "--fps", "30", "-o", "`"$out`"")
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
