cd "$(dirname "$0")"; mkdir -p out
# film grade: deeper blacks, richer violet, soft vignette, fine grain
for k in set cup; do ffmpeg -v error -y -i ${1:-}out/$k${2:-}.png -vf "scale=1080:1920:flags=lanczos,curves=all='0/0 0.22/0.175 0.55/0.56 0.85/0.92 1/1',eq=saturation=1.22,vignette=PI/6,noise=alls=5:allf=t,format=yuvj420p" -q:v 2 out/${k}_g.jpg & done; wait
node sheet.cjs sheet.html out/sheet.png; ffmpeg -v error -y -i out/sheet.png -vf scale=1400:-2 out/sheet_v.jpg; ffmpeg -v error -y -i out/set_g.jpg -i out/cup_g.jpg -filter_complex hstack out/pair.jpg
