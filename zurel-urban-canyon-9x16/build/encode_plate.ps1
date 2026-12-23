# Encodes plates\final\f_%04d.jpg to plates\plate_final.mp4 (about a minute). Called by finish_plates.ps1, or run alone to regrade.
# Night shots are lifted so they read on a phone: strongly for the two darkest (S11 orbit, S12 map view, frames 780-979),
# mildly for S9, S10 and S13 (662-779 and 980-1154).
$P = Split-Path -Parent $PSScriptRoot
$dark = "enable='between(n,780,979)'"
$night = "enable='between(n,662,779)+between(n,980,1154)'"
$grade = "curves=all='0/0 0.06/0.085 0.15/0.24 0.35/0.50 0.7/0.82 1/1':$dark,eq=saturation=1.08:$dark," +
  "curves=all='0/0 0.06/0.075 0.15/0.20 0.35/0.44 0.7/0.78 1/1':$night"
& ffmpeg -hide_banner -loglevel error -y -framerate 35 -start_number 0 -i (Join-Path $P "plates\final\f_%04d.jpg") `
  -vf "$grade,noise=c0s=3:c0f=t,vignette=angle=PI/6" -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -movflags +faststart (Join-Path $P "plates\plate_final.mp4")
