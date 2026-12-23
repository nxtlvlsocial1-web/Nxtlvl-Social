"""Builds the five stills the reel cuts between: dim, one per lit cup, and all lit.
Run from the project folder: python3 build/stills.py   (needs source/base_1080.png and source/mask{L,M,R}.png)"""
from PIL import Image, ImageFilter, ImageEnhance, ImageChops, ImageDraw
W, H = 1080, 1920
base = Image.open('source/base_1080.png').convert('RGB')

def grade(img, bright, sat):
    g = ImageEnhance.Color(img).enhance(sat)
    g = ImageEnhance.Brightness(g).enhance(bright)
    r, gg, b = g.split()                       # a touch cooler, like a room with the lights off
    return Image.merge('RGB', (r.point(lambda v: int(v * .94)), gg.point(lambda v: int(v * .97)), b))

def clean(name, top, bottom):
    m = Image.open(f'source/mask{name}.png').convert('L').point(lambda v: 0 if v < 60 else v)
    d = ImageDraw.Draw(m); d.rectangle((0, 0, W, top), fill=0); d.rectangle((0, bottom, W, H), fill=0)
    return m.filter(ImageFilter.GaussianBlur(1.2))

masks = {'L': clean('L', 672, 1262), 'M': clean('M', 600, 1262), 'R': clean('R', 640, 1262)}
dim = grade(base, .27, .72)
lit_cup = ImageEnhance.Brightness(ImageEnhance.Contrast(base).enhance(1.05)).enhance(1.06)
lit_scene = grade(base, .62, .95)              # what the table and room look like near a lit cup

def light(img, names, room=None):
    out = (room or img).copy()
    for n in names:
        m = masks[n]; x0, y0, x1, y1 = m.getbbox()
        pool = Image.new('L', (W, H), 0)       # soft pool of light on the table under the cup
        ImageDraw.Draw(pool).ellipse((x0 - 70, y1 - 95, x1 + 70, y1 + 150), fill=150)
        pool = pool.filter(ImageFilter.GaussianBlur(55))
        halo = m.filter(ImageFilter.GaussianBlur(38)).point(lambda v: int(v * .30))
        out = Image.composite(lit_scene, out, ImageChops.lighter(pool, halo))
    for n in names:
        out.paste(lit_cup, (0, 0), masks[n])
    return out

dim.save('assets/img/dim.jpg', quality=95, subsampling=0)
for n in 'LMR':
    light(dim, [n]).save(f'assets/img/lit{n}.jpg', quality=95, subsampling=0)
light(dim, ['L', 'M', 'R'], room=grade(base, .50, .9)).save('assets/img/all.jpg', quality=95, subsampling=0)
