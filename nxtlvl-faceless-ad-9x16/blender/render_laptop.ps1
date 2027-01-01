# Renders the whole ad on the laptop's graphics card. Stops and restarts safely: finished frames are kept.
$root = "C:\Users\risha\Videos\Desktop\Claude Renders\faceless-ad"
New-Item -ItemType Directory -Force "$root\frames" | Out-Null
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P "$root\repo\nxtlvl-faceless-ad-9x16\blender\ad.py" -- "$root\frames" 0 749 67 28 1 gpu | Select-String -Pattern "Error|BUILT|Saved|DONE" | ForEach-Object { $_.Line } | Out-File -Encoding utf8 "$root\render.log"
