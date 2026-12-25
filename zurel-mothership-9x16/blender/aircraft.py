"""The mothership (a 25 m jet drone modelled on the public photos of Jiutian) and the small drones it carries. x forward, y left, z up, metres."""
from kit import *
import kit
SK = os.path.join(AS, "skin")


def interp(x, xs, ys):   # smooth curve through points, no overshoot (Fritsch-Carlson)
    xs, ys, x = map(lambda q: np.asarray(q, float), (xs, ys, x)); h, d = np.diff(xs), np.diff(ys) / np.diff(xs); m = np.r_[d[0], [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d[:-1], d[1:])], d[-1]]; i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1); t = (x - xs[i]) / h[i]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * ys[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


WET = []   # value nodes: how wet the skin is
def skin(name, img, scale=(1, 1), base=(.105, .115, .125), wet=.65, bumpd=.004):
    if name in MC: return MC[name]
    m = P(name, base, .42, 0, 0); b = bsdf(m); uv = N(m, "TexCoord"); mp = N(m, "Mapping"); mp.inputs["Scale"].default_value = (*scale, 1); L(m, uv.outputs["UV"], mp.inputs[0]); t = N(m, "TexImage"); t.image = bpy.data.images.load(os.path.join(SK, img + ".jpg"), check_existing=True); t.image.colorspace_settings.name = "Non-Color"; t.interpolation = "Cubic"; L(m, mp.outputs[0], t.inputs[0]); sp = N(m, "SeparateColor"); L(m, t.outputs[0], sp.inputs[0])
    r = N(m, "ValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .12, .92; e[0].color = (*[k * .10 for k in base], 1); e[1].color = (*[k * 1.95 for k in base], 1); L(m, sp.outputs[0], r.inputs[0]); L(m, r.outputs[0], b.inputs["Base Color"]); L(m, rng(m, sp.outputs[1], .1, .9, .26, .66), b.inputs["Roughness"])
    bump(m, sp.outputs[2], .55, bumpd); o = coords(m)
    # rain: a thin film with beads and runs carried back along the airflow
    bead = N(m, "TexVoronoi", Scale=26, _feature="SMOOTH_F1"); L(m, coords(m, scale=(.55, 1, 1)), bead.inputs["Vector"]); bn = N(m, "TexNoise", Scale=2.2, Detail=3); L(m, coords(m, scale=(.35, 1.6, 1.6)), bn.inputs["Vector"]); bh = N(m, "Math", _operation="MULTIPLY"); L(m, rng(m, bead.outputs["Distance"], .0, .42, 1, 0), bh.inputs[0]); L(m, rng(m, bn.outputs["Fac"], .48, .62, 0, 1), bh.inputs[1])
    run = N(m, "TexNoise", Scale=9, Detail=4, Roughness=.6); L(m, coords(m, scale=(.10, 1.8, 1.8)), run.inputs["Vector"]); ad = N(m, "Math", _operation="ADD"); L(m, bh.outputs[0], ad.inputs[0]); L(m, rng(m, run.outputs["Fac"], .4, .75, 0, .7), ad.inputs[1])
    cb = N(m, "Bump", Strength=.30, Distance=.006); L(m, ad.outputs[0], cb.inputs["Height"]); L(m, cb.outputs[0], b.inputs["Coat Normal"]); b.inputs["Coat Weight"].default_value = wet; b.inputs["Coat Roughness"].default_value = .07; b.inputs["Coat IOR"].default_value = 1.33; WET.append(b.inputs["Coat Weight"]); return m
def hull(): return skin("hull", "fuselage")
def wskin(): return skin("wskin", "wing")
def plate(): return skin("plate", "plate", (1 / 3, 1 / 3))
def composite(): return smudge(P("composite", (.030, .032, .036), .5, 0, .3), .32, .6, 3)
def inner(): return smudge(P("inner", (.20, .21, .20), .5), .4, .65, 3)
def lens(): return P("lens", (.006, .007, .012), .04, 0, 1.0, spec=.9)


# ------------------------------------------------------------------ fuselage
FX = [-8.15, -7.6, -6.4, -5.0, -3.4, -2.2, 0, 2.6, 4.0, 5.2, 6.2, 7.0, 7.6, 7.95, 8.12, 8.2]
FW = [.17, .27, .50, .74, .97, 1.06, 1.08, 1.08, 1.03, .93, .79, .62, .44, .29, .16, .02]
FU = [.17, .30, .56, .82, 1.02, 1.10, 1.12, 1.12, 1.13, 1.17, 1.12, .93, .64, .40, .22, .02]
FD = [.15, .26, .50, .80, 1.04, 1.12, 1.13, 1.12, 1.06, .95, .79, .60, .42, .28, .16, .02]
FZ = [.62, .56, .38, .18, .03, 0, 0, 0, -.02, -.06, -.12, -.19, -.25, -.28, -.29, -.30]
BAY = (-1.9, 2.3, 1.05 / 7, 2.70 / 7)   # x range and share of the way round, on each side
NV = 280


def section(x):   # ring of NV+1 points from the top, over the left side (+y), to the belly and back
    w, u, d, z, n = (float(interp(x, FX, q)) for q in (FW, FU, FD, FZ, [2.0, 2.05, 2.2, 2.35, 2.6, 2.75, 2.8, 2.8, 2.6, 2.4, 2.2, 2.1, 2.05, 2, 2, 2])); t = np.linspace(0, 2 * pi, 721); y = w * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / n); c = np.cos(t); zz = np.where(c > 0, u, d) * np.sign(c) * np.abs(c) ** (2 / n) + z
    s = np.r_[0, np.cumsum(np.hypot(np.diff(y), np.diff(zz)))]; s /= s[-1]; g = np.linspace(0, 1, NV + 1); return np.c_[np.full(NV + 1, x), np.interp(g, s, y), np.interp(g, s, zz)]


def grid_faces(nu, nv, keep=lambda i, j: True): return [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1) if keep(i, j)]


