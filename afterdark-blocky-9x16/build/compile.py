"""AFTERDARK BLOCKS: a 16:9 YouTube compilation of the 9:16 shorts, with chapters and a thumbnail.

python3 build/compile.py <name> "<thumbnail line 1>" "<line 2>" <key@t,key@t,...> <key> <key> ...   (from afterdark-blocky-9x16/)

Each short (renders/afterdark_blocks-<key>_reels_9x16.mp4) is centred at full height (608 x 1080) over a blurred, darkened
copy of itself that fills the frame; the left panel names the story (n / N, its title). The segments are joined into
renders/afterdark_blocks-<name>_16x9.mp4; the chapter list goes to renders/<name>_chapters.txt and the thumbnail
(1280 x 720, a slanted panel per key@t: the raw render frame of that short at t seconds, no captions) to renders/<name>_thumb.jpg.
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "engine", "assets", "fonts")
W, H = 1920, 1080


def font(name, size, var=None):
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if var:
        try:
            f.set_variation_by_name(var)
        except Exception:
            pass
    return f


def dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode())


def panel(n, total, title, out):
    """the left panel for story n of total: a red n / total tag and the title, on a transparent 1920 x 1080 sheet"""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = (W - 608) // 4                                    # the middle of the left band
    ft = font("montserrat.ttf", 40, b"Black"); tag = f"{n} / {total}"; tw = d.textlength(tag, font=ft)
    d.rounded_rectangle([cx - tw / 2 - 22, 380, cx + tw / 2 + 22, 446], 10, fill=(232, 58, 58, 255))
    d.text((cx, 413), tag, font=ft, fill=(255, 255, 255), anchor="mm")
    words, lines, cur, f2 = title.upper().split(), [], "", font("montserrat.ttf", 64, b"Black")
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f2) > 560 and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    for i, l in enumerate(lines):
        d.text((cx, 490 + i * 76), l, font=f2, fill=(255, 255, 255), anchor="mt", stroke_width=3, stroke_fill=(0, 0, 0))
    f3 = font("manrope.ttf", 30, b"Bold")
    d.text((cx, 490 + len(lines) * 76 + 26), "AFTERDARK BLOCKS", font=f3, fill=(255, 210, 63), anchor="mt")
    im.save(out)


def thumb(name, l1, l2, specs):
    TW, TH, sl = 1280, 720, 46
    im = Image.new("RGB", (TW, TH), (6, 8, 14))
    n = len(specs)
    for i, sp in enumerate(specs):
        k, t0 = sp.split("@")
        s = Image.open(os.path.join(ROOT, "out", k, "frames", f"f{round(float(t0) * 24):05d}.jpg")).convert("RGB")
        pw = int(TW / n + 2 * sl); s = s.resize((int(s.width * TH * 1.1 / s.height), int(TH * 1.1)), Image.LANCZOS)
        top = int(s.height * .08); s = s.crop(((s.width - pw) // 2, top, (s.width - pw) // 2 + pw, top + TH))
        x0 = int(i * TW / n - sl)
        mask = Image.new("L", (pw, TH), 0)
        ImageDraw.Draw(mask).polygon([(sl * 2 if i else 0, 0), (pw, 0), (pw - sl * 2 if i < n - 1 else pw, TH), (0, TH)], fill=255)
        im.paste(s, (x0, 0), mask)
    grad = Image.new("L", (TW, TH), 0); gd = ImageDraw.Draw(grad)
    for y in range(TH):
        gd.line([(0, y), (TW, y)], fill=int(235 * max(0, min(1, (y - 360) / 200))))
    im = Image.composite(Image.new("RGB", (TW, TH), (6, 8, 14)), im, grad)
    d = ImageDraw.Draw(im)

    def fit(t, size):
        f = font("montserrat.ttf", size, b"Black")
        while d.textlength(t, font=f) > 1180 and size > 40:
            size -= 4; f = font("montserrat.ttf", size, b"Black")
        return f
    f1, f2 = fit(l1, 84), fit(l2, 128)
    y1 = TH - 36 - f2.size - f1.size
    shd = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); sd = ImageDraw.Draw(shd)
    for t, f, y in ((l1, f1, y1), (l2, f2, y1 + f1.size)):
        sd.text((TW / 2 + 4, y + 5), t, font=f, fill=(0, 0, 0, 230), anchor="mt")
    shd = shd.filter(ImageFilter.GaussianBlur(6)); im.paste(shd, (0, 0), shd)
    d = ImageDraw.Draw(im)
    d.text((TW / 2, y1), l1, font=f1, fill=(255, 255, 255), anchor="mt", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((TW / 2, y1 + f1.size), l2, font=f2, fill=(255, 210, 63), anchor="mt", stroke_width=4, stroke_fill=(0, 0, 0))
    ft = font("montserrat.ttf", 44, b"Black"); tag = "ANIMATED"; tw = d.textlength(tag, font=ft)
    d.rounded_rectangle([TW - tw - 78, 30, TW - 30, 104], 12, fill=(232, 58, 58)); d.text((TW - 54 - tw / 2, 67), tag, font=ft, fill=(255, 255, 255), anchor="mm")
    out = os.path.join(ROOT, "renders", f"{name}_thumb.jpg"); im.save(out, quality=92)
    return out


def main(name, l1, l2, specs, *keys):
    tmp = os.path.join(ROOT, "out", f"comp_{name}"); os.makedirs(tmp, exist_ok=True)
    segs, chapters, t = [], [], 0.0
    for i, k in enumerate(keys):
        src = os.path.join(ROOT, "renders", f"afterdark_blocks-{k}_reels_9x16.mp4")
        title = json.load(open(os.path.join(ROOT, "stories", f"{k}.json")))["title"]
        png = os.path.join(tmp, f"panel_{i}.png"); panel(i + 1, len(keys), title, png)
        seg = os.path.join(tmp, f"seg_{i}.mp4"); segs.append(seg)
        chapters.append((t, title)); t += dur(src)
        if os.path.exists(seg):
            continue
        fc = ("[0:v]split=2[a][b];[a]scale=480:-2,crop=480:270,boxblur=12:2,scale=1920:1080,eq=brightness=-0.16:saturation=0.85[bg];"
              "[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[v0];[v0][1:v]overlay=0:0,setsar=1,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-loop", "1", "-i", png, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                        "-shortest", "-r", "24", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "7M", "-bufsize", "14M",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", seg + ".tmp.mp4"], check=True)
        os.replace(seg + ".tmp.mp4", seg)                  # only a whole segment is kept, so a stopped run resumes cleanly
        print("segment", i + 1, k, flush=True)
    lst = os.path.join(tmp, "list.txt"); open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    out = os.path.join(ROOT, "renders", f"afterdark_blocks-{name}_16x9.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", out], check=True)
    ch = "\n".join(f"{int(s // 60)}:{int(s % 60):02d} {ti}" for s, ti in chapters)
    open(os.path.join(ROOT, "renders", f"{name}_chapters.txt"), "w").write(ch + "\n")
    th = thumb(name, l1, l2, specs.split(","))
    print(f"{name}: {dur(out):.1f} s, {os.path.getsize(out) / 1e6:.1f} MB -> {out}\n{ch}\nthumb: {th}")


if __name__ == "__main__":
    main(*sys.argv[1:])
