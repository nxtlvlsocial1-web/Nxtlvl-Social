"""The Thumb Test v2: SMOOTH beat sync, like the reference.

The reference never stops moving (only ~20% still frames): every beat is a HIT that eases out over the beat,
characters hop and LAND on the beat, the frame pulses, and between hits things keep drifting.
Pixel art is still drawn at 270x480 (the look), but everything that moves is composited at 1080x1920 with
sub-pixel-smooth, eased motion. Uses the sprites and road art from render_v1.

  python3 build/render2.py --probe 0,5,12
  python3 build/render2.py
"""
import argparse
import math
import random
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import render_v1 as V

P, B, D, FPS = V.P, V.B, V.D, V.FPS
DUR, W, H, S = V.DUR, V.W, V.H, 4
HW, HH = W * S, H * S
FONT = str(P / "assets/fonts/PressStart2P.woff")
T8, T16, T32 = (ImageFont.truetype(FONT, n * S) for n in (8, 16, 32))
TS = ImageFont.truetype(str(P / "assets/fonts/Silkscreen.woff"), 8 * S)
bt = V.bt


# ------------------------------------------------------------------ beat envelopes
def beat_k(t):
    k = int(np.searchsorted(B, t + 1e-6)) - 1
    return k


def phase(t):
    """(k, p): last beat index and 0..1 progress to the next beat."""
    k = beat_k(t)
    if k < 0:
        return -1, max(0.0, t / B[0])
    nxt = B[k + 1] if k + 1 < len(B) else B[k] + 0.58
    return k, min(1.0, (t - B[k]) / (nxt - B[k]))


def hit(t, tau=0.12):
    k = beat_k(t)
    if k < 0:
        return 0.0
    amp = 1.0 if (k - 3) % 4 == 0 else 0.6                  # downbeats hit harder
    return amp * math.exp(-(t - B[k]) / tau)


def hop(t, h):
    """Arc that lifts between beats and LANDS on every beat."""
    _, p = phase(t)
    return 4 * p * (1 - p) * h


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def eout(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def steps_since(t, k0, n_max=10 ** 6):
    """Continuous step count from beat k0: lands on whole numbers exactly on beats, eased in between."""
    k, p = phase(t)
    if k < k0:
        return 0.0
    s = (k - k0) + ease(p)
    return min(s, n_max)


def kidx(bar, b):
    return 3 + 4 * bar + b


# ------------------------------------------------------------------ high-res sprites (4x, nearest)
def up(im, s=S):
    return im.resize((im.width * s, im.height * s), Image.NEAREST)


THUMB = [up(V.sprite_thumb(0), 8), up(V.sprite_thumb(1, True), 8)]
PHONE = up(V.PHONE)
VIEW = [[up(V.sprite_viewer(c, f), 8) for f in (0, 1)] for c in V.VCOL]
VDEAD = [up(V.sprite_viewer(c, 0, True), 8) for c in V.VCOL]
CREE = [up(V.sprite_cree(0), 8), up(V.sprite_cree(1), 8), up(V.sprite_cree(0, True), 8)]
LOGO = Image.open(P / "assets/img/logo_creedom.png").convert("RGBA")
LOGO.thumbnail((560, 150), Image.LANCZOS)


def paste(canvas, spr, cx, by, sx=1.0, sy=1.0, alpha=1.0):
    """Paste a sprite anchored at bottom-centre (cx, by) in hi-res px, with squash/stretch."""
    if sx != 1.0 or sy != 1.0:
        spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.NEAREST)
    if alpha < 1.0:
        a = spr.getchannel("A").point(lambda v: int(v * alpha)); spr = spr.copy(); spr.putalpha(a)
    canvas.alpha_composite(spr, (int(round(cx - spr.width / 2)), int(round(by - spr.height))))


def htext(canvas, s, cy, font=T8, colour=V.WHITE, hi=None, hi_col=V.YEL, scale=1.0, alpha=1.0, dy=0.0):
    """Centered pixel text drawn at hi-res, with optional pop scale, fade and slide."""
    d0 = ImageDraw.Draw(canvas)
    words = s.split(" ")
    space = d0.textlength(" ", font=font)
    tw = int(sum(d0.textlength(w, font=font) for w in words) + space * (len(words) - 1)) + 8
    th = int(font.size * 1.25) + 8
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 0
    for w in words:
        c = hi_col if hi and w.strip("?!.,'") in hi else colour
        d.text((x + S, S + 4), w, font=font, fill=V.INK)
        d.text((x, 4), w, font=font, fill=c)
        x += d.textlength(w, font=font) + space
    if scale != 1.0:
        im = im.resize((max(1, int(tw * scale)), max(1, int(th * scale))), Image.NEAREST)
    if alpha < 1.0:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im.putalpha(a)
    canvas.alpha_composite(im, (int(HW / 2 - im.width / 2), int(cy + dy - im.height / 2)))


