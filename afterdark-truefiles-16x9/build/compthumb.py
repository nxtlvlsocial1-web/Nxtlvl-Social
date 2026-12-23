"""AFTERDARK TRUE FILES: a compilation's YouTube thumbnail (1280x720) from the stories' raw "thumb" stills.

python3 build/compthumb.py <name> "<line 1>" "<line 2>" "<tag>" <key>[:<frame>:<x>] ...     (from afterdark-truefiles-16x9/)

Each story gets a slanted panel of its 3D thumb still (out/<key>/thumb/thumb@.75.jpg, from build/thumb.py), with a dark
band at the bottom for two lines of title (the second in yellow, Montserrat Black, OFL) and a red tag. Writes
renders/<name>_thumb.jpg.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thumb import ROOT, fit, font  # noqa: E402


CX = {"dyatlov": 380, "tunguska": 420, "earhart": 330, "flight19": 520, "roanoke": 560, "dbcooper": 400}


def main(name, l1, l2, tag, *keys):
    W, H, n, sl = 1280, 720, len(keys), 70
    im = Image.new("RGB", (W, H), (6, 8, 14))
    for i, k in enumerate(keys):
        k, fr, cxo = (k.split(":") + ["", ""])[:3]       # key, or key:frame:x to use a long-form frame centred on x (of 1280)
        path = os.path.join(ROOT, "out", k, "frames", f"f{int(fr):05d}.jpg") if fr else os.path.join(ROOT, "out", k, "thumb", "thumb@.75.jpg")
        src = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
        if cxo:
            CX[k] = int(cxo)
        x0, x1 = i * W / n, (i + 1) * W / n
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(x0 + (sl if i else -sl), 0), (x1 + (sl if i < n - 1 else sl * 2), 0), (x1 - (sl if i < n - 1 else -sl * 2), H), (x0 - (sl if i else sl * 2), H)], fill=255)
        z = 1 if fr else 1 + .12 * (n - 2)                    # the subject of a thumb still sits left of centre (x about 400 of 1280)
        src = src.resize((int(W * z), int(H * z)), Image.LANCZOS)
        cx, top = int(CX.get(k, 400) * z), int((H * z - H) * .3)
        sh = Image.new("RGB", (W, H)); dx = int((x0 + x1) / 2 - cx)
        sh.paste(src.crop((max(0, -dx), top, min(src.width, W - dx), top + H)), (max(0, dx), 0))
        im.paste(sh, (0, 0), mask)
    d = ImageDraw.Draw(im)
    for i in range(1, n):
        x = i * W / n
        d.line([(x + sl, 0), (x - sl, H)], fill=(6, 8, 14), width=10)
    grad = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(grad)
    for y in range(H):
        gd.line([(0, y), (W, y)], fill=int(230 * max(0, min(1, (y - 330) / 220))))
    im = Image.composite(Image.new("RGB", (W, H), (6, 8, 14)), im, grad)
    d = ImageDraw.Draw(im)
    f1 = fit(d, l1, "montserrat.ttf", b"Black", 1100, 92)
    f2 = fit(d, l2, "montserrat.ttf", b"Black", 1100, 132)
    y1 = H - 40 - f2.size - f1.size
    shd = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shd)
    for t, f, y in ((l1, f1, y1), (l2, f2, y1 + f1.size)):
        sd.text((W / 2 + 4, y + 5), t, font=f, fill=(0, 0, 0, 230), anchor="mt")
    shd = shd.filter(ImageFilter.GaussianBlur(6)); im.paste(shd, (0, 0), shd)
    d = ImageDraw.Draw(im)
    d.text((W / 2, y1), l1, font=f1, fill=(255, 255, 255), anchor="mt", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((W / 2, y1 + f1.size), l2, font=f2, fill=(255, 210, 63), anchor="mt", stroke_width=4, stroke_fill=(0, 0, 0))
    ft = font("montserrat.ttf", 50, b"Black"); tw = d.textlength(tag, font=ft)
    tg = Image.new("RGBA", (int(tw) + 48, 84), (0, 0, 0, 0)); td = ImageDraw.Draw(tg)
    td.rounded_rectangle([0, 0, tg.width - 1, 83], 12, fill=(232, 58, 58, 255)); td.text((24, 10), tag, font=ft, fill=(255, 255, 255))
    tg = tg.rotate(-4, expand=True, resample=Image.BICUBIC); im.paste(tg, (40, 36), tg)
    fm = font("jbmono-bold.ttf", 24); d.text((W - 40, 52), os.environ.get("SERIES", "AFTERDARK  ·  TRUE FILES"), font=fm, fill=(255, 210, 63), anchor="rt")
    out = os.path.join(ROOT, "renders", f"{name}_thumb.jpg"); im.save(out, quality=92)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:])
