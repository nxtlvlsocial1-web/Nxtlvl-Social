# Records every line five times with the open-source voice, checks the words, uploads the takes. voice_laptop.ps1 <upload link>
param([string]$link)
$root = "C:\Users\risha\Videos\Desktop\Claude Renders\faceless-ad"; $v = "$root\voice"; $here = "$root\repo\nxtlvl-faceless-ad-9x16\build"
$py = "C:\Users\risha\Nxtlvl-Social\.venv-voice\Scripts\python.exe"
New-Item -ItemType Directory -Force $v | Out-Null
Copy-Item "C:\Users\risha\Videos\Desktop\Claude Renders\grow-ad\voice\ref.wav" "$v\ref.wav" -Force
& $py "$here\voice_takes.py" $v 2> "$v\err.txt" | Out-File -Encoding utf8 "$v\log.txt"
& $py "$here\check_takes.py" $v 2> "$v\err2.txt" | Out-File -Encoding utf8 "$v\check.txt"
Set-Location $root
& tar.exe -cf voice.tar voice
$f = [IO.File]::OpenWrite("$root\voice.tar"); $n = $f.Length; if ($n -le 14000000) { $f.SetLength(14000000) }; $f.Close()
$code = & curl.exe -sS -L -o NUL -w "%{http_code}" -X PUT -H "Content-Type: application/x-tar" --upload-file "$root\voice.tar" $link
"size $n upload $code" | Out-File -Append -Encoding utf8 "$v\check.txt"
