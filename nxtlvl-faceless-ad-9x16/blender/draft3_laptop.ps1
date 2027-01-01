# Draft 3 on the laptop, start to finish: models, screens, all 840 frames, encode, upload. Usage: draft3_laptop.ps1 <upload link>
# Safe to run again: finished frames are kept. The reels (drinks, city, mascot, wrapped .mp4) must be in $root\reels.
param([string]$link)
$root = "C:\Users\risha\Videos\Desktop\Claude Renders\faceless-ad"; $proj = "$root\repo\nxtlvl-faceless-ad-9x16"; $fr = "$root\frames3"; $py = "C:\Users\risha\Nxtlvl-Social\.venv-voice\Scripts\python.exe"
function Write-Step($m) { "$(Get-Date -Format HH:mm:ss) $m" | Out-File -Append -Encoding utf8 "$root\draft3.log" }
New-Item -ItemType Directory -Force $fr | Out-Null
Write-Step "start"
& $py "$proj\blender\look\fetch.py" "$proj\blender\look\dl" | ForEach-Object { Write-Step "models $_" }
& $py "$proj\build\reels.py" "$root\reels" "$proj\blender\screens" | ForEach-Object { Write-Step $_ }
& $py "$proj\build\screens.py" "$proj\blender\screens" | ForEach-Object { Write-Step $_ }
for ($try = 1; $try -le 4; $try++) {
  Get-ChildItem "$fr\f_*.png" | Where-Object { $_.Length -lt 50000 } | Remove-Item     # half-written frames of an interrupted run
  if ((Get-ChildItem "$fr\f_*.png").Count -eq 840) { break }
  Write-Step "rendering, try $try"
  & "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P "$proj\blender\ad.py" -- "$fr" 0 839 67 28 1 gpu | Select-String -Pattern "Error|BUILT|DONE" | ForEach-Object { Write-Step $_.Line }
}
$n = (Get-ChildItem "$fr\f_*.png").Count; Write-Step "frames $n"
if ($n -ne 840) { Write-Step "FAILED: frames missing"; exit 1 }
Set-Location $root
$enc = @("-v", "error", "-y", "-framerate", "30", "-i", "$fr\f_%04d.png", "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-b:v", "12500k", "-maxrate", "20000k", "-bufsize", "30000k")
& ffmpeg @enc -pass 1 -an -f null NUL
& ffmpeg @enc -pass 2 -movflags +faststart "$root\film3.mp4"
$size = (Get-Item "$root\film3.mp4").Length; Write-Step "encoded $size"
if ($size -gt 48000000) { Write-Step "FAILED: too big to upload"; exit 1 }
Copy-Item "$root\film3.mp4" "$root\film3_padded.mp4" -Force
$f = [IO.File]::OpenWrite("$root\film3_padded.mp4"); $f.SetLength(48000000); $f.Close()     # the upload link expects exactly this size
$code = & curl.exe -sS -L -o NUL -w "%{http_code}" -X PUT -H "Content-Type: video/mp4" --upload-file "$root\film3_padded.mp4" $link
Write-Step "UPLOADED $code"
