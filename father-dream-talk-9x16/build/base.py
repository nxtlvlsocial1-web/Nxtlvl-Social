"""Picture under the captions: the tight cut of both raw clips, framed on his face, cleaned and graded, with the stock
cutaways laid in. No text here. python base.py W N  (renders part W of N) ; needs RAW=folder with main.mp4 end.mp4 face.json px/"""
import json, os, subprocess, sys
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW = os.environ["RAW"]
cv2.setNumThreads(1); FPS = 30
K = json.load(open(f"{ROOT}/plan/keep.json")); FACE = json.load(open(f"{RAW}/face.json")); CAP = json.load(open(f"{ROOT}/plan/captions.json"))
E = K["end"][:3]                                              # the 4th sound is only his hands: silent close on the gesture
CLOSE = (5.62, 6.82, 1.9)                                     # source in, out, seconds on screen
SEG = []; t = 0
for n, L in (("main", K["main"]), ("end", E)):
    for a, b in L: SEG.append((t, t + b - a, n, a, 1.0)); t += b - a
SPEECH = t; SEG.append((t, t + CLOSE[2], "end", CLOSE[0], (CLOSE[1] - CLOSE[0]) / CLOSE[2])); DUR = t + CLOSE[2]; NF = int(round(DUR * FPS))
# (source, in, out on our timeline, start in source, crop centre 0..1, brightness, kind); full = upright cutaway, film = archive picture in a
# mount, photo = slow push on a still, hall = the archive film on a cinema screen
BR = [("a_title", 8.17, 10.38, 0, .5, 1.5, "film"), ("7989632", 21.62, 25.73, 1, .5, 1.0, "hall"), ("28002581", 28.46, 31.32, .5, .62, 1.0, "full"), ("a_court", 31.32, 33.74, 1, .5, 1.0, "film"),
      ("com/Phalke.jpg", 36.75, 39.76, 0, .5, .95, "photo"), ("31700496", 39.76, 41.78, 3, .62, .95, "full"), ("30400506", 43.91, 46.60, 2, .55, .95, "full"),
      ("com/Ardeshir_Irani_recording_Alam_Ara,_1931.jpg", 52.40, 54.41, 0, .52, .85, "photo"), ("31005821", 74.50, 76.94, 1, .66, .92, "full"), ("18826246", 77.74, 81.09, 1, .5, .95, "full"),
      ("a_mother", 85.28, 87.61, 1.5, .5, 1.0, "film"), ("19847790", 89.71, 91.74, 32, .54, .95, "full"), ("3978636", 101.20, 103.37, .2, .27, .92, "full"), ("a_crowd", 111.17, 115.20, 1.5, .5, 1.25, "film"),
      ("20613696", 118.29, 121.25, 2, .60, .9, "full"), ("12851353", 128.20, 130.84, 0, .56, .92, "full"), ("a_father", 133.57, 136.45, 1, .5, 1.25, "film"),
      ("36604691", 173.51, 176.39, 1.2, .50, 1.35, "full"), ("ph/29451109.jpg", 181.64, 185.90, 0, .5, .95, "photo"),
      ("28212383", 191.48, 193.83, 1, .5, .92, "full"), ("a_play1", 201.31, 205.63, .5, .5, 1.0, "film"), ("18294277", 228.90, 231.77, 2, .5, .95, "full"), ("19847790", 236.58, 239.27, 5, .40, .92, "full"),
      ("36604692", 261.66, 264.95, .8, .55, 1.4, "full"), ("27998523", 265.08, 267.53, 1, .5, .95, "full"), ("32244980", 267.53, 270.03, 1, .5, .95, "full"), ("ph/31843397.jpg", 276.19, 279.90, 0, .52, .9, "photo"),
      ("31577887", 284.15, 287.39, 14, .5, .95, "full"), ("20038088", 293.95, 296.04, 1, .55, .95, "full"), ("35429370", 296.04, 298.34, 2, .5, .95, "full"), ("38492077", 306.06, 308.59, 1, .50, 1.1, "full"),
      ("32203348", 313.20, 316.75, 1, .55, 1.0, "full"), ("a_court", 318.62, 320.25, 0, .5, 1.0, "film"), ("a_play2", 320.25, 321.95, 2.5, .5, 1.0, "film"), ("a_play3", 321.95, 323.68, 1.5, .5, 1.0, "film"),
      ("36879537", 327.10, 330.60, 1, .62, .92, "full"), ("31700496", 352.28, 354.13, 8, .62, .95, "full")]
