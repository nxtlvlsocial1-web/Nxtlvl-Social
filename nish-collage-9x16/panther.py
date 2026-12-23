"""She's Awake: the Feline Muse Ring in a night jungle.  python panther.py OUTDIR t [t ...]   (9 s film time)"""
from collage import *
T = 9.
teal = lambda k=1., s=.9: grade((.42 * k, .72 * k, .72 * k), 1.12, s)
fern_back, fern_mid = load('fern', grade=grade((.36, .68, .62), 1.18, 1.0), key='b'), load('fern', grade=grade((.70, 1.06, .84), 1.18, 1.1), key='m')
fern_lit = load('fern', grade=grade((.98, 1.28, .98), 1.22, 1.15), key='l')
mon, mon2, mon3 = load('monstera_12', grade=grade((.30, .62, .42), 1.25, .9), key='n'), load('monstera_12', flip=True, grade=grade((.16, .36, .30), 1.3, .8), key='d'), load('monstera_12', grade=grade((.5, .85, .55), 1.2, 1.), key='h')
orch, orch2, orch3 = load('paphi_5', grade=grade((.95, .82, 1.08), 1.12, 1.12)), load('paphi_22', box=(0, 0, 1, .475), grade=grade((.92, .82, 1.1), 1.1, 1.15)), load('paphi_20', grade=grade((.9, .85, 1.05), 1.05, 1.1))
orchb = load('paphi_5', flip=True, grade=grade((.52, .50, .82), 1.15, 1.), key='far')
UP = .45   # room above the bird for a raised wing
ring, bird, birdr = load('feline', grade=grade((1.0, .985, .95), 1.12, 1.08)), load('hum_34', grade=grade((.95, 1.12, 1.02), 1.02, 1.3)), load('hum_34', flip=True, grade=grade((.9, 1.1, 1.02), 1.05, 1.3), key='r')
hills = [load(f'hill{i}', box=(0, .16, 1, .70), grade=grade(m, 1., s), key='x') for i, m, s in ((1, (.85, 1.15, .95), 1.), (2, (.50, .80, .85), .8), (3, (.30, .52, .62), .6))]
moon, clouds = load('moon', grade=grade((.98, 1.0, .92))), [load(n, grade=grade((.42, .60, .66), 1.1)) for n in ('c1', 'c2', 'c3', 'c4')]
name, logo = load('../overlays/feline'), load('../overlays/logo')
R0 = np.random.default_rng(3); ST = R0.random((260, 4)); FF = R0.random((46, 5))
def ent(t, t0, d=.9): return out_expo((t - t0) / d)
BIRDS = {}
def hover(img, t, ph):
    """the photographed bird with beating wings: each wing turns about its shoulder, blurred over the stroke"""
    a = img[1]; h, w = a.shape[:2]; fl = img is birdr; k = id(img)
    if k not in BIRDS:
        X, Y = np.meshgrid(np.arange(w, dtype=np.float32) / w, np.arange(h, dtype=np.float32) / h); X = 1 - X if fl else X; M = []
        for P in (((.405, .235), (.47, .19), (.62, .02), (1.01, -.02), (1.01, .16), (.525, .475), (.485, .43), (.44, .32)), ((.27, -.02), (.335, -.02), (.335, .19), (.30, .155), (.275, .10))):
            m = np.zeros((h, w), np.float32); q = np.array([((1 - x if fl else x) * w, y * h) for x, y in P]); cv2.fillPoly(m, [q.astype(np.int32)], 1.); M.append(cv2.GaussianBlur(m, (0, 0), 2.2)[..., None])
        BIRDS[k] = M
    wing, small = BIRDS[k]; SH = np.float32([[0, 0, 0], [0, 0, int(UP * h)]]); body = a * (1 - np.clip(wing * np.clip((np.linspace(1, 0, w) if fl else np.linspace(0, 1, w))[None, :, None].astype(np.float32) * 14 - 6.2, 0, 1), 0, 1)) * (1 - small); out = []
    for m, (px, py), amp, sg in ((small, (.31, .185), 16, -1), (wing, (.455, .33), 21, 1)):
        acc = 0; lay = a * m; px = 1 - px if fl else px
        for j in range(7):
            an = sg * (amp * math.sin(2 * math.pi * (t * 6.7 + ph + (j - 3) * .034)) + 3) * (-1 if fl else 1)
            acc = acc + cv2.warpAffine(lay, cv2.getRotationMatrix2D((px * w, py * h), an, 1) + SH, (w, h + int(UP * h)), flags=cv2.INTER_LINEAR) / 7
        out.append(acc)
    body = np.pad(body, ((int(UP * h), 0), (0, 0), (0, 0))); o = out[0]; o = o * (1 - body[..., 3:]) + body; o = o * (1 - out[1][..., 3:]) + out[1]; return [o, cv2.resize(o, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)]