def fuselage(root):
    xs = np.unique(np.r_[np.linspace(-8.15, -1.9, 70), np.linspace(-1.9, 2.3, 43), np.linspace(2.3, 7.2, 60), np.linspace(7.2, 8.2, 40)].round(5)); R = np.array([section(x) for x in xs]); v = R.reshape(-1, 3); nv = NV + 1; uv = np.array([((8.2 - x) / 16.35, 1 - j / NV) for x in xs for j in range(nv)]); j0, j1 = round(BAY[2] * NV), round(BAY[3] * NV)
    inb = lambda i, j: BAY[0] - 1e-4 <= xs[i] and xs[i + 1] <= BAY[1] + 1e-4 and (j0 <= j < j1 or NV - j1 <= j < NV - j0)
    mesh("fuselage", v, grid_faces(len(xs), nv, lambda i, j: not inb(i, j)), hull(), root, uv=uv)
    tail = section(-8.15); mesh("tailcap", np.r_[tail, [[-8.22, 0, .63]]], [(j, NV + 1, j + 1) for j in range(NV)], composite(), root)
    # bay doors: the same skin, cut out, hinged along the top edge; two leaves a side
    doors = []; mid = (BAY[0] + BAY[1]) / 2
    for side, (a, b) in ((1, (j0, j1)), (-1, (NV - j1, NV - j0))):
        for x0, x1 in ((BAY[0], mid), (mid, BAY[1])):
            ix = [i for i, x in enumerate(xs) if x0 - 1e-4 <= x <= x1 + 1e-4]; pt = R[np.ix_(ix, range(a, b + 1))]; hj = 0 if side > 0 else b - a; h = V(pt[:, hj].mean(0)); q = pt.reshape(-1, 3).copy(); q[:, 0] = np.clip(q[:, 0], x0 + .014, x1 - .014); q -= np.array(h); n = b - a + 1; e = empty(h, root); u2 = uv.reshape(len(xs), nv, 2)[np.ix_(ix, range(a, b + 1))].reshape(-1, 2)
            o = mesh("door", q, grid_faces(len(ix), n), hull(), e, uv=u2); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .055; s.offset = -1; s.material_offset = 1; s.material_offset_rim = 1; o.data.materials.append(inner()); doors.append((e, side))
            for k in range(1, 5):   # stiffeners on the inside of the door
                xk = x0 + (x1 - x0) * k / 5; r = section(xk)[a:b + 1] - np.array(h); c = np.array([-0, 0, 0]); tube([(p[0], p[1] - side * .075, p[2]) for p in r[2:-2:3]], .018, inner(), e)
    return doors


