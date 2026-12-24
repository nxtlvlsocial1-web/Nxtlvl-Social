"""python cover.py FRAME OUT.png: the cover, a film frame with the headline (kept inside the 3:4 profile crop)"""
import sys; from PIL import Image, ImageDraw, ImageFont, ImageFilter; import os
H = os.path.dirname(os.path.abspath(__file__)); im = Image.open(sys.argv[1]).convert('RGB').resize((1080, 1920), 1); W = 1080
sh = Image.new('L', (1, 1920)); sh.putdata([int(200 * max(0, min(1, (y - 1130) / 330)) ** 1.3) for y in range(1920)]); im = Image.composite(Image.new('RGB', im.size, (3, 8, 12)), im, sh.resize(im.size)); F = lambda s: ImageFont.truetype(f'{H}/assets/fonts/caption-bold.ttf', s)
def fit(t, w): s = 260; \
    f = F(s); return F(int(s * w / f.getlength(t)))
gl = Image.new('RGBA', im.size); d = ImageDraw.Draw(gl); y = 1300
for t, c, w in (("ALEXA'S", (74, 178, 255), 470), ('BRAIN', (255, 255, 255), 640), ('TRANSPLANT', (255, 140, 46), 900)):
    f = fit(t, w) if t == 'TRANSPLANT' else F(150 if t == 'BRAIN' else 96); b = f.getbbox(t); d.text(((W - (b[2] - b[0])) / 2 - b[0], y - b[1]), t, font=f, fill=c + (255,)); y += b[3] - b[1] + 26
g = gl.filter(ImageFilter.GaussianBlur(22)); im = im.convert('RGBA'); dk = Image.new('RGBA', im.size, (0, 0, 0, 0)); dk.paste((0, 0, 0, 210), mask=gl.split()[3].filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(dk); g.putalpha(g.split()[3].point(lambda a: int(a * .35))); im.alpha_composite(g); im.alpha_composite(gl); im.convert('RGB').save(sys.argv[2])