def bubble(canvas, s, x, y, col):
    d = ImageDraw.Draw(canvas)
    wdt = int(d.textlength(s, font=T8)) + 40
    d.rectangle([x, y, x + wdt, y + 60], fill=col)
    d.rectangle([x + 4, y + 4, x + wdt - 4, y + 56], outline=V.WHITE, width=4)
    d.polygon([(x + 30, y + 60), (x + 54, y + 60), (x + 30, y + 80)], fill=col)
    d.text((x + 20, y + 18), s, font=T8, fill=V.WHITE)


# ------------------------------------------------------------------ low-res background art (smooth bits added later)
def bg_lowres(t, cam_int, road=True, scan_tile=None, flag=False, fixed=False):
    im = Image.new("RGB", (W, H), V.NIGHT); d = ImageDraw.Draw(im)
    r = random.Random(7)
    for k in range(70):                                               # twinkling stars (continuous)
        x, y = r.randint(0, W - 1), r.randint(0, H - 1)
        tw = 0.5 + 0.5 * math.sin(t * (2 + k % 5) + k)
        c = tuple(int(70 + (v - 70) * tw) for v in (255, 220, 240))
        V.px(d, x, y, c, 1 + (k % 9 == 0), 1 + (k % 9 == 0))
    if road:
        bk = beat_k(t)
        V.draw_road(d, cam_int, scan_tile, flag, fixed, bk if bk >= 0 else 0)
    return im


def grid_floor_hr(canvas, t, y0):
    """Synthwave floor: lines scroll continuously, one cell per beat."""
    d = ImageDraw.Draw(canvas)
    k, p = phase(t)
    off = (max(k, 0) + p) % 1.0
    for n in range(14):
        z = n + off
        yy = y0 + int((z ** 1.7) * 9)
        if yy < HH:
            d.line([0, yy, HW, yy], fill=V.PURP, width=4)
    for x in range(-800, HW + 800, 120):
        d.line([HW / 2 + (x - HW / 2) * 0.25, y0, x, HH], fill=V.PURP, width=4)


def sparkles(canvas, t, n=26, col=(255, 200, 235)):
    d = ImageDraw.Draw(canvas)
    r = random.Random(3)
    for k in range(n):
        x0 = r.uniform(0, HW); sp = r.uniform(40, 110); ph = r.uniform(0, HH)
        y = (ph - t * sp) % HH
        x = x0 + 20 * math.sin(t * 1.3 + k)
        s = 8 if k % 3 else 12
        a = 0.5 + 0.5 * math.sin(t * 3 + k)
        c = tuple(int(v * (0.4 + 0.6 * a)) for v in col)
        d.rectangle([x, y, x + s - 1, y + s - 1], fill=c)


# ------------------------------------------------------------------ timeline facts
COUNT_TICKS = V.COUNT_TICKS
VIEWERS, KEEP = 8, {1, 6}
DROP_K = [kidx(3, b) for b in range(4)]
K_RUN1 = kidx(2, 0)                     # first walk starts on bar 2
K_RUN2 = kidx(8, 2)                     # the march after the fix


def counter(canvas, t, cy=320):
    v = V.counter_value(t)
    last = max([c for c in COUNT_TICKS if c <= t], default=-9)
    pop = 1 + 0.45 * math.exp(-(t - last) / 0.07)
    htext(canvas, str(v), cy, T32, colour=(V.YEL if v <= 3 else V.WHITE), scale=pop)


