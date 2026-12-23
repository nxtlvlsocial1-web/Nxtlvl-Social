# Renders the films one after another. Waits for a render that is already running, and skips every finished frame, so it is safe to start again.
$proj = $PSScriptRoot
$log = "$proj\frames_queue.log"
while (@(Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like "*render_film.ps1*" }).Count -gt 0) { Start-Sleep 20 }
foreach ($f in @(@("bloom.py", "frames_bloom"), @("tide.py", "frames_tide"), @("celestial.py", "frames_celestial"))) {
    "$($f[1]) start $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
    & "$proj\render_film.ps1" -Script $f[0] -Out $f[1]
    "$($f[1]) end $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
}