def bay(root):   # the room behind the doors: frames, wall, rails, cables, red working light
    x0, x1 = BAY[0], BAY[1]; g = P("bayw", (.055, .058, .062), .55); smudge(g, .38, .68, 4); al = inner()
    box((x1 - x0 + .3, 2.0, .05), g, ((x0 + x1) / 2, 0, -.86), bev=0, parent=root); box((x1 - x0 + .3, 1.96, .05), g, ((x0 + x1) / 2, 0, .92), bev=0, parent=root); box((x1 - x0 + .2, .05, 1.8), g, ((x0 + x1) / 2, 0, 0), bev=0, parent=root)
    for x in (x0 - .02, x1 + .02): box((.05, 2.02, 1.86), g, (x, 0, .03), bev=0, parent=root)
    for i in (0, 7):
        x = x0 + .12 + (x1 - x0 - .24) * i / 7
        for s in (1, -1): r = section(x); p = r[10:112] if s > 0 else r[NV - 111:NV - 9]; tube([(a[0], a[1] - s * .055, a[2] * .985) for a in p[::6]], .026, al, root)
    for s in (1, -1):
        for z, m in ((.80, copper), (.76, None), (.72, None)): tube([(x0 + .05 + (x1 - x0 - .1) * k / 9, s * (.10 + .01 * math.sin(k * 2.1)), z + .008 * math.sin(k * 3 + z * 9)) for k in range(10)], .013, m() if m else rubber(), root)
        for i in range(4): x = x0 + .55 + i * 1.03; box((.55, .02, .025), glow("bay", (1, .045, .012), 26), (x, s * .62, .885), bev=.004, parent=root)
    return


# ------------------------------------------------------------------ lifting surfaces
def foil(n=44, th=.15, camber=.03):   # unit chord, x 0 (nose) .. 1, closed loop from the trailing edge over the top
    b = (1 - np.cos(np.linspace(0, pi, n))) / 2; t = 5 * th * (.2969 * np.sqrt(b) - .126 * b - .3516 * b ** 2 + .2843 * b ** 3 - .1030 * b ** 4); c = camber * 4 * b * (1 - b); return np.r_[np.c_[b[::-1], (c + t)[::-1]], np.c_[b[1:], (c - t)[1:]]], np.r_[b[::-1], b[1:]]


def surface(name, st, m, root, th=.15, camber=.03, uvf=None, cap=True):   # st: (leading-edge point, chord, twist deg, thickness factor, up vector) from root to tip
    f, b = foil(th=1, camber=0); n = len(f); up_n = len(b) // 2; v, uv = [], []; dist = 0; prev = None
    for le, ch, tw, tk, up in st:
        le, up = V(le), V(up).normalized(); back = Quaternion(V((0, 1, 0)).cross(up) if False else up.cross(V((-1, 0, 0))), math.radians(tw)) @ V((-1, 0, 0)); dist += (le - prev).length if prev else 0; prev = le
        for k, (cx, cz) in enumerate(f): cam = camber * 4 * cx * (1 - cx); v.append(le + back * (cx * ch) + up * ((cz * th * tk + cam) * ch)); uv.append(uvf(cx, dist, k <= up_n, ch))
    F = grid_faces(len(st), n); fl = mesh(name, v, F, m, root, uv=uv)
    if cap: k = (len(st) - 1) * n; mesh(name + "cap", v[k:], [tuple(range(n - 1))], m, root, smooth=False, uv=uv[k:])
    return fl


