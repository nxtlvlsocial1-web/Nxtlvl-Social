"""python cover.py FRAME.png OUT.png: the cover, a graded film frame with the headline (kept inside the 3:4 profile crop)"""
import os, sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); im = Image.open(sys.argv[1]).convert('RGB').resize((1080, 1920), 1)
sh = Image.new('L', (1, 1920)); sh.putdata([int(215 * max(0, min(1, (y - 1080) / 330)) ** 1.2) for y in range(1920)]); im = Image.composite(Image.new('RGB', im.size, (4, 7, 12)), im, sh.resize(im.size)); F = lambda s: ImageFont.truetype(f'{H}/assets/fonts/barlowc.ttf', s); d = ImageDraw.Draw(im)
def line(t, y, w, c, box=None):
    s = int(200 * w / F(200).getlength(t)); f = F(s); b = f.getbbox(t); x = 540 - (b[2] - b[0]) / 2 - b[0]
    if box: d.rectangle((540 - w / 2 - 26, y - 20, 540 + w / 2 + 26, y + b[3] - b[1] + 20), fill=box)
    d.text((x, y - b[1]), t, font=f, fill=c); return y + b[3] - b[1]
y = line('ONE AIRCRAFT?', 1235, 840, (245, 247, 250)); line('LOOK CLOSER', y + 58, 760, (6, 18, 31), (115, 183, 255)); im.save(sys.argv[2])
