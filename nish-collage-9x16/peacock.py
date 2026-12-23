"""Eyes on You: the Blue Aura Hoops at a dusk palace, in front of a peacock's fan.  python peacock.py OUTDIR t [t ...]   (9 s film time)"""
from collage import *
T = 9.
feather = load('peafeather', grade=grade((1., 1., 1.), 1., 1.08)); fback = load('peafeather', grade=grade((.80, .70, .86), 1.05, .85), key='b'); fmid = load('peafeather', grade=grade((.92, .88, .96), 1.02, 1.), key='m')
piece = load('blue', grade=grade((1., .985, .96), 1.06, 1.08))
for p in piece:   # the top of the hoop melts into the cloud
    y = np.linspace(0, 1, p.shape[0], dtype=np.float32); p *= np.clip((y - .045) / .06, 0, 1)[:, None, None]
chh, chf = load('chh', grade=grade((1.24, 1.10, 1.14), 1.0, 1.05)), load('chh', grade=grade((.98, .82, .96), .85, .7, (.02, .0, .04)), key='far')
lot, lot2, lot3 = load('lotus_1', grade=grade((1.04, .97, 1.02), .95, 1.05)), load('lotus_21', grade=grade((1.03, .95, 1.0), .98, 1.05)), load('lotus_14', grade=grade((1.03, .96, 1.), .98, 1.05))
fly = [load(n, grade=grade((1., 1.05, 1.12), .95, 1.15)) for n in ('bfly2_22', 'bfly2_11', 'bfly2_22')]
cl = lambda c, k: [load(n, grade=grade(c, 1., .3), key=k) for n in ('c1', 'c2', 'c3', 'c4', 'c6', 'c7')]
warm, rose, deep = cl((1.14, .97, .98), 'w'), cl((1.06, .82, .90), 'r'), cl((.80, .62, .86), 'd')
name, logo = load('../overlays/aura'), load('../overlays/logo_wine')
MO = np.random.default_rng(8).random((40, 5))
def scene(t):
    F = vgrad([(0, (.50, .44, .72)), (.22, (.70, .56, .80)), (.45, (.93, .70, .80)), (.66, (1.0, .82, .78)), (.80, (1.0, .86, .80)), (1, (.86, .62, .72))])
    te = back(t, 7.9); shut = smooth((t - 7.95) / .7); tilt = smooth((t - 6.1) / 1.3) * (1 - shut); push = smooth((t - 4.6) / 3.) * (1 - shut)
    C = Cam(1. + .012 * t * (1 - shut) + .07 * push - .17 * tilt, 10 * math.sin(t * .5), -335 * tilt, cy=H * .5); rise = lambda t0, d=1.: out_expo((te - t0 + .75) / d)
    glow(F, 760, 1180, 760, (.16, .08, .02), 1., 1.4)
    for k, n, x, y, h, d, b, a in ((deep, 0, 220, 170, 300, .08, 1.5, .55), (deep, 3, 900, 330, 260, .10, 1.5, .5), (rose, 2, 160, 640, 300, .14, 1.2, .7), (rose, 1, 985, 720, 380, .16, 1.2, .75), (warm, 4, 560, 1080, 330, .18, 1.6, .7)):
        put(F, k[n], x + 7 * t - 30, y, h, C, d, blur=b, a=a)
    # palace, far then near
    for x, y, h, d, t0, b in ((330, 1415, 430, .30, .0, 2.0), (800, 1400, 380, .28, .1, 2.2)): put(F, chf, x, y + 380 * (1 - rise(t0)), h, C, d, 0, (.5, 1), b, .9, (1, .93, .96))
    mist(F, 5, 1080, 1460, (1., .80, .80), .55, t, 9)
    # the fan opens feather by feather
    base = (540, 1530); fold = shut
    sh = np.exp(-(((np.ogrid[:H, :W][1] - 540) / 420) ** 2 + ((np.ogrid[:H, :W][0] - 1230 - 215 * tilt) / 380) ** 2))[..., None].astype(np.float32)
    for row, (img, n, sp, h, t0, d) in enumerate(((fback, 14, 66, 1090, .85, .60), (fmid, 13, 62, 940, 1.1, .64), (feather, 12, 57, 790, 1.35, .68), (feather, 9, 48, 640, 1.6, .72))):
        order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
        for i in order:
            u = 2 * i / (n - 1) - 1; o = out_back((t - t0 - .045 * abs(u) * n) / 1.15, .8) * (1 - fold)
            if t < t0: continue
            ang = sp * u * o + .9 * math.sin(t * 1.1 + u * 4 + row); hh = h * (.55 + .45 * min(1, o)) * (1 - .05 * u * u) * (1 - .55 * fold ** 2)
            v = 1 + .22 * math.exp(-((t - 4.6 - .28 * row - .5 * abs(u)) / .22) ** 2)   # the shimmer that runs outward
            if row: shadow(F, img, base[0], base[1], hh, C, d, ang, (.5, .995), 0, 9, 9, .16, tint=(.10, .05, .16)) if i % 2 == 0 and o > .3 else None
            put(F, img, base[0], base[1], hh, C, d, ang, (.5, .995), (1.6, .8, 0, 0)[row], 1 - smooth((fold - .9) / .1), (v, v, v))
        F *= 1 - sh * (.20, .18, .16, .10)[row] * smooth((t - t0) / 1.) * (1 - fold)
    for x, y, h, d, t0 in ((92, 1610, 690, .84, .1), (1000, 1600, 640, .82, .25)):
        yy = y + 640 * (1 - rise(t0)); shadow(F, chh, x, yy, h, C, d, 0, (.5, 1), 0, 10, 24, .35 * smooth((t - 1.6) / .8), tint=(.12, .05, .18)); put(F, chh, x, yy, h, C, d, 0, (.5, 1))
    # the earring hangs from a cloud, like a moon
    sw = 1.5 * math.sin(t * 1.4) * (1 - shut); px, py, ph = 540, 515, 960
    shadow(F, piece, px, py, ph, C, 1, sw, (.5, .02), 26, 34, 26, .16 + .26 * smooth((t - .9) / .8) * (1 - fold), tint=(.10, .04, .16)); put(F, piece, px, py, ph, C, 1, sw, (.5, .02))
    hang = 1 - .0 * tilt
    for n, x, y, h, f in ((1, 600, 510, 320, 1), (3, 400, 560, 185, -1)): put(F, warm[n], x + 5 * math.sin(t * .4), y, h, C, 1.02, 0, (.5, .5), .6, hang, (1.02, .98, .98), f)
    q = lambda u, v: C.at(px + (u - .5) * ph * 185 / 709 - (v - .02) * ph * math.sin(math.radians(sw)), py + (v - .02) * ph, 1)[:2]
    for k, (u, v) in enumerate(((.5, .735), (.42, .762), (.58, .762), (.5, .845), (.36, .12), (.62, .30))):
        x, y = q(u, v); e = max(0, math.sin((t - 5.3) * 2.1 - k * .8)) ** 5 * smooth((t - 5.) / .4) if k < 4 else .7 * max(0, math.sin(t * 1.5 + k)) ** 8; star(F, x, y, 84 if k < 4 else 70, e, (1, .98, .95), .1)
    # lotus pond in front
    mist(F, 14, 1480 + 200 * tilt, 1750 + 200 * tilt, (1., .84, .86), .60, t, 16, 700, 150)
    for n, x, y, h, a in ((3, 300, 1590, 250, 1), (0, 720, 1585, 250, 1), (2, 80, 1690, 330, 1), (1, 930, 1720, 400, 1), (2, 520, 1740, 330, 1), (1, 250, 1870, 420, 1), (3, 760, 1890, 330, 1)): put(F, (rose if n % 2 else warm)[n], x + 8 * math.sin(t * .3 + n), y, h, C, 1.04, blur=1.2, a=a)
    for img, x, y, h, r, d, t0, b, f in ((lot3, 965, 1700, 330, 8, 1.08, .30, 0, 1), (lot, 150, 1725, 400, -5, 1.10, .15, 0, 1), (lot2, 560, 1780, 300, 0, 1.14, .4, 0, 1), (lot, 1010, 1915, 380, 12, 1.25, .2, 4.5, -1), (lot, 60, 1960, 430, -16, 1.3, .2, 6, 1)):
        put(F, img, x, y + 460 * (1 - out_back((te - t0 + .6) / .95, 1.)), h, C, d, r + .8 * math.sin(t + x), (.5, 1), b, 1, None, f)
    for img, x, y, h, r, t0, fx, k in ((fly[0], 190, 800, 150, -30, 4.3, -380, 0), (fly[1], 905, 850, 150, 22, 4.7, 400, 2), (fly[2], 800, 1440, 120, -12, 5.1, 420, 4)):
        e = out_expo((t - t0) / 1.4)
        if t > t0: put(F, img, x + fx * (1 - e) + fx * 1.4 * shut + 8 * math.sin(t * 1.8 + k), y - 160 * (1 - e) + 11 * math.sin(t * 2.6 + k), h, C, 1.1, r + 4 * math.sin(t * 2 + k), blur=5 * (1 - e), sx=.72 + .28 * abs(math.cos(t * 5 + k)))
    for x, y, s, p, w in MO: star(F, x * W + 20 * math.sin(t * w + p * 9), 500 + y * 1250 - 14 * t, 14 + 16 * s, .55 * max(0, math.sin(t * (1 + w) + p * 6.3)), (1, .95, .85))
    a = smooth((t - 2.6) / .5) * (1 - smooth((t - 4.4) / .35)); put(F, name, W / 2, H / 2 - 62, H, a=a)
    a = smooth((t - 6.9) / .45) * (1 - smooth((t - 7.95) / .3)); put(F, logo, W / 2, 118 + .39 * H, H * .78, a=a)
    return F
def frame(t): return finish(loop(scene, t), t, .16, .16, .92)
if __name__ == '__main__': main(frame)