def wing(root, s):
    X, Z = 1.55, 1.02; st = []
    for y in np.r_[np.linspace(.2, 11.5, 30)]: ch = 2.15 - (y / 12) * .95; st.append(((X - y * .075, s * y, Z + y * .028), ch, 2.0 - y * .22, 1.0 - .02 * y, (0, 0, 1)))
    for a in np.linspace(.08, 1, 14):   # blended winglet
        an = a * math.radians(76); ch = 1.24 - .62 * a ** 1.2; r = .55; y = 11.5 + r * math.sin(an) + max(0, a - .55) * .55; z = Z + .322 + r * (1 - math.cos(an)) + max(0, a - .55) * 1.9; st.append(((X - .862 - .75 * a ** 1.5, s * y, z), ch, -.4, .8, (0, -s * math.sin(an), math.cos(an))))
    surface("wing", st, wskin(), root, .155, .028, lambda c, d, up, ch: ((c * .5 if up else .5 + c * .5), 1 - min(d + .2, 12.55) / 12.6))
    for y in (2.6, 4.7, 6.6, 8.6, 10.6):   # flap track fairings
        lx = X - y * .075; ch = 2.15 - y / 12 * .95; z = Z + y * .028 - .10; o = lathe([(0, -.55), (.035, -.48), (.07, -.25), (.075, .05), (.05, .35), (.018, .52), (0, .56)], plate(), (lx - ch * .80, s * y, z), (-1, 0, -.03), 20, root); o.scale = (1, 1, 1)
    for y in (3.3, 5.2, 7.2, 9.2):   # empty pylons
        lx = X - y * .075; z = Z + y * .028 - .12; pr = [(.05, 0), (-.95, 0), (-1.02, -.05), (-.90, -.26), (-.12, -.26), (.02, -.14)]; v = [(lx - .35 + a, s * y + w * (.6 if i in (0, 5) else 1), z + b) for w in (-.055, .055) for i, (a, b) in enumerate(pr)]; n = len(pr); o = mesh("pylon", v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], plate(), root, smooth=False); bv = o.modifiers.new("b", "BEVEL"); bv.width = .018; bv.segments = 3; box((.55, .05, .03), dsteel(), (lx - .85, s * y, z - .27), bev=.006, parent=root)
    tip = V(st[-1][0]); m = glow("nav" + "LR"[s < 0], (1, .01, .008) if s > 0 else (.01, 1, .12), 60); lathe([(0, .07), (.022, .06), (.032, .0), (.026, -.1), (0, -.12)], m, V(st[-1][0]) + V((-.05, 0, 0)), (1, 0, 0), 14, root)
    for y in np.linspace(9.2, 11.3, 5): ch = 2.15 - y / 12 * .95; p = V((X - y * .075 - ch, s * y, Z + y * .028)); tube([p, p + V((-.18, 0, -.01))], .004, dark(), root, smooth=False)   # static wicks
    return tip


def tail(root):
    uvf = lambda c, d, up, ch: (c * ch, d + (0 if up else 1.5)); X, Z = -6.55, .62
    for s in (1, -1):
        surface("stab", [((X - .05 * y, s * y, Z + .02 * y), 1.32 - .10 * y, -1.5, 1, (0, 0, 1)) for y in np.linspace(0, 2.95, 12)], plate(), root, .11, 0, uvf); y = s * 2.95; lathe([(0, -.95), (.05, -.88), (.10, -.55), (.105, .35), (.06, .72), (0, .86)], plate(), (X - .75, y, Z + .06), (1, 0, 0), 24, root)
        for up, z0, z1, c0, c1 in ((1, .0, 1.75, 1.42, .78), (-1, 0, -.72, 1.35, .95)): surface("fin", [((X + .06 - abs(z) * .42, y, Z + .06 + z), c0 + (c1 - c0) * abs(z / z1), 0, 1, (0, 1, 0)) for z in np.linspace(z0, z1, 10)], plate(), root, .10, 0, uvf)
        box((.10, .035, .05), glow("tl", (1, 1, 1), 20), (X - .72 - .80, y, Z + 1.70), bev=.01, parent=root)


