"""Cut-out photo collage: layers with depth, entrances and sway. Used by panther.py and peacock.py (stills now, film frames later)."""
import os, sys, math
import cv2, numpy as np
A = os.environ.get('COLLAGE_ASSETS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'cut'))
W, H = 1080, 1920
smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., x)))
def out_back(x, s=1.15):   # arrives with a small overshoot
    x = min(1., max(0., x)) - 1; return 1 + (s + 1) * x ** 3 + s * x * x
def out_expo(x): x = min(1., max(0., x)); return 1 - 2 ** (-9 * x) if x < 1 else 1.
_c = {}
def load(name, box=None, flip=False, grade=None, key=None):
    """premultiplied float32 BGRA; box = crop in 0-1; grade = function on the BGR image"""
    k = (name, box, flip, key)
    if k in _c: return _c[k]
    a = cv2.imread(os.path.join(A, name + ('.png' if '/' in name else '.webp')), -1).astype(np.float32) / 255
    if box: h, w = a.shape[:2]; a = a[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)]
    if flip: a = a[:, ::-1]
    c = a[..., :3].copy()
    if grade: c = np.clip(grade(c), 0, 4)
    a = np.dstack([c * a[..., 3:], a[..., 3]]); a = np.ascontiguousarray(cv2.copyMakeBorder(a, 3, 3, 3, 3, cv2.BORDER_CONSTANT))
    P = [a]
    while min(P[-1].shape[:2]) > 60: P.append(cv2.resize(P[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    _c[k] = P; return P
def grade(mul=(1, 1, 1), gamma=1., sat=1., add=(0, 0, 0)):   # mul/add given as RGB
    m = np.float32(mul[::-1]); d = np.float32(add[::-1])
    def f(c):
        c = np.maximum(c, 0) ** gamma; l = c @ np.float32([.114, .587, .299]); return (l[..., None] + (c - l[..., None]) * sat) * m + d
    return f
class Cam:
    def __init__(s, zoom=1., x=0., y=0., cx=W / 2, cy=H * .55): s.z, s.x, s.y, s.cx, s.cy = zoom, x, y, cx, cy
    def at(s, x, y, d): k = 1 + (s.z - 1) * d; return s.cx + (x - s.cx) * k - s.x * d, s.cy + (y - s.cy) * k - s.y * d, k
def put(F, img, x, y, h, cam=None, d=1., rot=0., piv=(.5, .5), blur=0., a=1., mul=None, sx=1., add=False):
    """place img (height h px) with its pivot at x,y"""
    if a <= .003: return
    k = 1.
    if cam: x, y, k = cam.at(x, y, d)
    P = img; s = h * k / (P[0].shape[0] - 6); l = 0
    while l + 1 < len(P) and s * 2 ** l < .5: l += 1
    I = P[l]; q = s * (P[0].shape[0] / I.shape[0]); ih, iw = I.shape[:2]; r = math.radians(rot); c, n = math.cos(r) * q, math.sin(r) * q
    px, py = piv[0] * iw, piv[1] * ih; M = np.float32([[c * sx, -n, x - c * sx * px + n * py], [n * sx, c, y - n * sx * px - c * py]])
    C = np.float32([[0, 0, 1], [iw, 0, 1], [0, ih, 1], [iw, ih, 1]]) @ M.T; g = int(blur * 3 + 2)
    x0, y0 = np.floor(C.min(0)).astype(int) - g; x1, y1 = np.ceil(C.max(0)).astype(int) + g; m = g
    x0, y0, x1, y1 = max(x0, -m), max(y0, -m), min(x1, W + m), min(y1, H + m)
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0
    T = cv2.warpAffine(I, M, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_CUBIC if q > 1 else cv2.INTER_LINEAR)
    if blur > .3: T = cv2.GaussianBlur(T, (0, 0), blur)
    T = np.clip(T, 0, 4)
    u0, v0 = max(0, -x0), max(0, -y0); T = T[v0:v0 + min(y1, H) - max(y0, 0), u0:u0 + min(x1, W) - max(x0, 0)]
    if y1 <= 0 or x1 <= 0 or y0 >= H or x0 >= W: return   # just outside the picture
    R = F[max(y0, 0):min(y1, H), max(x0, 0):min(x1, W)]; al = np.clip(T[..., 3:], 0, 1) * a; col = T[..., :3] * a
    if mul is not None: col = col * np.float32(mul[::-1])
    R[:] = R + col if add else R * (1 - al) + col
def shadow(F, img, x, y, h, cam, d, rot, piv, dx, dy, blur, a, sx=1., tint=(0, 0, 0)):
    S = np.zeros((H, W, 3), np.float32); B = np.ones_like(S); T = B.copy(); put(T, img, x + dx, y + dy, h, cam, d, rot, piv, 0, 1, (0, 0, 0), sx)
    m = cv2.GaussianBlur(1 - T[..., 0], (0, 0), blur)[..., None] * a; F[:] = F * (1 - m) + np.float32(tint[::-1]) * m
def glow(F, x, y, r, col, a=1., p=2.):
    Y, X = np.ogrid[:H, :W]; q = np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / r ** 2) ** (p / 2)).astype(np.float32); F += q[..., None] * np.float32(col[::-1]) * a
def star(F, x, y, r, a=1., col=(1, 1, .95), rot=0.):   # a small camera sparkle
    if a <= 0: return
    n = int(r) + 2; Y, X = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); c, s = math.cos(rot), math.sin(rot); X, Y = X * c - Y * s, X * s + Y * c; q = 0
    for u, v, k in ((X, Y, 1.), (Y, X, .72)): q = q + k * np.exp(-np.abs(u) / (r * .24)) * np.exp(-(v / (r * .016 + .7)) ** 2)
    e = np.hypot(X, Y); q = (q + 1.2 * np.exp(-(e / (r * .07)) ** 2) + .16 * np.exp(-(e / (r * .3)) ** 2)) * np.clip((n - e) / (n * .25), 0, 1)
    x, y = int(x), int(y); y0, y1, x0, x1 = max(0, y - n), min(H, y + n + 1), max(0, x - n), min(W, x + n + 1)
    if y1 > y0 and x1 > x0: F[y0:y1, x0:x1] += (q[y0 - y + n:y1 - y + n, x0 - x + n:x1 - x + n] * a)[..., None] * np.float32(col[::-1])
