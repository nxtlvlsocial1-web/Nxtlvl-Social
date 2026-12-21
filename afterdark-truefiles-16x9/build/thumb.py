"""AFTERDARK TRUE FILES: the YouTube thumbnail (1280x720 JPEG) from the story's "thumb" shot and a few words.

python3 build/thumb.py dbcooper "HE WAS NEVER" "FOUND" "$200,000"      (from afterdark-truefiles-16x9/)

Renders the shot with build/frames.mjs, then lays the words on the right in Montserrat Black (OFL) over a dark gradient:
two lines of title (the second in yellow), a red tag with the number, and the series name. Writes renders/<key>_thumb.jpg.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "engine", "assets", "fonts")


def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if var:
        f.set_variation_by_name(var)
    return f


def fit(d, text, name, var, maxw, size):
    while size > 20:
        f = font(name, size, var)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return font(name, size, var)


def main(key, l1, l2, tag, file_no="TRUE FILE 01", shot="thumb"):
    tmp = os.path.join(ROOT, "out", key, "thumb")
    os.makedirs(tmp, exist_ok=True)
    subprocess.run(["node", "build/frames.mjs", "still", key, tmp, f"{shot}@.75"], cwd=ROOT, check=True, capture_output=True)
    im = Image.open(os.path.join(tmp, f"{shot}@.75.jpg")).convert("RGB").resize((1280, 720), Image.LANCZOS)
    W, H = im.size
    grad = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(grad)
    for x in range(W):
        a = max(0, min(1, (x - 470) / 380))
        gd.line([(x, 0), (x, H)], fill=int(205 * a))
    im = Image.composite(Image.new("RGB", (W, H), (6, 8, 14)), im, grad)
    d = ImageDraw.Draw(im)
    x0, maxw = 690, 545
    f1 = fit(d, l1, "montserrat.ttf", b"Black", maxw, 96)
    f2 = fit(d, l2, "montserrat.ttf", b"Black", maxw, 150)
    ys = 170
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for (t, f, y) in ((l1, f1, ys), (l2, f2, ys + f1.size + 6)):
        sd.text((x0 + 4, y + 5), t, font=f, fill=(0, 0, 0, 230))
    im.paste(sh.filter(ImageFilter.GaussianBlur(6)), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(im)
    d.text((x0, ys), l1, font=f1, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    y2 = ys + f1.size + 6
    d.text((x0, y2), l2, font=f2, fill=(255, 210, 63), stroke_width=4, stroke_fill=(0, 0, 0))
    ft = font("montserrat.ttf", 58, b"Black")
    ty = y2 + f2.size + 34
    tw = d.textlength(tag, font=ft)
    tagim = Image.new("RGBA", (int(tw) + 56, 96), (0, 0, 0, 0))
    td = ImageDraw.Draw(tagim)
    td.rounded_rectangle([0, 0, tagim.width - 1, 95], 12, fill=(232, 58, 58, 255))
    td.text((28, 12), tag, font=ft, fill=(255, 255, 255))
    tagim = tagim.rotate(4, expand=True, resample=Image.BICUBIC)
    im.paste(tagim, (x0 - 6, ty), tagim)
    fm = font("jbmono-bold.ttf", 24)
    d.text((x0, 112), f"AFTERDARK  ·  {file_no}", font=fm, fill=(255, 210, 63))
    out = os.path.join(ROOT, "renders", f"{key}_thumb.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, quality=92)
    print(out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(*sys.argv[1:])