def scene(t):
    F = vgrad([(0, (.016, .050, .085)), (.30, (.030, .135, .165)), (.55, (.085, .30, .28)), (.72, (.17, .42, .33)), (1, (.02, .08, .07))])
    te = back(t, 8.0); tilt = smooth((t - 6.1) / 1.3) * (1 - smooth((t - 8.05) / .6)); push = smooth((t - 4.6) / 3.2) * (1 - smooth((t - 8.05) / .6)); C = Cam(1.0 + .012 * t + .10 * push, x=10 * math.sin(t * .5), y=-14 * push - 215 * tilt)
    for x, y, s, p in ST:
        F[int(y * 900), int(x * (W - 1))] += .25 + .6 * s * (.6 + .4 * math.sin(t * 3 + p * 6))
    mx, my, _ = C.at(205, 590 + 190 * tilt, .06); glow(F, mx, my, 520, (.20, .42, .38), .75, 1.3); glow(F, mx, my, 230, (.5, .62, .5), .35); put(F, moon, 205, 590 + 190 * tilt, 300, C, .06, -18, a=.97)
    for i, (n, x, y, h, a) in enumerate(((0, 800, 190, 230, .7), (3, 150, 720, 170, .75), (1, 1010, 520, 300, .7), (2, 480, 250, 150, .35))):
        put(F, clouds[n], x + 9 * t * (.6 + .3 * i) - 40, y, h, C, .10 + .03 * i, blur=1.2, a=a)
    mist(F, 5, 700, 1250, (.20, .46, .40), .55, t, 10)
    # far jungle
    for i, (x, h, r, f) in enumerate(((40, 560, 172, 1), (190, 520, 196, -1), (330, 540, 165, 1), (760, 600, 190, -1), (900, 640, 168, 1), (1050, 700, 193, -1))):
        e = ent(te, -.3 + .05 * i); put(F, fern_back, x, 1330 + 300 * (1 - e), h, C, .3, r + 1.6 * math.sin(t * .9 + i), (.5, .02), 3.2, .92, (.55, .75, .8), f)
    put(F, orchb, 870, 1330 + 420 * (1 - ent(te, .15)), 720, C, .36, 6 + math.sin(t), (.5, 1), 2.2, .95)
    mist(F, 9, 980, 1420, (.24, .52, .44), .62, t, -14)
    put(F, hills[2], 600, 1520, 560, C, .42, blur=1.6)
    # the fern wing that opens behind the ring
    base = (640, 1350)
    Yg, Xg = np.ogrid[:H, :W]; bx, by, _ = C.at(*base, .7); well = np.exp(-(((Xg - bx) / 330) ** 2 + ((Yg - by + 150) / 330) ** 2))[..., None].astype(np.float32)
    for row, (img, n, a0, a1, h0, dly) in enumerate(((fern_back, 9, -86, 94, 960, .35), (fern_mid, 8, -74, 86, 880, .55), (fern_lit, 7, -60, 76, 740, .75))):
        for i in [k for p in zip(range(n), range(n - 1, -1, -1)) for k in p][:n] if False else range(n):
            u = i / (n - 1); o = out_back((t - .6 - dly - .035 * abs(i - n * .55)) / 1.25, .9) * (1 - smooth((t - 8.1 - .03 * i) / .6)) if t > 0 else 0
            ang = (a0 + (a1 - a0) * u) * max(0, o) + 8 * (1 - o); h = h0 * (.86 + .20 * math.sin(math.pi * (.28 + .62 * u))) * (.55 + .45 * min(1, max(0, o)))
            if o <= .01: continue
            put(F, img, base[0], base[1], h, C, .62 + .05 * row, 180 + ang + 1.1 * math.sin(t * 1.2 + i * .8 + row), (.5, .015), (2.0, .7, 0)[row], 1, None, 1 if i % 2 else -1)
        F *= 1 - well * (.42, .36, .30)[row] * smooth((t - .85) / .8)
    # orchid "trees"
    for img, x, y, h, r, d, t0, b in ((orch3, 865, 1505, 620, 14, .74, .5, .6), (orch, 128, 1640, 700, -7, .86, .3, 0), (orch2, 985, 1545, 330, 10, .9, .7, 0)):
        e = out_back((te - t0 + .55) / .9, 1.); put(F, img, x, y + 700 * (1 - e), h, C, d, r + 1.5 * math.sin(t * 1.1 + x), (.5, 1), b)
    put(F, hills[1], 480, 1720, 600, C, .80, blur=.5)
    # the ring
    ex = smooth((te + .5) / 1.6); rx, ry, rh = 555, 1572 + 60 * (1 - ex), 1010
    shadow(F, ring, rx, ry, rh, C, 1, 0, (.36, 1), 34, 26, 30, .55, tint=(0, .03, .04)); put(F, ring, rx, ry, rh, C, 1, 0, (.36, 1))
    rw = rh * 601 / 971; tl = (rx - .36 * rw, ry - rh); at = lambda u, v: C.at(tl[0] + u * rw, tl[1] + v * rh, 1)[:2]
    L = np.clip((np.mgrid[:H, :W][0].astype(np.float32) - (ry - 330)) / 330, 0, 1)[..., None]
    wake = smooth((t - 3.9) / .5) * (.72 + .28 * math.sin(t * 3))
    for (u, v), s in (((.668, .252), 1.), ((.402, .170), .8)):
        x, y = at(u, v); glow(F, x, y, 70 * s, (.02, .75, .22), .20 * wake); glow(F, x, y, 22 * s, (.25, 1., .40), .55 * wake); star(F, x + 7, y - 5, 120 * s, .95 * wake * (.6 + .4 * math.sin(t * 5 + s * 9)), (.75, 1, .8), .15)
    for u, v, p in ((.52, .11, 0), (.30, .31, 1.9), (.74, .33, 3.1), (.43, .38, 4.4)): x, y = at(u, v); star(F, x, y, 62, .9 * max(0, math.sin(t * 1.7 + p)) ** 6)
    # ground in front, with the mist catching the light
    glow(F, *C.at(560, 1580, 1.05)[:2], 260, (-.05, -.09, -.07), smooth((te + .5) / 1.6), 2); F[:] = np.maximum(F, 0); put(F, hills[0], 600, 1700, 600, C, 1.03); mist(F, 21, 1470, 1720, (.42, .72, .58), .42, t, 22, 700, 150)
    put(F, orch2, 300, 1735, 210, C, 1.16, -14 + 1.5 * math.sin(t), (.5, 1), 0, 1, (.95, .95, 1)); put(F, orch2, 850, 1745, 190, C, 1.18, 16, (.5, 1), 0, 1, None, -1)
    # hummingbirds
    for img, x, y, h, r, t0, fx, ph in ((bird, 885, 505, 215, 4, 3.0, 500, 0), (birdr, 225, 830, 180, -6, 3.5, -420, 2)):
        e = out_expo((t - t0) / 1.3)
        lv = smooth((t - 5.9) / .9) if h > 200 else 0
        if t > t0 and lv < 1: put(F, hover(img, t, ph * .23), x + 520 * lv + fx * (1 - e) + 7 * math.sin(t * 2.1 + ph), y - 260 * lv - 120 * (1 - e) + 9 * math.sin(t * 2.9 + ph), h * (1 + UP), C, 1.1, r + 2 * math.sin(t * 2.3 + ph), ((.5), (UP + .5) / (1 + UP)), blur=6 * (1 - e))
    # leaves close to the camera: shut at the start, open, shut again for the loop
    op = out_expo((t + .35) / 1.9) * (1 - smooth((t - 8.05) / .6))
    for img, x, y, h, r, sx, dx, dy, b in ((mon2, 40, 1830, 760, 38, 1, -330, 150, 7), (mon2, 1080, 1850, 720, -32, -1, 340, 150, 8), (mon, -30, 150, 560, 128, 1, -260, -170, 5), (mon2, 1130, 70, 640, 226, -1, 300, -190, 7)):
        k = 1 - op; put(F, img, x + (W / 2 - x) * .62 * k, y + (980 - y) * .55 * k, h * (1 + .35 * k), C, 1.35, r + 12 * k + 1.4 * math.sin(t + x), blur=b)
    for x, y, s, p, q in FF:   # fireflies
        X, Y = x * W + 26 * math.sin(t * (.5 + q) + p * 9), 620 + y * 1050 + 20 * math.cos(t * (.6 + q) + p * 7); b = max(0, math.sin(t * (1.1 + q) + p * 6.3)); star(F, X, Y, 16 + 20 * s, .8 * b, (.85, 1, .5))
    a = smooth((t - 2.3) / .5) * (1 - smooth((t - 4.2) / .35)); put(F, name, W / 2, H / 2, H, a=a)
    a = smooth((t - 6.9) / .45) * (1 - smooth((t - 8.15) / .3)); put(F, logo, W / 2, 118 + .39 * H, H * .78, a=a)
    return F
def frame(t): return finish(loop(scene, t), t, .34, .30)
if __name__ == '__main__': main(frame)
