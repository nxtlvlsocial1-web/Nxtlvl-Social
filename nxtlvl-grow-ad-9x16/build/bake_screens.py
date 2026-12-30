"""Phone-screen clips, one JPG per output frame, cut from our own finished reels (clean renders, no captions).
python build/bake_screens.py <creators100x-departures folder> <out folder>
hero: the toast reel, first flat and dull (idle shot, washed out, slightly soft), then the real cut in full colour, with an
orange scan line at the "colour" beat. left: the car reel. right: the departures reel. Also the film strip for the timeline."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(HERE, "plan", "beats.json")))
W, H = 500, 1094


def load(src, reel, n):
    im = Image.open(os.path.join(src, f"creators100x-{reel}-9x16", "frames", f"f_{n:04d}.png")).convert("RGB")
    w, h = im.size
    cw = h * W / H
    return im.crop((int((w - cw) / 2), 0, int((w + cw) / 2), h)).resize((W, H), Image.LANCZOS)


def dull(im):
    im = im.filter(ImageFilter.GaussianBlur(1.6))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.1)).enhance(.42)
    return ImageEnhance.Brightness(im).enhance(.62)


def vivid(im):
    return ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.22)).enhance(1.07)


def one(a):
    kind, f, src, out = a
    t = (f - 1) / 30
    if kind == "hero":
        c = int(B["colour"] * 30) + 1
        idle = 62 + abs((f - 1) % 100 - 50)
        good = 121 + (f - c) if f >= c else 121
        good = 121 + (good - 121) % 280
        k = (f - c) / 9
        if k <= 0:
            im = dull(load(src, "toast", idle))
        elif k >= 1:
            im = vivid(load(src, "toast", good))
        else:
            y = int(H * (1 - k))
            im = dull(load(src, "toast", idle))
            im.paste(vivid(load(src, "toast", good)).crop((0, y, W, H)), (0, y))
            ImageDraw.Draw(im).rectangle((0, y - 5, W, y + 5), fill="#F28C28")
    elif kind == "left":
        im = vivid(load(src, "car", 181 + (f - 380) % 140))
    else:
        im = vivid(load(src, "departures", 640 + (f - 380) % 280))
    d = os.path.join(out, kind)
    im.save(os.path.join(d, f"{f:04d}.jpg"), quality=93)


def strip(src, out):
    n, h, w = 6, 300, 300
    im = Image.new("RGB", (n * w, h + 90), "#0a0f22")
    for i, fr in enumerate((8, 124, 150, 178, 232, 330)):
        im.paste(vivid(load(src, "toast", fr)).resize((w - 14, int((w - 14) * H / W))).crop((0, 170, w - 14, 170 + h)), (i * w + 7, 45))
    d = ImageDraw.Draw(im)
    for x in range(12, n * w, 40):
        for y in (12, h + 58):
            d.rounded_rectangle((x, y, x + 20, y + 20), 5, fill="#cfd5e6")
    im.save(os.path.join(out, "strip.png"))


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    for k in ("hero", "left", "right"):
        os.makedirs(os.path.join(out, k), exist_ok=True)
    strip(src, out)
    jobs = [("hero", f, src, out) for f in range(1, 661)] + [(k, f, src, out) for k in ("left", "right") for f in range(380, 561)]
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(one, jobs, chunksize=16))
    print("screens baked", len(jobs))