CARDS = json.load(open(f"{ROOT}/plan/cards.json")) if os.path.exists(f"{ROOT}/plan/cards.json") else []
def has_card(a, b): return any(c[0] < b and c[1] > a for c in CARDS)
# framing changes: on a cut that sits at a caption start, every 3 to 6 s, so a jump cut reads as a change of angle
joins = np.array([s[0] for s in SEG]); shots = [0.0]
for c in CAP:
    j = joins[np.argmin(abs(joins - c["t0"]))]
    if abs(j - c["t0"]) < .16 and j - shots[-1] >= 3.0 and j < SPEECH - 2.2: shots.append(float(j))
hard = float([s for s in SEG if s[2] == "end"][0][0]); shots = [s for s in shots if abs(s - hard) > 1.6 or s == 0] + [hard]
shots = sorted(set(shots)); shots.append(DUR); SH = []; W3 = {"wide": 446, "mid": 404, "tight": 366}; last = ""; f = 0
for a, b in zip(shots, shots[1:]):
    k = "wide" if has_card(a, b) else ["mid", "tight"][f % 2]; f += k != "wide"
    if k == last == "wide": k = "mid"                         # a card can also sit over the medium framing
    if k == last: k = "tight" if k == "mid" else "mid"
    if k == "tight" and has_card(a, b): k = "wide"
    if a == hard: k = "wide"
    last = k; pts = []
    for s in SEG:
        if s[0] < b and s[1] > a:
            u = s[3] + max(0, a - s[0]) * s[4]; v = s[3] + (min(b, s[1]) - s[0]) * s[4]
            pts += [(q[1], q[2]) for q in FACE[s[2]] if q[1] and u - .5 <= q[0] <= v + .5]
    p = np.median(np.array(pts), 0) if pts else (207, 501)
    SH.append((a, b, W3[k], float(p[0]), float(p[1]), k))
xx = np.linspace(-1, 1, 1080, dtype=np.float32)[None]; yy = np.linspace(0, 1, 1920, dtype=np.float32)[:, None]
def lut(k): return (np.clip(k, 0, 1) * 255).astype(np.uint8)
x = np.arange(256) / 255; k = np.clip((x - .05) / .95, 0, 1); k = k ** .90; k = k + (k * k * (3 - 2 * k) - k) * .30
LUT = np.dstack([lut(k * .985), lut(k), lut(k * 1.015)]).reshape(1, 256, 3)        # BGR, a touch warm
def shade(cx, cy):
    """soft falloff: ceiling a little down for the cards, lower third a little down for the captions, his face lifted"""
    v = 1 - .17 * np.clip((.36 - yy) / .36, 0, 1) ** .8 - .16 * np.clip((yy - .62) / .16, 0, 1) * np.clip((1.02 - yy) / .16, 0, 1) - .10 * np.clip(abs(xx) - .55, 0, 1)
    return (v + .15 * np.exp(-(((xx - (cx / 540 - 1)) / .30) ** 2 + ((yy - cy / 1920) / .115) ** 2)))[..., None].astype(np.float32)
