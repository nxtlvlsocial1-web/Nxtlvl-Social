# run.ps1 NAME args...: runs one Blender script detached, log in ..\NAME.log
param([string]$Name, [string]$Lines)
$p = Split-Path $PSScriptRoot; Set-Location $p; $b = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
Add-Type -Namespace Sn -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'; [void][Sn.Power]::SetThreadExecutionState([uint32]"0x80000001")
foreach ($l in $Lines.Split(";")) { $a = $l.Trim().Split(" "); "start $l $(Get-Date -Format s)" | Out-File "$p\$Name.log" -Append -Encoding utf8; & $b -b --factory-startup --python "$PSScriptRoot\$($a[0])" -- $a[1..99] 2>&1 | Select-String "DONE|rror|line |filled|TOOK" | Out-File "$p\$Name.log" -Append -Encoding utf8 }
"finished $(Get-Date -Format s)" | Out-File "$p\$Name.log" -Append -Encoding utf8
