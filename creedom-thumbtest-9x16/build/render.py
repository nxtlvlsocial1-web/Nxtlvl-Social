"""Creedom "The Thumb Test": 8-bit pixel-art, music-only, beat-stepped.

Every frame is drawn as real pixel art at 270x480 and scaled 4x (hard edges, faint scanlines) to 1080x1920.
Like the reference reels, the picture steps ON THE BEAT: characters bob, viewers walk, stars twinkle and the camera
moves once per beat; the counter ticks every two beats (15 -> 0 lands on the bar line at 18.2 s).

  python3 build/render.py --probe 0,5,12      # stills -> renders/probe/
  python3 build/render.py                     # full silent video -> renders/master.mp4
"""
import argparse
import json
import math
import pathlib
import random
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

P = pathlib.Path(__file__).resolve().parent.parent
A = json.loads((P / "plan/audiomap.json").read_text())
B = A["grid"]["beats_sec"]
D = A["grid"]["downbeats_sec"]
DUR, FPS, W, H = 29.3, 42, 270, 480
F8 = ImageFont.truetype(str(P / "assets/fonts/PressStart2P.woff"), 8)
F16 = ImageFont.truetype(str(P / "assets/fonts/PressStart2P.woff"), 16)
F24 = ImageFont.truetype(str(P / "assets/fonts/PressStart2P.woff"), 24)
F32 = ImageFont.truetype(str(P / "assets/fonts/PressStart2P.woff"), 32)
FS = ImageFont.truetype(str(P / "assets/fonts/Silkscreen.woff"), 8)

INK, NIGHT, PURP = (26, 16, 32), (38, 20, 52), (64, 30, 84)
PINK, LPINK, BLUSH, WHITE = (243, 67, 162), (255, 140, 204), (255, 198, 224), (255, 246, 251)
YEL, RED, GRN, ORNG = (255, 216, 74), (235, 60, 70), (120, 230, 150), (255, 170, 60)
SKIN, SKIN2, NAIL = (242, 180, 140), (214, 140, 106), (255, 220, 200)
ROAD, ROAD2 = (54, 32, 70), (70, 42, 90)


def bt(bar, k):
    return B[3 + 4 * bar + k] if bar >= 0 else B[k]


def beat_index(t):
    """Index of the last beat at or before t (-1 before the first beat)."""
    i = -1
    for j, b in enumerate(B):
        if b <= t + 1e-6:
            i = j
    if t > B[-1]:
        i = len(B) - 1 + int((t - B[-1]) / 0.58)
    return i


def since(t, t0):
    return t - t0


# ------------------------------------------------------------------ sprites (drawn once)
def px(d, x, y, c, w=1, h=1):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def sprite_thumb(look=0, sweat=False):
    im = Image.new("RGBA", (44, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 4, 37, 63], 14, fill=SKIN2)
    d.rounded_rectangle([8, 4, 37, 63], 14, fill=SKIN)
    d.rounded_rectangle([12, 6, 32, 24], 8, fill=NAIL)                 # nail
    px(d, 14, 8, WHITE, 6, 2)
    for ex in (14, 26):                                                 # eyes
        d.rectangle([ex, 30, ex + 5, 37], fill=WHITE)
        px(d, ex + 2 + look, 32, INK, 3, 4)
    d.line([13, 27, 19, 29], fill=SKIN2, width=1); d.line([25, 29, 31, 27], fill=SKIN2, width=1)   # worried brows
    d.rectangle([18, 43, 25, 45], fill=SKIN2)                          # nervous mouth
    for k in range(3):
        px(d, 9, 48 + k * 4, SKIN2, 5, 1)                               # knuckle lines
    if sweat:
        d.polygon([(39, 22), (42, 29), (36, 29)], fill=(140, 200, 255)); px(d, 37, 29, (140, 200, 255), 5, 3)
    return im