def speaker(fr, sh, tt):
    a, b, w, cx, cy, _ = sh; w = w * (1 - .030 * min(1, (tt - a) / 6)); h = w * 16 / 9
    X = np.clip(cx - w / 2, 0, 480 - w); Y = np.clip(cy - h * .42, 0, 864 - h)
    fr = cv2.addWeighted(fr, 1.8, cv2.GaussianBlur(fr, (0, 0), .92), -.8, 0)       # sharpen before the upscale: same look, far less work
    im = cv2.warpAffine(fr, np.float32([[1080 / w, 0, -X * 1080 / w], [0, 1920 / h, -Y * 1920 / h]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    im = cv2.LUT(im, LUT)
    key = (sh[0],); fcx, fcy = (cx - X) * 1080 / w, (cy - Y) * 1920 / h
    if speaker.k != key: speaker.k, speaker.s = key, np.clip(shade(fcx, fcy).repeat(3, 2) * 128, 0, 255).astype(np.uint8)
    return cv2.multiply(im, speaker.s, scale=1 / 128)
speaker.k = None
BS = (1 - .30 * np.clip((yy - .58) / .14, 0, 1) - .22 * np.clip((.30 - yy) / .30, 0, 1)).repeat(1080, 1)[..., None].repeat(3, 2).astype(np.float32)
MX, MY, MW, MH = 40, 500, 1000, 750                           # the archive picture's mount
def rounded(w, h, r):
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for q in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)): cv2.circle(m, q, r, 255, -1, cv2.LINE_AA)
    return (m / 255.0).astype(np.float32)[..., None]
MASK = rounded(MW, MH, 14); WARM = np.float32([.90, .97, 1.0])
class Clip:
    """one cutaway; reads forward only"""
    def __init__(s, b): s.b = b; s.c = None; s.im = None; s.sf = None
    def read(s, u):
        if s.c is None: s.c = cv2.VideoCapture(f"{RAW}/px/{s.b[0]}.mp4"); s.fps = s.c.get(5); s.c.set(cv2.CAP_PROP_POS_MSEC, u * 1000); s.n = int(u * s.fps)
        while s.im is None or s.n < int(u * s.fps):
            ok, im = s.c.read(); s.n += 1
            if not ok: break
            s.im = im
        return s.im
    def at(s, tt):
        n, a, b, ss, cx, br, kind = s.b; q = (tt - a + .1) / (b - a + .2); u = ss + tt - a + .1
        if kind == "photo":
            if s.im is None: s.im = cv2.imread(f"{RAW}/{n}")
        elif s.read(u) is None: raise SystemExit(f"no picture from {n} at {u}")
        return getattr(s, kind)(s.im, q, cx, br, tt)
    def full(s, im, q, cx, br, tt, z0=1.0, dz=.05):
        H, W = im.shape[:2]; z = z0 + dz * q; h = H / z; w = h * 9 / 16
        if w > W: w = W / z; h = w * 16 / 9
        X = np.clip(cx * W - w / 2, 0, W - w); Y = (H - h) / 2
        im = cv2.warpAffine(im, np.float32([[1080 / w, 0, -X * 1080 / w], [0, 1920 / h, -Y * 1920 / h]]), (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return cv2.multiply(im, BS * br, dtype=cv2.CV_8U)
    def photo(s, im, q, cx, br, tt): return s.full(im, q, cx, br, tt, 1.02, .09)
    def film(s, im, q, cx, br, tt):
        g = cv2.GaussianBlur(cv2.resize(im[:, 290:710], (54, 96), interpolation=cv2.INTER_AREA), (0, 0), 7); bg = cv2.resize(g, (1080, 1920), interpolation=cv2.INTER_CUBIC).astype(np.float32) * (.34 * br) * WARM + 9
        z = 1.0 + .045 * q; w, h = MW / z, MH / z
        p = cv2.warpAffine(im, np.float32([[z, 0, -(MW - w) / 2 * z], [0, z, -(MH - h) / 2 * z]]), (MW, MH), flags=cv2.INTER_CUBIC).astype(np.float32) * br * WARM
        r = bg[MY:MY + MH, MX:MX + MW]; r[:] = r * (1 - MASK) + p * MASK
        return np.clip(bg, 0, 255).astype(np.uint8)
    def hall(s, im, q, cx, br, tt):
        """the family's cinema: Raja Harishchandra on the screen of an empty hall"""
        if s.sf is None: s.sf = Clip(("a_mother", s.b[1], s.b[2], .5, .5, 1, "film"))
        f = s.sf.read(.5 + tt - s.b[1] + .1); H, W = im.shape[:2]
        g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (0, 0), 2); sub = g[int(H * .36):int(H * .60)] > 26
        ys, xs = np.where(sub & (cv2.erode(sub.astype(np.uint8), np.ones((9, 41))) > 0)); x0, x1 = np.percentile(xs, [.2, 99.8]); y0, y1 = np.percentile(ys, [.2, 99.8]) + int(H * .36)
        x0 -= 21; x1 += 21; y0 -= 5; y1 += 5; box = np.array([x0, y0, x1, y1]); s.box = box if getattr(s, "box", None) is None else s.box * .8 + box * .2; x0, y0, x1, y1 = s.box
        w, h = x1 - x0, y1 - y0; fh = 1000 * h / w; fy = 750 * .60 - fh / 2; o = im.astype(np.float32)
        p = cv2.warpAffine(f, np.float32([[w / 1000, 0, x0], [0, w / 1000, y0 - fy * w / 1000]]), (W, H), flags=cv2.INTER_AREA).astype(np.float32) * WARM * 1.12
        m = np.zeros((H, W), np.float32); cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1, -1); m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
        glow = cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8)), (0, 0), 16); o = o * 1.25 + cv2.resize(glow, (W, H))[..., None] * np.float32([14, 17, 19]); o = np.clip(o * (1 - m) + p * m, 0, 255).astype(np.uint8)
        z = 1.42 + .10 * q; w9 = W / z; h9 = w9 * 16 / 9; X = np.clip((x0 + x1) / 2 - w9 / 2, 0, W - w9); Y = np.clip((y0 + y1) / 2 - h9 * .46, 0, H - h9)
        return cv2.warpAffine(o, np.float32([[1080 / w9, 0, -X * 1080 / w9], [0, 1920 / h9, -Y * 1920 / h9]]), (1080, 1920), flags=cv2.INTER_CUBIC)
