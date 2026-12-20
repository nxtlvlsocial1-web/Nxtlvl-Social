# Final Blender render of the AI.NXTLVL studio reel: 1080x1920, 40 fps, 48 s (1,920 frames), then an MP4.
# Keeps Windows awake while it runs (the lid-close action can still sleep the laptop, so keep the lid open).
# Resumable: frames already on disk are skipped, so re-running this continues where it stopped.
$root = "C:\Users\risha\Videos\Desktop\Claude Renders"
$out = "$root\studio\final40"
$log = "$root\studio\final40.log"
$sig = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$pwr = Add-Type -MemberDefinition $sig -Name Pwr -Namespace KeepAwake -PassThru
$pwr::SetThreadExecutionState([uint32]"0x80000001") | Out-Null
"start $(Get-Date)" | Out-File $log -Encoding utf8
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" -b --factory-startup -P "$root\repo\ai-nxtlvl-studio-9x16\blender\anim.py" -- --gpu --fps 40 --w 1080 --h 1920 --samples 128 --out $out 2>&1 | Select-String -Pattern "^Fra:\d+ .*Time:\S+ \| Mem.*Remaining|baked|Saved|Error|Traceback|done" | ForEach-Object { $_.Line } | Out-File $log -Append -Encoding utf8
"blender finished $(Get-Date)" | Out-File $log -Append -Encoding utf8
& ffmpeg -v error -y -framerate 40 -i "$out\f_%04d.png" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -movflags +faststart "$root\studio\ainxtlvl_studio_blender_1080x1920_40fps.mp4" 2>&1 | Out-File $log -Append -Encoding utf8
"ALL DONE $(Get-Date)" | Out-File $log -Append -Encoding utf8
$pwr::SetThreadExecutionState([uint32]"0x80000000") | Out-Null