def engine(root):   # one jet on the back
    e = empty((-4.35, 0, 1.92), root); prof = [(.40, 1.32), (.445, 1.44), (.49, 1.475), (.535, 1.44), (.60, 1.22), (.655, .8), (.67, .2), (.65, -.5), (.585, -1.1), (.50, -1.55)]; o = lathe(prof, plate(), (0, 0, 0), (1, 0, 0), 72, e); me = o.data; l = me.uv_layers.new(name="uv"); q = frame((1, 0, 0)).inverted()
    for lp in me.loops: c = q @ me.vertices[lp.vertex_index].co; l.data[lp.index].uv = (c.z + 1.6, (math.atan2(c.y, c.x) / pi + 1) * 2)
    lathe([(.405, 1.30), (.40, 1.33), (.445, 1.445), (.492, 1.48), (.537, 1.445), (.552, 1.40)], steel(), d=(1, 0, 0), seg=72, parent=e); lathe([(.40, 1.33), (.385, 1.1), (.41, .8), (.41, .2)], composite(), d=(1, 0, 0), seg=64, parent=e); lathe([(.0, 1.12), (.03, 1.10), (.085, .98), (.12, .82), (.12, .7)], dsteel(), d=(1, 0, 0), seg=40, parent=e); fan = empty((.80, 0, 0), e)
    for i in range(22): a = i / 22 * 2 * pi; v = [Matrix.Rotation(a, 3, "X") @ V((-.10 + .20 * u + .02 * w, (.09 * (u - .5) + .11 * (r - .11) * (u - .3)), r)) for r in np.linspace(.11, .40, 6) for u, w in ((0, 0), (.5, 1), (1, 0))]; mesh("blade", v, grid_faces(6, 3), steel(), fan)
    lathe([(.41, .60), (0, .60)], P("void", (.002, .002, .002), .9), d=(1, 0, 0), parent=e); lathe([(.50, -1.55), (.47, -1.54), (.45, -1.1), (.40, -.8)], P("burnt", (.10, .075, .06), .38, 1), d=(1, 0, 0), seg=64, parent=e); lathe([(.33, -.9), (.34, -1.2), (.27, -1.62), (.262, -1.62), (.30, -1.2)], P("burnt"), d=(1, 0, 0), seg=64, parent=e); lathe([(.20, -1.0), (.17, -1.35), (.03, -1.85), (0, -1.87)], P("burnt"), d=(1, 0, 0), seg=40, parent=e); lathe([(.44, -.98), (0, -.98)], glow("heat", (1, .20, .035), 5), d=(1, 0, 0), parent=e)
    surface("strut", [((-3.35 - (z - .55) * .22, 0, z), 2.35 - (z - .7) * .4, 0, 1, (0, 1, 0)) for z in np.linspace(.45, 1.42, 8)], plate(), root, .17, 0, lambda c, d, up, ch: (c * ch, d + (0 if up else 1.5)), cap=False); return fan


def ball(root):   # the camera turret under the nose
    e = empty((6.25, 0, -.96), root); lathe([(.27, .22), (.275, .05), (.262, -.02), (.25, -.03)], composite(), d=(0, 0, 1), seg=56, parent=e); pan = empty((0, 0, -.16), e); m = smudge(P("ballm", (.055, .058, .064), .36, .2, .4), .25, .5, 8)
    a = np.linspace(-pi / 2, pi / 2, 40); lathe([(.245 * math.cos(t), .245 * math.sin(t)) for t in a], m, d=(0, 1, 0), seg=72, parent=pan)
    for y, z, r in ((-.095, .035, .080), (.085, .06, .052), (.075, -.07, .036)):
        x = math.sqrt(.245 ** 2 - y * y - z * z); lathe([(r + .012, -.02), (r + .012, .008), (r, .012), (r, -.004)], dsteel(), (x, y, z), (1, y * .4, z * .4), 40, pan); lathe([(r, -.002), (r * .6, .008), (0, .012)], lens(), (x, y, z), (1, y * .4, z * .4), 40, pan)
    return pan


