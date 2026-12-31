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
# (clip, in, out on our timeline, start in clip, crop centre 0..1, brightness)
BR = [("7984157", 8.17, 10.38, 4, .52, 1.7), ("7989389", 21.62, 25.66, 3, .50, 1.5), ("20689035", 28.2, 31.28, 12, .45, 1.12), ("7986786", 36.75, 39.75, 5, .47, 1.25),
      ("9810156", 86.42, 89.66, 1.2, .48, .72), ("6899905", 181.62, 185.9, 6.0, .52, 1.15), ("6896352", 201.3, 205.6, 31, .50, 1.1),
      ("4927963", 229.62, 232.85, 1, .47, 1.0), ("6583820", 265.05, 267.45, 1, .53, .95), ("6550671", 267.45, 269.98, 3, .56, 1.1),
      ("6899948", 277.0, 280.05, 5, .56, 1.25), ("6899904", 306.05, 308.5, 3, .52, 1.25), ("6899906", 318.6, 321.3, 44, .42, 1.2), ("4763912", 344.15, 346.05, 14, .55, 1.0)]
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
class Clip:
    def __init__(s, b): s.b = b; s.c = None; s.last = -1; s.im = None
    def at(s, tt):
        n, a, b, ss, cx, br = s.b
        if s.c is None: s.c = cv2.VideoCapture(f"{RAW}/px/{n}.mp4"); s.fps = s.c.get(5); s.c.set(cv2.CAP_PROP_POS_MSEC, (ss + max(0, tt - a + .2)) * 1000); s.n = int((ss + max(0, tt - a + .2)) * s.fps)
        want = int((ss + tt - a + .2) * s.fps)
        while s.im is None or s.n < want:
            ok, im = s.c.read(); s.n += 1
            if not ok: break
            s.im = im
        im = s.im; H, W = im.shape[:2]; z = 1 + .05 * (tt - a) / (b - a); h = H / z; w = h * 9 / 16; X = np.clip(cx * W - w / 2, 0, W - w); Y = (H - h) / 2
        im = cv2.warpAffine(im, np.float32([[1080 / w, 0, -X * 1080 / w], [0, 1920 / h, -Y * 1920 / h]]), (1080, 1920), flags=cv2.INTER_CUBIC)
        return cv2.multiply(im, BS * br, dtype=cv2.CV_8U)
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
