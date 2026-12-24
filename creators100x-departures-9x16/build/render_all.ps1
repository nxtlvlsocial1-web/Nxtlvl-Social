# Runs the full-quality render until every frame exists. Finished frames are always kept, so this can be stopped and started any time.
Set-Location (Split-Path $PSScriptRoot)
for ($i = 1; $i -le 40; $i++) {
  if ((Get-ChildItem frames -Filter "f_????.png" -ErrorAction SilentlyContinue).Count -ge 930) { break }
  "RUN $i $(Get-Date -Format s)" | Out-File render_runs.log -Append -Encoding utf8
  Start-Process -FilePath "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -ArgumentList "-b --factory-startup -P build/scene.py -- --out frames --device OPTIX --samples 96 --thr 0.02" -RedirectStandardOutput "render_$i.log" -RedirectStandardError "render_$i.err" -WindowStyle Hidden -Wait
}
"END $(Get-Date -Format s)" | Out-File render_runs.log -Append -Encoding utf8