def details(root):
    b = composite()
    for x, z in ((4.6, 0), (3.1, 0)): surface("ant", [((x - .25 * k, 0, 1.08 + .32 * k), .36 - .14 * k, 0, 1, (0, 1, 0)) for k in np.linspace(0, 1, 6)], b, root, .12, 0, lambda c, d, up, ch: (c, d))
    for x in (3.6, 1.2, -3.0): surface("antb", [((x - .22 * k, .25 * (1 if x > 2 else -1), -1.04 - .28 * k), .30 - .12 * k, 0, 1, (0, 1, 0)) for k in np.linspace(0, 1, 6)], b, root, .12, 0, lambda c, d, up, ch: (c, d))
    for s in (1, -1): r = section(7.3); p = V(r[int(NV * (.23 if s > 0 else .77))]); tube([p, p + V((.05, s * .13, 0)), p + V((.13, s * .16, 0)), p + V((.55, s * .16, 0))], .013, steel(), root, smooth=False)   # pitot
    lathe([(.24, 0), (.24, .02), (.20, .10), (.10, .16), (0, .175)], shell(), (2.0, 0, 1.10), (0, 0, 1), 40, root)
    for s in (1, -1):   # wheel fairings
        v = []; n = 24; xs = np.linspace(-3.7, -.4, 40)
        for x in xs: k = math.sin(pi * (x + 3.7) / 3.3) ** .6 + .01; v += [(x, s * (.78 + .36 * k * math.cos(t)), -.80 + .34 * k * math.sin(t)) for t in np.linspace(0, 2 * pi, n)]
        mesh("sponson", v, grid_faces(40, n), plate(), root, uv=[((q[0] + 4) % 3, q[2] * 1.2 + 1.5) for q in v])
    for z, y in ((1.17, 0),): lathe([(.05, 0), (.05, .03), (.03, .06), (0, .07)], glow("strobe", (1, 1, 1), 0), (-1.2, 0, 1.08), (0, 0, 1), 16, root)
    lathe([(.05, 0), (.05, .03), (.03, .06), (0, .07)], glow("beacon", (1, .02, .01), 40), (-.2, 0, -1.12), (0, 0, -1), 16, root)


def shell(): return smudge(P("shellg", (.30, .31, .32), .35, 0, .4), .28, .5, 3)


# ------------------------------------------------------------------ the small drones
TPL = {}
def clone(src, parent=None):   # copies a part tree, sharing the meshes
    o = src.copy(); add(o, parent); o.matrix_parent_inverse = src.matrix_parent_inverse
    for c in src.children: clone(c, o)
    return o
def get_drone(parent=None, fold=0.0):   # fast: one set of meshes for the whole swarm. returns (root, wings, prop)
    if "d" not in TPL: TPL["d"] = drone(None, 0.0); TPL["d"].location = (0, 0, -9000)
    e = clone(TPL["d"], parent); e.location = (0, 0, 0); w = [c for c in e.children if c.name.startswith("wing")]; p = [c for c in e.children if c.name.startswith("prop")][0]; [setattr(q, "rotation_euler", (0, 0, (1 if i == 0 else -1) * fold * math.radians(86))) for i, q in enumerate(w)]; return e, w, p


def drone(parent, fold=0.0, spin=0.0, lights=True):   # 1.05 m long, wings 1.5 m; fold 0 open .. 1 wings swept along the body
    e = empty(parent=parent); b = smudge(P("dbody", (.045, .049, .056), .45, 0, .45), .28, .55, 6); hi = smudge(P("dgrey", (.17, .18, .19), .45, 0, .3), .3, .55, 6)
    lathe([(.045, -.50), (.062, -.44), (.080, -.28), (.086, 0), (.086, .24), (.074, .37), (.055, .43)], b, d=(1, 0, 0), seg=40, parent=e); lathe([(.054, .425), (.058, .44), (.050, .475), (.030, .505), (0, .52)], lens(), d=(1, 0, 0), seg=32, parent=e); lathe([(.087, .17), (.0885, .175), (.0885, .205), (.087, .21)], hi, d=(1, 0, 0), seg=40, parent=e)
    box((.34, .10, .035), hi, (.02, 0, .082), bev=.012, parent=e); box((.05, .045, .04), lens(), (.27, 0, -.085), bev=.01, parent=e); uvf = lambda c, d, up, ch: (c, d)
    for s in (1, -1):
        w = empty((.06, s * .03, .098), e); w.name = 'wing%d' % (s < 0); w.rotation_euler = (0, 0, s * fold * math.radians(86)); surface("dw", [((.07 - .03 * k, s * .73 * k, .02 * k), .150 - .045 * k, 0, 1, (0, 0, 1)) for k in np.linspace(0, 1, 9)], b, w, .11, .02, uvf); lathe([(.03, -.012), (.03, .014), (0, .016)], steel(), (0, 0, 0), (0, 0, 1), 20, w); surface("dv", [((-.33 - .06 * k, s * (.05 + .19 * k), .05 + .17 * k), .115 - .035 * k, 0, 1, (0, -s * .66, .75)) for k in np.linspace(0, 1, 6)], b, e, .09, 0, uvf)
        if lights: box((.03, .012, .010), glow("dl", (.10, .42, 1), 55), (.05, s * .735, .02), bev=.003, parent=w)
    if lights: box((.018, .018, .012), glow("dl", (.10, .42, 1), 55), (-.30, 0, .098), bev=.003, parent=e)
    pr = empty((-.515, 0, 0), e); pr.name = 'prop'; pr.rotation_euler = (spin, 0, 0); lathe([(.028, .02), (.026, -.03), (0, -.05)], dsteel(), d=(1, 0, 0), seg=20, parent=pr)
    for a in (0, pi): surface("dp", [(Matrix.Rotation(a, 3, "X") @ V((.012, -.014, r)), .034 - .03 * abs(r - .1), 40 - 120 * r, 1, Matrix.Rotation(a, 3, "X") @ V((0, 1, 0))) for r in np.linspace(.02, .21, 7)], b, pr, .10, 0, uvf)
    return e


