# Full-quality render on the laptop, one set after the other. Finished frames are kept, so this can be stopped and started any time.
Set-Location (Split-Path $PSScriptRoot)
for ($i = 1; $i -le 6; $i++) {
  if ((Get-ChildItem frames -Filter "f_????.png" -ErrorAction SilentlyContinue).Count -ge 402) { break }
  foreach ($w in "K","D","M") {
    "RUN $i $w $(Get-Date -Format s)" | Out-File render_runs.log -Append -Encoding utf8
    Start-Process -FilePath "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -ArgumentList "-b --factory-startup -P build/scene.py -- --out frames --world $w --device OPTIX --samples 128 --thr 0.015" -RedirectStandardOutput "render_$i$w.log" -RedirectStandardError "render_$i$w.err" -WindowStyle Hidden -Wait
  }
}
"END $(Get-Date -Format s)" | Out-File render_runs.log -Append -Encoding utf8