class Src:
    def __init__(s): s.p = None; s.key = None
    def at(s, n, u):
        """frame n of the 30 fps copy; restarts the reader when it has to jump"""
        i = int(round(u * FPS))
        if s.key is None or s.key[0] != n or i < s.key[1] or i > s.key[1] + 400:
            if s.p: s.p.kill()
            st = max(0, i - 2); s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-ss", f"{st / FPS:.4f}", "-i", f"{ROOT}/cache/{n}30.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=1 << 22); s.key = [n, st - 1]; s.f = None
        while s.key[1] < i:
            b = s.p.stdout.read(480 * 864 * 3)
            if len(b) < 480 * 864 * 3: break
            s.f = np.frombuffer(b, np.uint8).reshape(864, 480, 3); s.key[1] += 1
        return s.f
def render(frames, sink):
    src, clips, si = Src(), {}, 0
    for n in frames:
        tt = n / FPS; seg = next((s for s in SEG if s[0] <= tt + 1e-6 < s[1]), SEG[-1]); sh = next((s for s in SH if s[0] <= tt + .017 < s[1]), SH[-1])
        im = None; al = 0
        for i, b in enumerate(BR):
            if b[1] - .1 <= tt <= b[2] + .1:
                al = min(1, (tt - b[1] + .1) / .2, (b[2] + .1 - tt) / .2); ov = clips.setdefault(i, Clip(b)).at(tt)
                nx = BR[i + 1] if i + 1 < len(BR) else None
                if nx and abs(nx[1] - b[2]) < .02 and tt > b[2] - .1: o2 = clips.setdefault(i + 1, Clip(nx)).at(tt); q = min(1, (tt - nx[1] + .1) / .2); ov = cv2.addWeighted(o2, q, ov, 1 - q, 0); al = 1
                break
        if al < 1: im = speaker(src.at(seg[2], seg[3] + (tt - seg[0]) * seg[4]), sh, tt)
        if al > 0: im = ov if al >= 1 else cv2.addWeighted(ov, al, im, 1 - al, 0)
        sink(n, im)
if __name__ == "__main__":
    if sys.argv[1] == "info":
        print("duration %.3f frames %d speech %.3f shots %d" % (DUR, NF, SPEECH, len(SH)), {k: sum(s[5] == k for s in SH) for k in W3}, "shortest shot %.1f longest %.1f" % (min(s[1] - s[0] for s in SH), max(s[1] - s[0] for s in SH)))
    elif sys.argv[1] == "still":
        o = []; render([int(float(v) * FPS) for v in sys.argv[3:]], lambda n, im: o.append(cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA))); cv2.imwrite(sys.argv[2], np.hstack(o))
    else:
        w, N = int(sys.argv[1]), int(sys.argv[2]); a, b = NF * w // N, NF * (w + 1) // N; os.makedirs(f"{ROOT}/cache/parts", exist_ok=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-g", "15", "-threads", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", f"{ROOT}/cache/parts/p{w:02d}.mp4"], stdin=subprocess.PIPE)
        def sink(n, im):
            p.stdin.write(im.tobytes())
            if n % 150 == 0: print("FRAME", n - a, "/", b - a, flush=True)
        render(range(a, b), sink); p.stdin.close(); p.wait(); print("PART DONE", b - a, flush=True)
