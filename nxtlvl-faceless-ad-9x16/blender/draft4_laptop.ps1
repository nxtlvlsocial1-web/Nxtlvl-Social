# Draft 4 (India) on the laptop, start to finish: pictures, the opening, the phone screen made from it, all 840 frames, encode, upload. Usage: draft4_laptop.ps1 <upload link>
# Safe to run again: finished frames are kept. The reels (drinks, city, mascot, wrapped .mp4) must be in $root\reels.
param([string]$link)
$root = "C:\Users\risha\Videos\Desktop\Claude Renders\faceless-ad"; $proj = "$root\repo\nxtlvl-faceless-ad-9x16"; $fr = "$root\frames5"; $py = "C:\Users\risha\Nxtlvl-Social\.venv-voice\Scripts\python.exe"
function Write-Step($m) { "$(Get-Date -Format HH:mm:ss) $m" | Out-File -Append -Encoding utf8 "$root\draft5.log" }
New-Item -ItemType Directory -Force $fr | Out-Null
Write-Step "start"
& $py "$proj\blender\look\fetch.py" "$proj\blender\look\dl" | ForEach-Object { Write-Step "models $_" }
& $py "$proj\build\reels.py" "$root\reels" "$proj\blender\screens" | ForEach-Object { Write-Step $_ }
& $py "$proj\build\india_pics.py" | ForEach-Object { Write-Step $_ }
# the opening first (the phone later plays it), plus three stills for the edit timeline; then everything
function Start-Pass($first, $last, $want) {
  for ($try = 1; $try -le 4; $try++) {
    Get-ChildItem "$fr\f_*.png" | Where-Object { $_.Length -lt 50000 } | Remove-Item     # half-written frames of an interrupted run
    if (@(Get-ChildItem "$fr\f_*.png").Count -ge $want) { break }
    Write-Step "rendering $first-$last, try $try"
    & "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P "$proj\blender\india.py" -- "$fr" $first $last 67 28 1 gpu | Select-String -Pattern "Error|BUILT|DONE" | ForEach-Object { Write-Step $_.Line }
  }
}
1..78 | ForEach-Object { $s = "$proj\blender\screens\s_{0:d4}.jpg" -f $_; if (-not (Test-Path $s)) { Copy-Item "$proj\blender\screens\r0_0001.jpg" $s } }
Start-Pass 0 151 152
foreach ($f in 345, 365, 392) { if (-not (Test-Path ("$fr\f_{0:d4}.png" -f $f))) { Start-Pass $f $f (@(Get-ChildItem "$fr\f_*.png").Count + 1) } }
& $py "$proj\build\india_feed.py" "$fr" | ForEach-Object { Write-Step $_ }
Start-Pass 152 839 840
$n = (Get-ChildItem "$fr\f_*.png").Count; Write-Step "frames $n"
if ($n -ne 840) { Write-Step "FAILED: frames missing"; exit 1 }
Set-Location $root
$enc = @("-v", "error", "-y", "-framerate", "30", "-i", "$fr\f_%04d.png", "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-b:v", "12500k", "-maxrate", "20000k", "-bufsize", "30000k")
& ffmpeg @enc -pass 1 -an -f null NUL
& ffmpeg @enc -pass 2 -movflags +faststart "$root\film4.mp4"
$size = (Get-Item "$root\film4.mp4").Length; Write-Step "encoded $size"
if ($size -gt 48000000) { Write-Step "FAILED: too big to upload"; exit 1 }
Copy-Item "$root\film4.mp4" "$root\film4_padded.mp4" -Force
$f = [IO.File]::OpenWrite("$root\film4_padded.mp4"); $f.SetLength(48000000); $f.Close()     # the upload link expects exactly this size
$code = & curl.exe -sS -L -o NUL -w "%{http_code}" -X PUT -H "Content-Type: video/mp4" --upload-file "$root\film4_padded.mp4" $link
Write-Step "UPLOADED $code"