def rack(root, n=(4, 2)):   # the drones waiting on their rails, wings folded, nose forward
    out = []; al = inner()
    for s in (1, -1):
        for i in range(3):
            x = BAY[0] + .72 + i * 1.36
            for k, z in enumerate((.52, .08, -.36)):
                y = s * .60; e = get_drone(root, 1.0)[0]; e.location = (x, y, z); out.append((e, s, i, k)); box((1.0, .05, .03), al, (x, y, z + .165), bev=.008, parent=root); box((.05, .50, .03), al, (x + .28, s * .36, z + .165), bev=.008, parent=root); box((.05, .50, .03), al, (x - .28, s * .36, z + .165), bev=.008, parent=root)
                for dx in (-.22, .22): box((.035, .13, .05), dsteel(), (x + dx, y, z + .135), bev=.008, parent=root)
    return out


def leak(root, m=None):   # red working light showing through the closed door seams
    m = m or glow("leak", (1, .035, .010), 90); xm = (BAY[0] + BAY[1]) / 2; root = empty((0, 0, 0), root); root.name = 'leak'; j0, j1 = round(BAY[2] * NV), round(BAY[3] * NV)
    for s in (1, -1):
        for x in (BAY[0] + .004, xm, BAY[1] - .004): r = section(x); q = r[j0:j1 + 1] if s > 0 else r[NV - j1:NV - j0 + 1]; tube([(a[0], a[1] - s * .07, a[2]) for a in q[::4]], .012, m, root)
        a = section(0)[j1 if s > 0 else NV - j1]; tube([(BAY[0], a[1] - s * .05, a[2] + .03), (BAY[1], a[1] - s * .05, a[2] + .03)], .012, m, root, smooth=False)
    m['_'] = 1; TPL['leak'] = root; return m
def leak_show(on):
    for c in TPL['leak'].children: c.hide_render = not on


def crates(root):   # the cargo module: strapped cases on a pallet floor
    r = random.Random(5); m = [smudge(P("case%d" % i, c, .55), .4, .7, 3) for i, c in enumerate(((.11, .12, .10), (.16, .165, .17), (.045, .05, .055)))]; st = P("strap", (.75, .33, .03), .7); al = inner()
    for s in (1, -1):
        for i in range(4):
            x = BAY[0] + .56 + i * 1.03; h = 0
            for k in range(2): hh = r.uniform(.52, .68); w = r.uniform(.82, .94); c = box((w, .74, hh), m[r.randrange(3)], (x, s * .56, -.80 + h + hh / 2), bev=.025, parent=root); [box((.05, .77, hh * .9), al, (x + dx * w * .44, s * .56, -.80 + h + hh / 2), bev=.006, parent=root) for dx in (-1, 1)]; box((.14, .02, .05), al, (x, s * .935, -.80 + h + hh * .72), bev=.006, parent=root); h += hh + .015
            for dx in (-.2, .2): box((.05, .79, h + .02), st, (x + dx, s * .56, -.80 + h / 2), bev=.004, parent=root)


def mothership(drones=True):
    root = empty(); doors = fuselage(root); bay(root); tips = [wing(root, s) for s in (1, -1)]; tail(root); fan = engine(root); cam = ball(root); details(root); R = rack(root) if drones else []
    def open_(k):
        for e, s in doors: e.rotation_euler = (s * math.radians(80) * k, 0, 0)
    return dict(root=root, open=open_, fan=fan, ball=cam, racks=R, tips=tips, doors=doors)
