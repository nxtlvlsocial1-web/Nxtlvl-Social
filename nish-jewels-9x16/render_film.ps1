# Renders one film's frames on the graphics card, detached and with no time limit. Restarts after a crash and skips finished frames.
#   render_film.ps1 -Script bloom.py -Out frames_bloom
param([string]$Script, [string]$Out, [int]$Samples = 64, [int]$Total = 270)
$proj = $PSScriptRoot
$dir = "$proj\$Out"
New-Item -ItemType Directory -Force $dir | Out-Null
$log = "$proj\$Out.log"
Set-Location $proj
Add-Type -Namespace Sn -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
[void][Sn.Power]::SetThreadExecutionState([uint32]"0x80000001")  # keep the laptop awake
for ($try = 1; $try -le 60; $try++) {
    $done = @(Get-ChildItem "$dir\????.png" -ErrorAction SilentlyContinue).Count
    if ($done -ge $Total) { break }
    "pass $try, $done done, $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
    & "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup --python "$proj\blender\$Script" -- $dir 1080 1920 $Samples "0-$($Total - 1)" *>> "$proj\$Out.blender.log"
    "exit code $LASTEXITCODE" | Out-File $log -Append -Encoding utf8
    Start-Sleep 5
}
"finished $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
