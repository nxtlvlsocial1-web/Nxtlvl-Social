# Renders every 3D plate for ZUREL reel 3 with Blender (GPU), then encodes them into one plate video.
#   powershell -NoProfile -ExecutionPolicy Bypass -File blender\render_plates.ps1 -Quality preview
# Frames land in plates\<quality>\f_0000.jpg ... (a rerun skips frames already rendered); the video is
# plates\plate_<quality>.mp4 and the log plates\<quality>.log. Writes "DONE" as the log's last line.
param([string]$Quality = "preview", [string]$Blender = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe")
$proj = Split-Path -Parent $PSScriptRoot
Set-Location $proj
$out = Join-Path $proj "plates\$Quality"
New-Item -ItemType Directory -Force $out | Out-Null
$log = Join-Path $proj "plates\$Quality.log"
"start $(Get-Date -Format s)" | Out-File $log -Encoding utf8
& $Blender -b --factory-startup -P blender\lostlink.py -- --mode render --shot all --quality $Quality --out $out 2>&1 |
    Where-Object { $_ -match "^(Fra:\d+ .*Remaining|Saved|shot |built|device|Error|Traceback)" -or $_ -match "line \d+" } |
    Out-File $log -Append -Encoding utf8
$crf = 16
if ($Quality -eq "final") { $crf = 12 }
& ffmpeg -hide_banner -loglevel error -y -framerate 35 -start_number 0 -i (Join-Path $out "f_%04d.jpg") `
    -vf "noise=c0s=4:c0f=t,vignette=angle=PI/6" -c:v libx264 -preset slow -crf $crf -pix_fmt yuv420p -movflags +faststart (Join-Path $proj "plates\plate_$Quality.mp4")
"encoded $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
"DONE" | Out-File $log -Append -Encoding utf8
