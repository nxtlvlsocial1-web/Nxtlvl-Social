"""python radar.py: the radar screen, frame by frame, into ../assets/radar (needs pillow, numpy)."""
import os, math, sys, numpy as np
K = int(os.environ.get("K", 1))   # 2 = double size, for the frames seen close up
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = f"{H}/../assets/radar"; os.makedirs(O, exist_ok=True); F = lambda n, s: ImageFont.truetype(f"{H}/../assets/fonts/{n}.ttf", s * K); N = 1400 * K; C = N / 2; R = 560 * K; B = (115, 183, 255)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); dx, dy = xx - C, yy - C; rr = np.hypot(dx, dy); th = np.arctan2(dx, -dy) % (2 * np.pi); rng = np.random.default_rng(3); n = np.asarray(Image.fromarray(rng.random((90, 90)).astype(np.float32)).resize((N, N), Image.BICUBIC)); n2 = np.repeat(np.repeat(rng.random((1400, 1400)).astype(np.float32), K, 0), K, 1); clutter = np.clip((n - .62) * 3, 0, 1) * np.clip(1 - rr / R, 0, 1) * (rr < R)


def base():
    im = Image.new("RGB", (N, N), (2, 4, 7)); d = ImageDraw.Draw(im)
    for k in range(1, 5): r = R * k / 4; d.ellipse([C - r, C - r, C + r, C + r], outline=tuple(int(c * (.55 if k == 4 else .26)) for c in B), width=(4 if k == 4 else 2) * K)
    for a in range(0, 360, 10): t = math.radians(a); q = (26 if a % 30 == 0 else 13) * K; d.line([C + (R + 6 * K) * math.sin(t), C - (R + 6 * K) * math.cos(t), C + (R + 6 * K + q) * math.sin(t), C - (R + 6 * K + q) * math.cos(t)], fill=tuple(int(c * .6) for c in B), width=3 * K)
    for a in range(0, 360, 30): t = math.radians(a); d.line([C, C, C + R * math.sin(t), C - R * math.cos(t)], fill=tuple(int(c * .13) for c in B), width=2 * K); s = f"{a:03d}"; f = F("plexmono", 26); w = f.getlength(s); d.text((C + (R + 58 * K) * math.sin(t) - w / 2, C - (R + 58 * K) * math.cos(t) - 16 * K), s, font=f, fill=tuple(int(c * .7) for c in B))
    return np.asarray(im, np.float32)
G = base()


def frame(t, path, spin=2.6, swarm=0.0):
    a = (t / spin * 2 * math.pi + 4.6) % (2 * math.pi); age = (a - th) % (2 * np.pi); tail = np.exp(-age * 1.5) * (rr < R); im = G.copy(); m = tail * (.17 + clutter * .9 + n2 * .10) + np.exp(-(age * rr / (5 * K)) ** 2) * (rr < R) * .8; bx, by = C + (95 - t * 7) * K, C - (250 - t * 6) * K; ba = math.atan2(bx - C, -(by - C)) % (2 * math.pi); ag = (a - ba) % (2 * math.pi); hit = .45 + .75 * math.exp(-ag * .8); d = np.hypot(xx - bx, yy - by); m = m + np.exp(-(d / (11 * K)) ** 2) * hit * 1.6 + np.exp(-(d / (34 * K)) ** 2) * hit * .5
    im = im + m[..., None] * np.array([140, 200, 255], np.float32); im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); q = 46 * K; k = 14 * K
    for sx in (-1, 1):
        for sy in (-1, 1): dr.line([bx + sx * q, by + sy * (q - k), bx + sx * q, by + sy * q, bx + sx * (q - k), by + sy * q], fill=(245, 247, 250), width=4 * K, joint="curve")
    dr.line([bx + q, by - q, bx + 92 * K, by - 84 * K, bx + 118 * K, by - 84 * K], fill=B, width=3 * K); dr.text((bx + 126 * K, by - 112 * K), "TRACK 001", font=F("plexmono", 32), fill=(245, 247, 250)); dr.text((bx + 126 * K, by - 72 * K), "1 CONTACT", font=F("plexmono", 28), fill=B); im.save(path, quality=94)


if __name__ == "__main__":   # frames seen close up are drawn at double size
    for i in range(105):
        if (i >= 66) == (K == 2): frame(i / 30, f"{O}/a{i:03d}.jpg")
    for i in range(130):
        if (i < 45) == (K == 2): frame(9 + i / 30, f"{O}/b{i:03d}.jpg")
