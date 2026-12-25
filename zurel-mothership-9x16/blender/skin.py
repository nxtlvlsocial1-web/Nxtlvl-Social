"""python skin.py: paints the airframe's skin maps (R paint tint, G gloss, B height) into ../assets/skin. Needs pillow, numpy, scipy."""
import os, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as gf
H = os.path.dirname(os.path.abspath(__file__)); O = f"{H}/../assets/skin"; os.makedirs(O, exist_ok=True); FT = f"{H}/../assets/fonts/plexmono.ttf"


def fbm(w, h, sx, sy, seed, o=5):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.0
    for i in range(o):
        n = r.standard_normal((max(2, int(h / sy * 2 ** i) + 3), max(2, int(w / sx * 2 ** i) + 3))).astype(np.float32); n = Image.fromarray(n).resize((w, h), Image.BICUBIC); out += np.asarray(n) * a; a *= .55
    return (out - out.mean()) / out.std()


class Skin:   # lengths in metres; the map covers L (along the airflow, nose at the left) by A (across)
    def __init__(s, name, L, A, W, HH, seed):
        s.n, s.L, s.A, s.W, s.H = name, L, A, W, HH; s.px, s.py = W / L, HH / A; s.r = random.Random(seed); s.seed = seed; s.tint = Image.new("L", (W, HH), 128); s.ht = Image.new("L", (W, HH), 200); s.gl = Image.new("L", (W, HH), 120); s.dt, s.dh, s.dg = map(ImageDraw.Draw, (s.tint, s.ht, s.gl))
    def P(s, x, y): return x * s.px, y * s.py
    def panel(s, x0, y0, x1, y1, tone=None, riv=True, gap=.0045, rr=0):
        a, b = s.P(x0, y0), s.P(x1, y1); t = 128 + (s.r.randint(-13, 13) if tone is None else tone); box = [*a, *b]; g = max(1, round(gap * s.px))
        s.dt.rounded_rectangle(box, rr * s.px, fill=t); s.dg.rounded_rectangle(box, rr * s.px, fill=120 + s.r.randint(-18, 18)); s.dh.rounded_rectangle(box, rr * s.px, outline=40, width=g)
        if riv: s.rivets(x0, y0, x1, y1)
    def rivets(s, x0, y0, x1, y1, ins=.022, step=.045):
        q = .0048; pts = []
        nx, ny = max(2, int((x1 - x0 - 2 * ins) / step)), max(2, int((y1 - y0 - 2 * ins) / step))
        for i in range(nx + 1): x = x0 + ins + (x1 - x0 - 2 * ins) * i / nx; pts += [(x, y0 + ins), (x, y1 - ins)]
        for i in range(ny + 1): y = y0 + ins + (y1 - y0 - 2 * ins) * i / ny; pts += [(x0 + ins, y), (x1 - ins, y)]
        for x, y in pts: a, b = s.P(x - q, y - q), s.P(x + q, y + q); s.dh.ellipse([*a, *b], fill=165); s.dt.ellipse([*a, *b], fill=112)
    def grid(s, xs, ys, skip=.12):
        for i in range(len(xs) - 1):
            j = 0
            while j < len(ys) - 1:
                k = j + (2 if s.r.random() < skip and j < len(ys) - 2 else 1); s.panel(xs[i], ys[j], xs[i + 1], ys[k]); j = k
    def hatch(s, x, y, w, h, tone=8, fast=True):   # an access hatch with quarter-turn fasteners
        s.panel(x, y, x + w, y + h, tone, riv=False, gap=.006, rr=.03); q = .011
        for u, v in [(.08, .12), (.5, .12), (.92, .12), (.08, .88), (.5, .88), (.92, .88)] if fast else []:
            a = s.P(x + w * u - q, y + h * v - q); b = s.P(x + w * u + q, y + h * v + q); s.dh.ellipse([*a, *b], fill=120); s.dt.ellipse([*a, *b], fill=100)
    def text(s, t, x, y, size, tone=60, rot=0, box=False, flip=False):
        f = ImageFont.truetype(FT, max(6, int(size * s.px))); b = f.getbbox(t); w, h = b[2] - b[0] + 12, b[3] - b[1] + 12; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); d.text((6 - b[0], 6 - b[1]), t, font=f, fill=230)
        if box: d.rectangle([0, 0, w - 1, h - 1], outline=230, width=2)
        if flip: im = im.transpose(Image.FLIP_TOP_BOTTOM)
        im = im.rotate(rot, expand=True).resize((im.width, max(1, int(im.height * s.py / s.px)))) if rot == 0 else im.rotate(rot, expand=True); p = s.P(x, y); s.tint.paste(tone, (int(p[0]), int(p[1])), im)
    def save(s, streak=1.0):
        W, HH = s.W, s.H; t = np.asarray(s.tint, np.float32); g = np.asarray(s.gl, np.float32); h = np.asarray(s.ht, np.float32); line = np.clip((200 - h) / 160, 0, 1); dirt = gf(line, (2.2, 7)); smear = np.zeros_like(line); k = line.copy()
        for d in (6, 14, 30, 60, 110): smear += np.roll(k, d, 1) * (1 - d / 170) * .5   # grime carried back by the airflow
        smear = gf(smear, (1.2, 14)); big, st, fine = fbm(W, HH, 900, 500, s.seed), fbm(W, HH, 1400, 26, s.seed + 1), fbm(W, HH, 34, 22, s.seed + 2, 3)
        t = t + big * 6 + st * 5 * streak + fine * 1.6 - dirt * 58 - np.clip(smear, 0, 1) * 34 * streak - line * 40; g = g + st * 20 * streak + big * 14 + fine * 5 + dirt * 40; hh = gf(h, .7) + big * 1.0
        Image.fromarray(np.dstack([np.clip(q, 0, 255).astype(np.uint8) for q in (t, g, hh)])).save(f"{O}/{s.n}.jpg", quality=93, subsampling=0); print(s.n, W, HH)