def lines_at(t):
    if t < D[0]:
        return D[-1] * 0, [("DON'T SCROLL", ["SCROLL"], T16), ("TILL ZERO", ["ZERO"], T16)]
    if t < D[1]:
        return D[0], [("YOUR THUMB", None, T16), ("WANTS TO MOVE", ["MOVE"], T16)]
    if t < D[2]:
        return D[1], [("SO DO YOUR", None, T16), ("VIEWERS'", ["VIEWERS'"], T16)]
    if t < D[3]:
        return D[2], [("THIS IS YOUR REEL", None, T8), ("1 TILE=1 SEC", ["SEC"], T16)]
    if t < D[4]:
        return D[3], [("THEY LEFT", None, T8), ("AT 0:02", ["0:02"], T16)]
    if t < D[5]:
        return D[4], [("INSTAGRAM SHOWS YOU", None, T8), ("WHERE", ["WHERE"], T16)]
    if t < D[6]:
        return D[5], [("BUT NOT", None, T8), ("WHY", ["WHY"], T16)]
    if t < D[7]:
        return D[6], [("CREEDOM CHECKS", ["CREEDOM"], T8), ("EVERY SECOND", ["SECOND"], T16)]
    return None, []


# ------------------------------------------------------------------ the frame
def frame(t):
    k, p = phase(t)
    e = hit(t)
    canvas = Image.new("RGBA", (HW, HH), V.NIGHT + (255,))

    if t < D[2]:
        # ======== A: the phone and the nervous thumb; the last 2 beats dive smoothly into the screen
        canvas.paste(up(bg_lowres(t, 0, road=False)), (0, 0))
        grid_floor_hr(canvas, t, 1180)
        sparkles(canvas, t)
        z0 = bt(1, 2)
        if t < z0:
            ph_y = 1460 + int(10 * math.sin(t * 3.1)) - int(16 * e)
            paste(canvas, PHONE, HW / 2 - 24, ph_y, 1 + 0.02 * e, 1 - 0.02 * e)
            lean = 0.0
            if D[0] <= t < z0:                                       # the thumb leans toward the screen on the beats
                lean = math.sin(min(1, p * 2) * math.pi) * (40 if k % 2 == 0 else 14)
            thumb = THUMB[1] if (D[1] <= t and k % 2 == 0) else THUMB[0]
            paste(canvas, thumb, 760 - lean, 1480 - hop(t, 26) + 6, 1 + 0.07 * e, 1 - 0.09 * e)
        else:
            z = 1 + 5.5 * ease((t - z0) / (D[2] - z0)) ** 1.6
            ph = PHONE.resize((int(PHONE.width * z), int(PHONE.height * z)), Image.NEAREST)
            canvas.alpha_composite(ph, (int(HW / 2 - ph.width / 2 - 24 * z), int(1060 - ph.height / 2)))
    else:
        # ======== B..E: the timeline road
        cam = 0.0
        if t >= bt(8, 2):
            cam = max(0.0, steps_since(t, K_RUN2) * 29 - 90)
        scan = None
        if D[6] <= t < D[7]:
            scan = min(3, max(0, k - kidx(6, 0)))
        flag = bt(6, 3) <= t < D[8]
        fixed = t >= D[8]
        ci = int(cam)
        bg = up(bg_lowres(t, ci, True, scan, flag, fixed))
        frac = int((cam - ci) * S)
        canvas.paste(bg, (0, frac))
        # lamp glow on the beat (smooth decay), alternating sides
        glow = Image.new("RGBA", (HW, HH), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        for kk in range(-1, 12):
            y = (V.tile_y(kk, cam)) * S
            for side, lx in ((0, (V.ROAD_X0 - 10) * S), (1, (V.ROAD_X1 + 6) * S)):
                if -40 < y < HH and (kk + side + max(k, 0)) % 2 == 0:
                    g = int(110 * e)
                    if g > 4:
                        for rr_, aa in ((34, 0.35), (22, 0.6), (12, 1.0)):
                            gd.ellipse([lx + 6 - rr_, y - 10 - rr_, lx + 6 + rr_, y - 10 + rr_], fill=(255, 230, 140, int(g * aa)))
        canvas.alpha_composite(glow)
        dd = ImageDraw.Draw(canvas)
        sparkles(canvas, t, 16, (255, 170, 220))

        # viewers
        if t < D[11]:
            run2 = t >= bt(8, 2)
            for v in range(VIEWERS):
                lane, row = v % 4, v // 4
                x = (V.ROAD_X0 + 22 + lane * 34 + (row % 2) * 8) * S
                if not run2:
                    s = steps_since(t, K_RUN1, 6)
                    y = (V.ROAD_BASE - 2 - s * 12 + row * 26 + cam) * S
                    walking = s < 6
                    h = hop(t, 18) if walking else hop(t, 4)
                    if v not in KEEP:
                        kd = DROP_K[v % 4]
                        if k >= kd:
                            ft = t - B[kd]
                            if ft > 0.55:
                                continue
                            dirx = -1 if lane < 2 else 1
                            fx = x + dirx * 260 * eout(ft / 0.55)
                            fy = y - 120 * math.sin(min(1, ft / 0.55) * math.pi) + 60 * ft
                            paste(canvas, VDEAD[v], fx, fy, alpha=max(0.0, 1 - ft / 0.55))
                            if ft < 0.25:                           # pixel poof on the beat
                                r_ = 30 + 160 * (ft / 0.25)
                                for q in range(8):
                                    a_ = q * math.pi / 4
                                    qx, qy = x + math.cos(a_) * r_, y - 50 + math.sin(a_) * r_
                                    dd.rectangle([qx, qy, qx + 11, qy + 11], fill=V.WHITE)
                            continue
                    if t >= D[8] and v not in KEEP:
                        continue
                    spr = VIEW[v][int(k) % 2 if walking else 0]
                    paste(canvas, spr, x, y - h, 1 + 0.08 * e, 1 - 0.08 * e)
                else:
                    s = steps_since(t, K_RUN2)
                    y = (V.ROAD_BASE - 2 - s * 29 + row * 26 + cam) * S
                    if y < 600:
                        continue
                    paste(canvas, VIEW[v][int(k) % 2], x, y - hop(t, 26), 1 + 0.08 * e, 1 - 0.08 * e)

        # Cree: falls in, lands on the bar, then hops on every beat
        if D[6] - 0.25 <= t < D[11]:
            if t < D[6]:
                f = (t - (D[6] - 0.25)) / 0.25
                cy = 280 + (840 - 280) * f * f
            else:
                cy = 840 - hop(t, 40)
            cx = 905
            if t >= D[9]:
                cy = 1290 - hop(t, 40)
            land = math.exp(-(t - D[6]) / 0.1) if t >= D[6] else 0
            sq = 0.12 * e + 0.25 * land
            spr = CREE[2] if (k % 8 == 5) else CREE[int(k) % 2]
            paste(canvas, spr, cx, cy + spr.height, 1 + sq, 1 - sq)
            if scan is not None:                                       # beam glides tile to tile, arriving on the beat
                tile_f = min(3.0, max(0.0, (k - kidx(6, 0)) + ease(p))) if k >= kidx(6, 0) else 0.0
                ty = (V.tile_y(0, cam) - tile_f * V.TILE_H + V.TILE_H / 2) * S
                for q in range(0, 48, 6):
                    col = (255, 120, 200, 200) if (q // 6 + k) % 2 else (230, 70, 160, 200)
                    dd.line([cx - 40, cy + 120, V.ROAD_X1 * S, ty - 24 + q], fill=col, width=6)

        if flag and t < D[8]:
            bubble(canvas, "WEAK HOOK!", (V.ROAD_X0 + 30) * S, int((V.tile_y(1, cam) - 24) * S - hop(t, 10)), V.RED)
        if D[8] <= t < D[9]:
            bubble(canvas, "RESULT FIRST", (V.ROAD_X0 + 22) * S, int((V.tile_y(1, cam) - 24) * S - hop(t, 10)), V.PINK)

        # header panel
        dd.rectangle([0, 0, HW, 146 * S], fill=V.NIGHT + (255,))
        for xx in range(0, HW, 16):
            on = (xx // 16 + max(k, 0)) % 2
            dd.rectangle([xx, 146 * S, xx + 7, 146 * S + 7], fill=(V.PINK if on else V.PURP))

    # ======== header text (all scenes up to the twist)
    if t < D[7]:
        counter(canvas, t)
    t0, lines = lines_at(t)
    if lines:
        a = 1.0 if t0 == 0 else eout((t - t0) / 0.18)
        for n, (s_, hi, font) in enumerate(lines):
            cy = 430 if n == 0 else 524
            if lines[0][2] == T8:
                cy = 420 if n == 0 else 500
            hc = V.LPINK if D[5] <= t < D[7] else V.YEL
            htext(canvas, s_, cy, font, hi=hi, hi_col=hc, scale=1 + 0.05 * e, alpha=a, dy=30 * (1 - a) + 10 * n * (1 - a))

    if D[7] <= t < D[9]:
        dd = ImageDraw.Draw(canvas)
        if t < D[8]:
            fl = math.exp(-(t - D[7]) / 0.09)
            htext(canvas, "0", 320, T32, colour=V.YEL, scale=1 + 0.6 * fl)
            a = eout((t - D[7]) / 0.2)
            htext(canvas, "DID YOU", 432, T16, scale=1 + 0.05 * e, alpha=a)
            htext(canvas, "MAKE IT?", 512, T16, colour=V.YEL, scale=1 + 0.05 * e, alpha=a)
            if t >= bt(7, 2):
                htext(canvas, "YOUR VIEWERS DIDN'T", 578, T8, hi=["DIDN'T"], alpha=eout((t - bt(7, 2)) / 0.18))
        else:
            a = eout((t - D[8]) / 0.2)
            htext(canvas, "FIX THE SECOND", 300, T8, hi=["SECOND"], hi_col=V.LPINK, alpha=a)
            htext(canvas, "THEY LEAVE", 370, T16, scale=1 + 0.05 * e, alpha=a)
    if D[9] <= t < D[11]:
        s = steps_since(t, K_RUN2)
        passed = max(1, min(9, int((30 + s * 29) // V.TILE_H)))
        htext(canvas, "8/8 STILL WATCHING", 272, T8, hi=["8/8"])
        htext(canvas, f"PAST 0:{passed:02d}", 340, T16, colour=V.YEL, scale=1 + 0.06 * e)
        dd = ImageDraw.Draw(canvas)
        dd.rectangle([HW / 2 - 124, 390, HW / 2 + 124, 434], fill=V.PINK)
        htext(canvas, "EXAMPLE", 412, TS)
        if t >= D[10]:
            a = eout((t - D[10]) / 0.18)
            htext(canvas, "CHECK BEFORE", 470, T8, alpha=a)
            htext(canvas, "YOU POST", 530, T16, hi=["POST"], hi_col=V.LPINK, scale=1 + 0.05 * e, alpha=a)

    # ======== F: end card
    if t >= D[11]:
        canvas = Image.new("RGBA", (HW, HH), V.NIGHT + (255,))
        canvas.paste(up(bg_lowres(t, 0, road=False)), (0, 0))
        grid_floor_hr(canvas, t, 1200)
        sparkles(canvas, t)
        dd = ImageDraw.Draw(canvas)
        a = eout((t - D[11]) / 0.3)
        cy = 420 + 260 * (1 - a)
        dd.rectangle([200, cy, HW - 200, cy + 240], fill=V.WHITE)
        dd.rectangle([212, cy + 12, HW - 212, cy + 228], outline=V.PINK, width=10)
        canvas.alpha_composite(LOGO, (int(HW / 2 - LOGO.width / 2), int(cy + 120 - LOGO.height / 2)))
        big = CREE[int(k) % 2].resize((300, 300), Image.NEAREST)
        paste(canvas, big, HW / 2, 1080 - hop(t, 50), 1 + 0.1 * e, 1 - 0.1 * e)
        htext(canvas, "TEST YOUR REEL", 1170, T8, alpha=a)
        htext(canvas, "BEFORE YOU POST", 1230, T8, hi=["POST"], hi_col=V.LPINK, alpha=a)
        htext(canvas, "CREEDOM.AI", 1330, T16, colour=V.YEL, scale=1 + 0.05 * e, alpha=a)

    # ======== flashes and the global beat pulse
    rgb = canvas.convert("RGB")
    for tf in (D[7], D[8], D[11]):
        if 0 <= t - tf < 0.25:
            f = 0.85 * (1 - (t - tf) / 0.25)
            rgb = Image.blend(rgb, Image.new("RGB", rgb.size, (255, 250, 255)), f)
    z = 1 + 0.022 * e
    if z > 1.001:
        wz, hz = int(HW / z), int(HH / z)
        rgb = rgb.crop(((HW - wz) // 2, (HH - hz) // 2, (HW - wz) // 2 + wz, (HH - hz) // 2 + hz)).resize((HW, HH), Image.BILINEAR)
    a = np.asarray(rgb, np.float32)
    a[3::4] *= 0.88                                                     # faint scanlines
    return a.astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", default="")
    a = ap.parse_args()
    out = P / "renders"; out.mkdir(exist_ok=True)
    if a.probe:
        (out / "probe").mkdir(exist_ok=True)
        for s in a.probe.split(","):
            t = float(s)
            Image.fromarray(frame(t)).resize((540, 960), Image.NEAREST).save(out / f"probe/t{t:06.2f}.png")
        return
    n = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{HW}x{HH}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(out / "master2.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close(); ff.wait()
    print("wrote", out / "master2.mp4", n, "frames")


if __name__ == "__main__":
    main()
