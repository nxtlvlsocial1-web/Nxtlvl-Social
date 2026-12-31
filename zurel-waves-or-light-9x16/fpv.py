"""python fpv.py IN_DIR OUT_DIR: the pilot's picture (frames 632-688). A clean feed with a small display, then blocks slip, colours split and the link is gone."""
import sys, os; import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); A, B = sys.argv[1:3]; F0, F1 = 632, 689; os.makedirs(B, exist_ok=True); F = lambda s: ImageFont.truetype(f'{H}/assets/fonts/plexmono.ttf', s); WH, BL = (245, 247, 250), (115, 183, 255)
def level(t): return float(np.interp(t, [21.05, 21.25, 21.30, 21.42, 21.62, 21.70, 21.95, 22.10], [0, 0, .28, .08, .30, .75, .95, 1.0]))
def hud(im, t, g):
    d = ImageDraw.Draw(im); a, b, c, e = 90, 520, 990, 1360
    for x, y, sx, sy in ((a, b, 1, 1), (c, b, -1, 1), (a, e, 1, -1), (c, e, -1, -1)): d.line([(x + 70 * sx, y), (x, y), (x, y + 70 * sy)], fill=WH, width=4)
    d.line([(505, 940), (530, 940)], fill=WH, width=3); d.line([(550, 940), (575, 940)], fill=WH, width=3); d.line([(540, 905), (540, 930)], fill=WH, width=3); d.line([(540, 950), (540, 975)], fill=WH, width=3)
    d.text((112, 546), 'PILOT VIEW', font=F(36), fill=WH); d.text((112, 1296), 'RADIO LINK', font=F(36), fill=WH); n = max(0, round(4 * (1 - g * 1.25)))
    for k in range(4): h = 14 + k * 10; d.rectangle((900 + k * 18, 1334 - h, 911 + k * 18, 1334), fill=BL if k < n else None, outline=BL, width=2)
last = None
for f in range(F0, F1):
    t = f / 30; g = level(t); r = np.random.default_rng(f); p = f'{A}/{f:04d}.png'
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGB')
    if g >= .75 and last is not None and f % 4: im = last.copy()   # the feed freezes and repeats
    last = im.copy(); hud(im, t, g); x = np.asarray(im).astype(np.float32); h, w, _ = x.shape
    x *= (1 - .10 * ((np.arange(h) // 3) % 2))[:, None, None]
    if g > .02:
        k = int(4 + 26 * g); x = np.stack([np.roll(x[..., 0], k, 1), x[..., 1], np.roll(x[..., 2], -k, 1)], -1)   # colours drift apart
        for _ in range(int(3 + 34 * g)):   # bands slip sideways
            y = int(r.integers(0, h - 90)); q = int(r.integers(6, 30 + 110 * g)); x[y:y + q] = np.roll(x[y:y + q], int(r.normal(0, 190 * g)), 1)
        for _ in range(int(70 * g ** 1.4)):   # lost blocks
            by, bx = int(r.integers(0, h // 48)) * 48, int(r.integers(0, w // 48)) * 48; bw = 48 * int(r.integers(1, 6)); s = x[by:by + 48, bx:bx + bw]
            if s.size: x[by:by + 48, bx:bx + bw] = s.mean((0, 1)) * r.uniform(.4, 1.5) if r.random() < .6 else np.roll(x, int(r.integers(-300, 300)), 0)[by:by + 48, bx:bx + bw]
        n = np.repeat(np.repeat(r.random((h // 3 + 1, w // 5 + 1)), 3, 0), 5, 1)[:h, :w, None] * np.array([190, 205, 225]); m = np.clip((g - .55) / .45, 0, 1) * .80; x = x * (1 - m) + n * m * (.5 + .5 * np.sin(np.arange(h) / 90 + f)[:, None, None] ** 2)
    if t >= 22.02:   # gone
        o = np.repeat(np.repeat(r.random((h // 3 + 1, w // 5 + 1)), 3, 0), 5, 1)[:h, :w, None] * np.array([26, 32, 42]); q = max(0, 1 - (t - 22.02) / .16); x = x * q + (o + np.array([3, 5, 9])) * (1 - q); im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
        if int((t - 22.02) * 5) % 2 == 0 or t > 22.6: d = ImageDraw.Draw(im); f_ = F(86); s = 'NO SIGNAL'; wd = d.textlength(s, font=f_); d.text((540 - wd / 2 + int(r.normal(0, 3)), 885), s, font=f_, fill=WH); d.rectangle((540 - wd / 2 - 34, 868, 540 + wd / 2 + 34, 1012), outline=BL, width=4)
    else: im = Image.fromarray(np.clip(x, 0, 255).astype(np.uint8))
    im.save(f'{B}/{f:04d}.png', compress_level=1)