_n = {}
def fbm(seed, sx, sy, oct=5):   # soft cloud noise, 0-1, tiles sideways
    k = (seed, sx, sy, oct)
    if k in _n: return _n[k]
    B = 300; w = W * 2 + B; r = np.random.default_rng(seed); o = np.zeros((H, w), np.float32); t = 0
    for i in range(oct):
        gx, gy = max(3, int(w / sx * 2 ** i)), max(3, int(H / sy * 2 ** i)); o += cv2.resize(r.random((gy, gx)).astype(np.float32), (w, H), interpolation=cv2.INTER_CUBIC) * .5 ** i; t += .5 ** i
    f = np.linspace(0, 1, B, dtype=np.float32); o[:, :B] = o[:, :B] * f + o[:, W * 2:] * (1 - f); o = o[:, :W * 2]   # no seam when it wraps
    o /= t; _n[k] = np.clip((o - .5) * 1.9 + .5, 0, 1); return _n[k]
def mist(F, seed, y0, y1, col, a, t=0., speed=12., sx=900, sy=260):   # a drifting band, strongest between y0 and y1
    m = np.roll(fbm(seed, sx, sy), int(speed * t), 1)[:, :W]; Y = np.arange(H, dtype=np.float32); c, w = (y0 + y1) / 2, (y1 - y0) / 2
    m = np.clip(m * 1.5 - .3, 0, 1) * np.exp(-((Y - c) / w) ** 2)[:, None] * a; F[:] = F * (1 - m[..., None]) + np.float32(col[::-1]) * m[..., None]
def vgrad(stops):   # [(y 0-1, (r,g,b)), ...]
    y = np.linspace(0, 1, H); return np.repeat(np.stack([np.interp(y, [s[0] for s in stops], [s[1][2 - i] for s in stops]) for i in range(3)], 1)[:, None].astype(np.float32), W, 1)
def finish(F, t=0., vig=.28, bloom=.22, thr=.78):
    b = cv2.resize(np.clip(F - thr, 0, 1.5), (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), 5) * .6 + cv2.GaussianBlur(b, (0, 0), 16) * .6
    F = F + cv2.resize(b, (W, H)) * bloom; Y, X = np.ogrid[:H, :W]; F = F * (1 - vig * np.clip((((X - W / 2) / (W * .72)) ** 2 + ((Y - H * .5) / (H * .66)) ** 2), 0, 1) ** 1.4)[..., None].astype(np.float32)
    F = np.where(F > .86, .86 + .14 * np.tanh((F - .86) / .14 * .8), F)   # soft shoulder
    g = np.random.default_rng(int(t * 30)).normal(0, .0065, (H, W, 1)).astype(np.float32); return (np.clip(F + g, 0, 1) * 255 + .5).astype(np.uint8)
def loop(scene, t, T=9., x=.36):   # the last x seconds melt into the lead-in before 0, so the film loops
    F = scene(t); u = (t - (T - x)) / x
    if u <= 0: return F
    u = smooth(u); return F * (1 - u) + scene(t - T) * u
def back(t, t0, T=9., x=.36):   # clock for the entrances: runs back to its lead-in before the film melts into its start
    w = smooth((t - t0) / (T - x - t0)); return t if w <= 0 else (t - T) * w + min(t, 2.2) * (1 - w)
def main(frame):   # OUTDIR t [t ...]   or   OUTDIR frames FIRST STEP [END] (30 fps, skips frames already there)
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if sys.argv[2] == 'frames':
        for n in range(int(sys.argv[3]), int(sys.argv[5]) if len(sys.argv) > 5 else 270, int(sys.argv[4])):
            f = os.path.join(out, f'{n:04d}.png')
            if not os.path.exists(f): g = f'{f}.{os.getpid()}.tmp.png'; cv2.imwrite(g, frame(n / 30), [cv2.IMWRITE_PNG_COMPRESSION, 2]); os.rename(g, f)
        return
    for t in map(float, sys.argv[2:]): cv2.imwrite(os.path.join(out, f'{t:05.2f}.png'), frame(t)); print(t, flush=True)
