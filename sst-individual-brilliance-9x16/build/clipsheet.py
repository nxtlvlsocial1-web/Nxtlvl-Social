"""Contact sheet per clip: 8 frames across its length with the time on each (for choosing in-points).
python3 build/clipsheet.py OUT.jpg ID [ID ...]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
out, ids = sys.argv[1], sys.argv[2:]
meta = json.load(open("footage/pexels/pexels.json"))
N, TH = 8, 230
rows = []
for vid in ids:
    dur = meta[vid]["dur"]
    row = []
    for k in range(N):
        t = round(dur * (k + .5) / N, 1)
        p = f"cache/cs/{vid}_{k}.jpg"
        if not os.path.exists(p):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"footage/pexels/{vid}.mp4", "-frames:v", "1", "-vf", f"scale=-2:{TH}", p])
        im = Image.open(p); ImageDraw.Draw(im).text((4, 4), f"{vid} {t}", fill="yellow"); row.append(im)
    rows.append(row)
W = max(sum(i.width for i in r) for r in rows)
sh = Image.new("RGB", (W, TH * len(rows)), "black")
for y, r in enumerate(rows):
    x = 0
    for im in r:
        sh.paste(im, (x, y * TH)); x += im.width
sh.save(out, quality=80)