def sprite_phone(screen_kind=0):
    im = Image.new("RGBA", (112, 196), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 111, 195], 14, fill=(16, 14, 22))
    d.rounded_rectangle([2, 2, 109, 193], 12, fill=(30, 26, 40))
    for y in range(8, 188):                                             # screen gradient, banded like 8-bit
        f = (y - 8) / 180
        band = int(f * 6) / 6
        c = tuple(int(a + (b - a) * band) for a, b in zip((255, 140, 80), PINK))
        d.line([7, y, 104, y], fill=c)
    d.rectangle([42, 10, 69, 14], fill=(16, 14, 22))                    # notch
    d.rectangle([16, 70, 95, 88], fill=WHITE)
    d.text((22, 75), "WAIT FOR IT", font=FS, fill=INK)
    for k in range(3):
        d.rectangle([92, 120 + k * 14, 99, 127 + k * 14], fill=WHITE)
    d.rectangle([12, 168, 50, 171], fill=WHITE); d.rectangle([12, 176, 70, 178], fill=BLUSH)
    return im


def sprite_viewer(colour, frame=0, dead=False):
    im = Image.new("RGBA", (10, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([2, 0, 7, 5], fill=(250, 214, 180))                     # head
    if dead:
        px(d, 3, 2, INK); px(d, 6, 2, INK)
        px(d, 3, 3, INK); px(d, 6, 3, INK)
    else:
        px(d, 3, 2, INK, 1, 2); px(d, 6, 2, INK, 1, 2)
    d.rectangle([1, 6, 8, 10], fill=colour)                             # body
    if frame == 0:
        px(d, 2, 11, INK, 2, 3); px(d, 6, 11, INK, 2, 2)
    else:
        px(d, 2, 11, INK, 2, 2); px(d, 6, 11, INK, 2, 3)
    return im


def sprite_cree(frame=0, blink=False):
    im = Image.new("RGBA", (34, 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([3, 2, 31, 31], fill=(214, 70, 150))
    d.ellipse([4, 2, 30, 29], fill=(247, 130, 190))
    d.ellipse([7, 4, 18, 10], fill=(255, 190, 222))                     # highlight
    arm = 0 if frame == 0 else -2
    d.ellipse([0, 17 + arm, 6, 24 + arm], fill=(232, 100, 170)); d.ellipse([28, 17 - arm, 34, 24 - arm], fill=(232, 100, 170))
    for ex in (9, 19):
        if blink:
            d.rectangle([ex, 12, ex + 6, 13], fill=INK)
        else:
            d.ellipse([ex, 8, ex + 6, 16], fill=WHITE)
            d.rectangle([ex + 2, 10, ex + 5, 15], fill=INK)
            px(d, ex + 4, 10, WHITE)
    d.polygon([(15, 17), (19, 17), (17, 20)], fill=ORNG)                 # beak
    d.rectangle([9, 30, 14, 33], fill=ORNG); d.rectangle([20, 30, 25, 33], fill=ORNG)
    return im


THUMB = [s.resize((88, 128), Image.NEAREST) for s in (sprite_thumb(0), sprite_thumb(1, True), sprite_thumb(-1))]
PHONE = sprite_phone()
VCOL = [(90, 170, 255), PINK, YEL, GRN, (180, 120, 255), ORNG, (90, 220, 220), LPINK, (255, 120, 120), (140, 200, 120), (255, 200, 120), (200, 160, 255)]
VIEW = [[sprite_viewer(c, f).resize((20, 28), Image.NEAREST) for f in (0, 1)] for c in VCOL]
VDEAD = [sprite_viewer(c, 0, True).resize((20, 28), Image.NEAREST) for c in VCOL]
CREE = [s.resize((64, 64), Image.NEAREST) for s in (sprite_cree(0), sprite_cree(1), sprite_cree(0, True))]
logo = Image.open(P / "assets/img/logo_creedom.png").convert("RGBA")
logo.thumbnail((150, 40), Image.NEAREST)
LOGO = logo


# ------------------------------------------------------------------ helpers
def text(d, s, y, font=F8, colour=WHITE, hi=None, hi_col=YEL, shadow=True, x=None):
    """Centered pixel text; words in `hi` are drawn in hi_col."""
    words = s.split(" ")
    space = d.textlength(" ", font=font)
    total = sum(d.textlength(w, font=font) for w in words) + space * (len(words) - 1)
    cx = int((W - total) / 2) if x is None else x
    for w in words:
        c = hi_col if hi and w.strip("?!.,") in hi else colour
        if shadow:
            d.text((cx + 1, y + 1), w, font=font, fill=INK)
        d.text((cx, y), w, font=font, fill=c)
        cx += int(d.textlength(w, font=font) + space)


def stars(d, bi, dim=False):
    r = random.Random(7)
    for k in range(60):
        x, y = r.randint(0, W - 1), r.randint(0, H - 1)
        on = (k + bi) % 3 != 0
        c = (120, 90, 150) if dim else ((255, 220, 240) if on else (110, 70, 130))
        px(d, x, y, c, 1 + (k % 7 == 0), 1 + (k % 7 == 0))


def grid_floor(d, bi, y0=250):
    for k in range(0, 9):                                               # synthwave floor lines that step on the beat
        yy = y0 + int(((k + (bi % 2) * 0.5) ** 1.6) * 3)
        if yy < H:
            d.line([0, yy, W, yy], fill=PURP)
    for x in range(-200, W + 200, 30):
        d.line([135 + (x - 135) * 0.25, y0, x, H], fill=PURP)


COUNT_TICKS = [B[3 + 2 * k] for k in range(15)]          # 15 -> 0, the 0 lands on D[7]


def counter_value(t):
    return 15 - sum(1 for c in COUNT_TICKS if t >= c)


def draw_counter(d, t, y=64):
    v = counter_value(t)
    last = max([c for c in COUNT_TICKS if c <= t], default=-9)
    pop = (t - last) < 0.07
    font = F32
    s = str(v)
    wdt = d.textlength(s, font=font)
    x = int((W - wdt) / 2)
    yy = y - (2 if pop else 0)
    d.text((x + 2, yy + 3), s, font=font, fill=PINK)
    d.text((x, yy), s, font=font, fill=(YEL if v <= 3 else WHITE))


# road with second tiles (world coords; camera offset `cam` scrolls the world down)
TILE_H, ROAD_X0, ROAD_X1, ROAD_BASE = 58, 62, 208, 376


def tile_y(k, cam):
    """Top y of tile k (k=0 is 0:01, nearest)."""
    return ROAD_BASE - (k + 1) * TILE_H + cam


def draw_road(d, cam, scan=None, flag=False, fixed=False, bi=0):
    for x in range(0, W, 10):                                           # side ground with pixel tufts
        for y in range(40, H, 12):
            if (x * 7 + y * 3) % 23 == 0:
                px(d, x, y + (cam % 12), (80, 40, 100), 2, 1)
    d.rectangle([ROAD_X0 - 4, 0, ROAD_X1 + 4, H], fill=(30, 18, 40))
    for k in range(-1, 12):
        y = tile_y(k, cam)
        if y > H or y + TILE_H < 0:
            continue
        col = ROAD if k % 2 == 0 else ROAD2
        if k == 1 and flag:
            col = (120, 30, 50) if bi % 2 == 0 else (160, 40, 60)
        if k == 1 and fixed:
            col = (90, 40, 110)
        d.rectangle([ROAD_X0, y, ROAD_X1, y + TILE_H - 1], fill=col)
        d.line([ROAD_X0, y, ROAD_X1, y], fill=(90, 60, 110))
        for xx in range(ROAD_X0 + 8, ROAD_X1 - 4, 16):                  # dashed centre line pixels
            pass
        if k >= 0:
            label = f"0:{k + 1:02d}"
            lc = YEL if (k == 1 and (flag or fixed)) else BLUSH
            d.text((16, y + TILE_H // 2 - 4), label, font=FS, fill=lc)
        if scan is not None and k == scan:
            d.rectangle([ROAD_X0, y, ROAD_X1, y + TILE_H - 1], outline=PINK, width=2)
            for yy in range(y + 2, y + TILE_H - 2, 3):
                d.line([ROAD_X0 + 2, yy, ROAD_X1 - 2, yy], fill=(255, 120, 200) if (yy + bi) % 2 else (230, 90, 170))
        if k == 1 and fixed:
            for sx in range(ROAD_X0 + 6, ROAD_X1, 18):
                px(d, sx + (bi % 2) * 4, y + 6 + (sx % 5) * 6, YEL, 2, 2)
    for k in range(-1, 12):                                             # lamp posts, lights flip on every beat
        y = tile_y(k, cam)
        for side, lx in ((0, ROAD_X0 - 10), (1, ROAD_X1 + 6)):
            if -10 < y < H:
                d.rectangle([lx + 1, y, lx + 2, y + 16], fill=(90, 60, 110))
                on = (k + side + bi) % 2 == 0
                d.rectangle([lx - 1, y - 4, lx + 4, y + 1], fill=(YEL if on else (90, 70, 60)))
                if on:
                    px(d, lx - 2, y - 5, (255, 240, 170), 8, 1)
    # start line
    y0 = ROAD_BASE + cam
    for xx in range(ROAD_X0, ROAD_X1, 8):
        px(d, xx, y0, WHITE if (xx // 8) % 2 == 0 else INK, 4, 4)


def bubble(d, s, x, y, col=RED, fg=WHITE, font=F8):
    wdt = int(d.textlength(s, font=font)) + 10
    d.rectangle([x, y, x + wdt, y + 15], fill=col)
    d.rectangle([x + 1, y + 1, x + wdt - 1, y + 14], outline=WHITE)
    d.polygon([(x + 8, y + 15), (x + 14, y + 15), (x + 8, y + 20)], fill=col)
    d.text((x + 5, y + 4), s, font=font, fill=fg)


# ------------------------------------------------------------------ the film: one function of t
VIEWERS = 8
KEEP = {1, 6}                     # who survives 0:02 in the first run
DROP_AT = [bt(3, 0), bt(3, 1), bt(3, 2), bt(3, 3)]


def frame(t):
    im = Image.new("RGB", (W, H), NIGHT); d = ImageDraw.Draw(im)
    bi = beat_index(t)

    # ---------------- A: the phone and the nervous thumb (0 .. D2)
    if t < D[2]:
        stars(d, bi)
        grid_floor(d, bi, 300)
        bob = (bi % 2)
        zoom_t = t >= bt(1, 2)                                          # last 2 beats: dive into the screen, stepped
        if not zoom_t:
            im.paste(PHONE, (79, 168 + bob), PHONE)
            tf = 1 if (D[1] <= t < bt(1, 2) and bi % 2 == 0) else (2 if t >= D[0] and bi % 4 == 3 else 0)
            th = THUMB[tf]
            tx, ty = 156, 226 - (14 if tf == 1 else 0) + bob
            im.paste(th, (tx, ty), th)
        else:
            step = 1 + sum(1 for b in (bt(1, 2), bt(1, 3)) if t >= b)
            sc = (2, 4, 6)[step - 1]
            big = PHONE.resize((PHONE.width * sc, PHONE.height * sc), Image.NEAREST)
            im.paste(big, (135 - big.width // 2, 264 - big.height // 2), big)
        draw_counter(d, t)
        if t < D[0]:
            text(d, "DON'T SCROLL", 108, F16, hi=["SCROLL"])
            text(d, "TILL ZERO", 130, F16, hi=["ZERO"])
        elif t < D[1]:
            text(d, "YOUR THUMB", 108, F16)
            text(d, "WANTS TO MOVE", 130, F16, hi=["MOVE"])
        else:
            text(d, "SO DO YOUR", 108, F16)
            text(d, "VIEWERS'", 130, F16, hi=["VIEWERS'"])
        return im

    # ---------------- B..E: inside the reel, the timeline road
    cam = 0
    msteps = max(0, beat_index(t) - (3 + 4 * 8 + 2)) if t >= bt(8, 2) else 0
    cam = max(0, msteps * 29 - 90)                                       # the camera follows the march, one step per beat
    stars(d, bi, dim=True)
    scan = None
    if D[6] <= t < D[7]:
        scan = min(3, beat_index(t) - (3 + 4 * 6))
    flag = bt(6, 3) <= t < D[8]
    fixed = t >= D[8]
    if t < D[11]:
        draw_road(d, cam, scan, flag, fixed, bi)

    # viewers
    if t < D[11]:
        run2 = t >= bt(8, 2)
        for v in range(VIEWERS):
            lane, row = v % 4, v // 4
            x = ROAD_X0 + 12 + lane * 34 + (row % 2) * 8
            if not run2:
                steps = max(0, beat_index(t) - (3 + 4 * 2))
                ymax_steps = 6
                y = ROAD_BASE - 30 - min(steps, ymax_steps) * 12 + row * 26 + cam
                dead_t = DROP_AT[v % 4] if v not in KEEP else None
                if dead_t is not None and t >= dead_t:
                    fall = beat_index(t) - beat_index(dead_t)
                    if fall == 0:                                        # pixel poof on the beat they leave
                        spr = VDEAD[v]
                        for k in range(8):
                            a_ = k * math.pi / 4
                            px(d, int(x + 10 + math.cos(a_) * 14), int(y + 14 + math.sin(a_) * 14), WHITE, 2, 2)
                    elif fall <= 2:
                        spr = VDEAD[v]
                        x = x + (-1 if lane < 2 else 1) * (fall * 26)
                        y = y + fall * 10
                    else:
                        continue
                else:
                    spr = VIEW[v][bi % 2 if steps < ymax_steps else 0]
                if t >= D[8] and v not in KEEP:
                    continue
            else:
                y = ROAD_BASE - 30 - msteps * 29 + row * 26 + cam
                if y < 40:
                    continue
                spr = VIEW[v][bi % 2]
            im.paste(spr, (int(x), int(y)), spr)

    # Cree
    if D[6] - 0.1 <= t < D[11]:
        drop = max(0.0, 1 - (t - (D[6] - 0.1)) / 0.25)
        cx, cy = 200, int(180 - drop * 170)
        if t >= D[9]:
            cx, cy = 202, 300
        cf = CREE[2] if (bi % 8 == 5) else CREE[bi % 2]
        im.paste(cf, (cx, cy + (bi % 2) * 2), cf)
        if scan is not None and scan >= 0:
            ty = tile_y(scan, cam) + TILE_H // 2
            for k in range(0, 12, 2):                                   # stepped scanner beam
                d.line([cx + 4, cy + 30, ROAD_X1, ty - 6 + k], fill=(255, 120, 200) if (k + bi) % 4 else (230, 70, 160))

    # bubbles
    if flag and t < D[8]:
        bubble(d, "WEAK HOOK!", ROAD_X0 + 30, tile_y(1, cam) - 22 + (bi % 2))
    if D[8] <= t < D[9]:
        bubble(d, "RESULT FIRST", ROAD_X0 + 22, tile_y(1, cam) - 22 + (bi % 2), PINK)

    # top HUD: counter until 0, then the twist
    d.rectangle([0, 0, W, 146], fill=NIGHT)
    for xx in range(0, W, 4):
        px(d, xx, 146, PINK if (xx // 4 + bi) % 2 else PURP, 2, 2)
    if t < D[7]:
        draw_counter(d, t)
    lines = []
    if t < D[3]:
        lines = [("THIS IS YOUR REEL", None), ("1 TILE=1 SEC", ["SEC"])]
    elif t < D[4]:
        lines = [("THEY LEFT", None), ("AT 0:02", ["0:02"])]
    elif t < D[5]:
        lines = [("INSTAGRAM SHOWS YOU", None), ("WHERE", ["WHERE"])]
    elif t < D[6]:
        lines = [("BUT NOT", None), ("WHY", ["WHY"])]
    elif t < D[7]:
        lines = [("CREEDOM CHECKS", ["CREEDOM"]), ("EVERY SECOND", ["SECOND"])]
    if lines:
        for k, (s, hi) in enumerate(lines):
            text(d, s, 104 + k * 14, F8 if k == 0 else F16, hi=hi, hi_col=(LPINK if D[5] <= t < D[7] else YEL))
    if D[7] <= t < D[9]:                                                 # the twist
        if t < D[8]:
            flash = (t - D[7]) < 0.08
            if flash:
                d.rectangle([0, 0, W, H], fill=WHITE)
            text(d, "0", 64, F32, colour=YEL)
            text(d, "DID YOU", 104, F16)
            text(d, "MAKE IT?", 124, F16, colour=YEL)
            if t >= bt(7, 2):
                text(d, "YOUR VIEWERS DIDN'T", 148, F8, hi=["DIDN'T"])
        else:
            text(d, "FIX THE SECOND", 70, F8, hi=["SECOND"], hi_col=LPINK)
            text(d, "THEY LEAVE", 86, F16)
    if D[9] <= t < D[11]:
        passed = max(1, min(9, (30 + msteps * 29) // TILE_H))
        text(d, "8/8 STILL WATCHING", 64, F8, hi=["8/8"])
        text(d, f"PAST 0:{passed:02d}", 78, F16, colour=YEL)
        px(d, 104, 98, PINK, 62, 11)
        text(d, "EXAMPLE", 100, FS, shadow=False)
        if t >= D[10]:
            text(d, "CHECK BEFORE", 114, F8)
            text(d, "YOU POST", 126, F16, hi=["POST"], hi_col=LPINK)

    # ---------------- F: end card
    if t >= D[11]:
        d.rectangle([0, 0, W, H], fill=NIGHT)
        stars(d, bi)
        grid_floor(d, bi, 300)
        d.rectangle([55, 120, 215, 172], fill=WHITE)
        d.rectangle([57, 122, 213, 170], outline=PINK, width=2)
        im.paste(LOGO, (135 - LOGO.width // 2, 146 - LOGO.height // 2), LOGO)
        cf = CREE[bi % 2]
        big = cf.resize((68, 68), Image.NEAREST)
        im.paste(big, (101, 196 + (bi % 2) * 2), big)
        text(d, "TEST YOUR REEL", 286, F8)
        text(d, "BEFORE YOU POST", 300, F8, hi=["POST"], hi_col=LPINK)
        text(d, "CREEDOM.AI", 326, F16, colour=YEL)
    return im


SCAN = None


def upscale(img):
    a = np.asarray(img, np.uint8)
    a = a.repeat(4, axis=0).repeat(4, axis=1)
    global SCAN
    if SCAN is None:
        SCAN = np.ones((H * 4, 1, 1), np.float32); SCAN[3::4] = 0.86
    return (a * SCAN).astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", default="")
    a = ap.parse_args()
    out = P / "renders"; out.mkdir(exist_ok=True)
    if a.probe:
        (out / "probe").mkdir(exist_ok=True)
        for s in a.probe.split(","):
            t = float(s)
            Image.fromarray(upscale(frame(t))).resize((540, 960), Image.NEAREST).save(out / f"probe/t{t:06.2f}.png")
        return
    n = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W * 4}x{H * 4}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", str(out / "master.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(upscale(frame(i / FPS)).tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", out / "master.mp4", n, "frames")


if __name__ == "__main__":
    main()
