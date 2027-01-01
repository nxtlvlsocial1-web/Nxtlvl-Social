# Waits for the main render to reach the end card, renders the end card with the newest scene, encodes the film and
# uploads it. Usage: finish_laptop.ps1 <upload link>. Finished frames are kept, so it can simply be run again.
param([string]$link)
$root = "C:\Users\risha\Videos\Desktop\Claude Renders\faceless-ad"; $fr = "$root\frames"; $from = 637
function Get-AdRender { Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.CommandLine -like "*faceless-ad*frames*" } }
function Write-Step($m) { "$(Get-Date -Format HH:mm:ss) $m" | Out-File -Append -Encoding utf8 "$root\finish.log" }
Write-Step "waiting"
while (-not (Test-Path "$fr\f_0$from.png") -and (Get-AdRender)) { Start-Sleep 5 }
Get-AdRender | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep 3
if (-not (Test-Path "$root\end_done.txt")) { Get-ChildItem "$fr\f_*.png" | Where-Object { [int]$_.BaseName.Substring(2) -ge $from } | Remove-Item }
Get-ChildItem "$fr\f_*.png" | Where-Object { $_.Length -lt 50000 } | Remove-Item     # a half-written frame
Write-Step "rendering the rest"
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P "$root\repo\nxtlvl-faceless-ad-9x16\blender\ad.py" -- "$fr" 0 749 67 28 1 gpu | Select-String -Pattern "Error|BUILT|DONE" | ForEach-Object { Write-Step $_.Line }
$n = (Get-ChildItem "$fr\f_*.png").Count; Write-Step "frames $n"
if ($n -ne 750) { Write-Step "FAILED: frames missing"; exit 1 }
"ok" | Out-File "$root\end_done.txt"
Set-Location $root
$enc = @("-v", "error", "-y", "-framerate", "30", "-i", "$fr\f_%04d.png", "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-b:v", "13500k", "-maxrate", "20000k", "-bufsize", "30000k")
& ffmpeg @enc -pass 1 -an -f null NUL
& ffmpeg @enc -pass 2 -movflags +faststart "$root\film.mp4"
$size = (Get-Item "$root\film.mp4").Length; Write-Step "encoded $size"
if ($size -gt 48000000) { Write-Step "FAILED: too big to upload"; exit 1 }
Copy-Item "$root\film.mp4" "$root\film_padded.mp4" -Force
$f = [IO.File]::OpenWrite("$root\film_padded.mp4"); $f.SetLength(48000000); $f.Close()     # the upload link expects exactly this size
$code = & curl.exe -sS -L -o NUL -w "%{http_code}" -X PUT -H "Content-Type: video/mp4" --upload-file "$root\film_padded.mp4" $link
Write-Step "UPLOADED $code"