def frange(a, b, st, r, j=.0): x = [a]; [x.append(min(b, x[-1] + st * (1 + r.uniform(-j, j)))) for _ in range(200) if x[-1] < b - st * .35]; x[-1] = b; return x


def fuselage():   # along: 16.35 m from the nose. across: 0 top, 1.75 one side, 3.5 belly, 5.25 other side, 7 top
    s = Skin("fuselage", 16.35, 7.0, 8192, 3584, 3); r = s.r; xs = [0, .95, 1.7, 2.45, 3.3, 4.1, 4.95, 5.9, 6.95, 8.0, 9.05, 10.1, 10.9, 11.7, 12.5, 13.3, 14.1, 14.9, 15.6, 16.35]; ys = [0, .55, 1.05, 1.5, 2.1, 2.7, 3.15, 3.85, 4.3, 4.9, 5.5, 5.95, 6.45, 7.0]; s.grid(xs, ys)
    s.dt.rectangle([*s.P(0, 0), *s.P(.95, 7)], fill=104); s.dg.rectangle([*s.P(0, 0), *s.P(.95, 7)], fill=95); s.dh.rectangle([*s.P(.945, 0), *s.P(.953, 7)], fill=30)   # radome: one smooth piece
    for side in (0, 1):
        m = (lambda y, h=0: 7 - y - h) if side else (lambda y, h=0: y); f = bool(side)
        for x, y, w, h in [(2.0, 1.62, .42, .30), (2.75, 2.3, .55, .26), (3.6, 1.25, .34, .24), (4.35, 2.15, .4, .4), (11.05, 1.6, .5, .34), (11.9, 2.2, .6, .3), (13.0, 1.5, .36, .28), (13.9, 1.9, .42, .22), (5.25, .75, .5, .22), (9.4, .7, .5, .2)]: s.hatch(x, m(y, h), w, h, r.randint(-4, 14))
        for x, y, t, z in [(2.05, 1.97, "ACCESS 04", .042), (2.8, 2.6, "GROUND POWER 28V", .040), (3.62, 1.52, "STATIC PORT", .036), (4.4, 2.6, "NO STEP", .055), (11.1, 1.98, "ACCESS 11", .042), (11.95, 2.54, "HYD SERVICE", .040), (13.0, 1.82, "NO STEP", .055), (5.9, 1.08, "MISSION BAY   KEEP CLEAR OF DOORS", .050), (13.95, 2.15, "DO NOT PAINT", .036)]: s.text(t, x, m(y, .05), z, 58, flip=f)
        for i in range(5): a = s.P(12.55 + i * .06, m(2.05, .3)); b = s.P(12.575 + i * .06, m(2.05, .3) + .3); s.dh.rectangle([*a, *b], fill=30); s.dt.rectangle([*a, *b], fill=50)   # louvres
    for y in (.02, 6.9): pass
    s.save()


def wing():   # along: chord 0..1 mapped twice (upper 0-2.4, lower 2.4-4.8 m), across: 12.6 m of span
    s = Skin("wing", 4.8, 12.6, 3072, 8064, 9); r = s.r; ys = frange(0, 12.6, .82, r, .12)
    for o in (0, 2.4):
        for i in range(len(ys) - 1):
            for a, b in [(0, .32), (.32, .95), (.95, 1.62), (1.62, 2.4)]: s.panel(o + a, ys[i], o + b, ys[i + 1])
        for a, b in [(.9, 4.6), (4.64, 8.1), (8.14, 11.6)]: s.dh.rectangle([*s.P(o + 1.68, a), *s.P(o + 2.4, b)], outline=8, width=7); s.dt.rectangle([*s.P(o + 1.68, a), *s.P(o + 1.70, b)], fill=60)   # flaps and aileron
        for y in (1.6, 3.4, 5.6, 7.4, 9.7): s.hatch(o + 1.05, y, .34, .24, r.randint(-2, 12))
        for y in (2.2, 6.3, 10.4): s.text("NO STEP", o + 1.72, y, .055, 58, 90)
    s.save(.8)


def plate():   # a general panelled sheet for tail, nacelle, doors and pods, 3 x 3 m
    s = Skin("plate", 3, 3, 3072, 3072, 21); xs, ys = frange(0, 3, .55, s.r, .3), frange(0, 3, .5, s.r, .3); s.grid(xs, ys, .2)
    for _ in range(6): s.hatch(s.r.uniform(.1, 2.5), s.r.uniform(.1, 2.6), .3, .2, 8)
    s.save()


if __name__ == "__main__": fuselage(); wing(); plate()
