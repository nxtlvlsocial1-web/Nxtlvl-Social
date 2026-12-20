"""Small image textures the Blender scene uses: the launch-pad mat and the controller's screen (link lost / link ok).

python3 build/textures.py   (from the project root; writes blender/tex/*.png, which are committed)
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "blender", "tex")
FONT_DIR = os.path.join(ROOT, "..", "zurel-last-seen-9x16", "assets", "fonts")
os.makedirs(OUT, exist_ok=True)


def font(px, weight="800"):
    for p in (os.path.join(FONT_DIR, f"barlow-condensed-latin-{weight}-normal.woff2"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(p, px)
        except OSError:
            pass
    return ImageFont.load_default()


def pad():
    S = 1024
    im = Image.new("RGB", (S, S), (38, 40, 42))
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for _ in range(9000):  # rubber speckle
        x, y = rnd.randrange(S), rnd.randrange(S)
        g = rnd.randrange(30, 52)
        d.point((x, y), fill=(g, g + 1, g + 2))
    d.rectangle([14, 14, S - 15, S - 15], outline=(214, 170, 40), width=18)  # yellow border
    c, r = S / 2, S * 0.36
    d.ellipse([c - r, c - r, c + r, c + r], outline=(236, 236, 232), width=22)
    w, h, t = S * 0.30, S * 0.36, S * 0.075
    d.rectangle([c - w / 2, c - h / 2, c - w / 2 + t, c + h / 2], fill=(236, 236, 232))
    d.rectangle([c + w / 2 - t, c - h / 2, c + w / 2, c + h / 2], fill=(236, 236, 232))
    d.rectangle([c - w / 2, c - t / 2, c + w / 2, c + t / 2], fill=(236, 236, 232))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    im.save(os.path.join(OUT, "pad.png"))


def feed(state):
    W, H = 960, 540
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):  # camera feed: golden sky over a dark valley ridge
        k = y / H
        col = (int(230 - 120 * k), int(170 - 90 * k), int(110 - 50 * k))
        d.line([(0, y), (W, y)], fill=col)
    ridge = [(x, int(H * 0.55 + 40 * math.sin(x / 90) + 25 * math.sin(x / 37))) for x in range(0, W + 10, 10)]
    d.polygon(ridge + [(W, H), (0, H)], fill=(40, 52, 38))
    river = [(x, int(H * 0.82 + 18 * math.sin(x / 120))) for x in range(0, W + 10, 10)]
    d.line(river, fill=(200, 170, 120), width=7)
    im = im.filter(ImageFilter.GaussianBlur(2))
    if state == "lost":  # frozen, dimmed, red banner
        im = Image.blend(im, Image.new("RGB", (W, H), (20, 22, 26)), 0.55)
        d = ImageDraw.Draw(im)
        for y in range(0, H, 4):
            d.line([(0, y), (W, y)], fill=(12, 12, 14))
        d.rectangle([0, H * 0.40, W, H * 0.62], fill=(196, 30, 36))
        f = font(118)
        d.text((W / 2, H * 0.51), "LINK LOST", font=f, fill=(255, 245, 240), anchor="mm")
        d.text((30, 26), "NO SIGNAL", font=font(40, "600"), fill=(240, 90, 90))
    else:
        d = ImageDraw.Draw(im)
        d.rectangle([24, 22, 300, 74], fill=(26, 140, 80))
        d.text((162, 48), "LINK OK", font=font(44, "700"), fill=(240, 255, 245), anchor="mm")
        d.line([(W / 2 - 40, H / 2), (W / 2 + 40, H / 2)], fill=(255, 255, 255), width=3)
        d.line([(W / 2, H / 2 - 40), (W / 2, H / 2 + 40)], fill=(255, 255, 255), width=3)
    d.rectangle([4, 4, W - 5, H - 5], outline=(220, 220, 220), width=3)
    im.save(os.path.join(OUT, f"feed_{state}.png"))


pad()
feed("lost")
feed("ok")
print("textures in", OUT)
