"""The storm, the dam and the tunnel. The drones hover round the origin; the dam stands behind them towards -X."""
from kit import *
import kit
TEX = os.path.join(AS, "tex"); SKY = os.path.join(AS, "sky", "overcast.hdr"); MOD = os.path.join(AS, "models")
COLD = (.62, .78, 1.0)
H = {}   # handles to things that change over time
def lin(m, n, i, v):
    if hasattr(v, "links"): L(m, v, n.inputs[i])
    else: n.inputs[i].default_value = v
def mt(m, op, a, b=0, c=0, clamp=False):
    n = N(m, "Math", _operation=op); n.use_clamp = clamp; [lin(m, n, i, v) for i, v in enumerate((a, b, c))]; return n.outputs[0]
def mix(m, f, a, b, mode="MIX"):
    n = N(m, "MixRGB", _blend_type=mode); lin(m, n, 0, f)
    for i, v in ((1, a), (2, b)):
        if hasattr(v, "links"): L(m, v, n.inputs[i])
        else: n.inputs[i].default_value = (*v, 1) if len(v) == 3 else v
    return n.outputs[0]
def noi(m, vec, scale, detail=5, rough=.55, stretch=None):
    if stretch: mp = N(m, "Mapping"); mp.inputs["Scale"].default_value = stretch; L(m, vec, mp.inputs[0]); vec = mp.outputs[0]
    n = N(m, "TexNoise", Scale=scale, Detail=detail, Roughness=rough); L(m, vec, n.inputs["Vector"]); return n.outputs["Fac"]
def tex(m, name, kind, vec, size, box_=True):
    im = bpy.data.images.load(os.path.join(TEX, f"{name}_{kind}.jpg"), check_existing=True)
    if kind != "col": im.colorspace_settings.name = "Non-Color"
    mp = N(m, "Mapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; L(m, vec, mp.inputs[0]); t = N(m, "TexImage", _image=im)
    if box_: t.projection = "BOX"; t.projection_blend = .25
    L(m, mp.outputs[0], t.inputs[0]); return t.outputs[0]


# ------------------------------------------------------------------ sky and lightning
def sky(level=.05, flash_=0.0, at=(-1, .1, .35), spread=26, tint=(.55, .72, 1.0), rot=0.0, gain=1.0):
    """Real storm cloud, graded down to night. A strike lights the cloud around its own direction."""
    w = kit.S.world; nt = w.node_tree; nt.nodes.clear(); M = type("M", (), dict(node_tree=nt))
    co = N(M, "TexCoord"); mp = N(M, "Mapping"); mp.inputs["Rotation"].default_value[2] = rot; L(M, co.outputs["Generated"], mp.inputs[0]); e = N(M, "TexEnvironment", _image=bpy.data.images.load(SKY, check_existing=True)); L(M, mp.outputs[0], e.inputs[0])
    ex = mix(M, 1, e.outputs[0], (gain,) * 3, "MULTIPLY"); g = N(M, "Gamma"); g.inputs[1].default_value = 3.4; L(M, ex, g.inputs[0]); bw = N(M, "RGBToBW"); L(M, g.outputs[0], bw.inputs[0]); col = mix(M, .85, g.outputs[0], bw.outputs[0]); col = mix(M, 1, col, tint, "MULTIPLY")
    d = V(at).normalized(); dt = N(M, "VectorMath", _operation="DOT_PRODUCT"); L(M, co.outputs["Generated"], dt.inputs[0]); dt.inputs[1].default_value = d; ang = mt(M, "MULTIPLY", mt(M, "ARCCOSINE", mt(M, "MINIMUM", dt.outputs["Value"], .99999)), 180 / pi); gl = mt(M, "EXPONENT", mt(M, "MULTIPLY", mt(M, "POWER", mt(M, "DIVIDE", ang, spread), 2), -1))
    fv = N(M, "Value"); fv.outputs[0].default_value = flash_; H["flash"] = fv.outputs[0]; st = mt(M, "ADD", level, mt(M, "MULTIPLY", gl, fv.outputs[0])); b = N(M, "Background"); L(M, col, b.inputs[0]); L(M, st, b.inputs[1]); o = N(M, "OutputWorld"); L(M, b.outputs[0], o.inputs[0])


def bolt(a, b, seed=1, w=1.2, es=900, forks=2):
    r = random.Random(seed); m = glow("bolt", (.70, .82, 1), es); out = []
    def path(a, b, w, depth):
        pts = [V(a), V(b)]; j = (V(b) - V(a)).length * .10
        for _ in range(8): pts = [q for i in range(len(pts) - 1) for q in (pts[i], (pts[i] + pts[i + 1]) / 2 + V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .5))) * j * .5)] + [pts[-1]]; j *= .52
        n = len(pts); out.append(tube(pts, [w * (1 - .7 * i / n) * (.7 + .6 * r.random()) for i in range(n)], m, None, smooth=False))
        if depth:
            for k in r.sample(range(n // 8, n - n // 6), 5 if depth > 1 else 3): path(pts[k], pts[k] + (V(b) - V(a)).length * r.uniform(.12, .34) * ((V(b) - V(a)).normalized() + V((r.gauss(0, 1), r.gauss(0, 1), 0)) * .62).normalized(), w * .34, depth - 1)
    path(a, b, w, forks); return out


def light(kind, p, e, t=None, size=1.0, col=COLD, angle=50, blend=.5, sy=None):
    l = bpy.data.lights.new("l", kind); l.energy = e; l.color = col
    if kind == "AREA":
        l.size = size
        if sy: l.shape = "RECTANGLE"; l.size_y = sy
    elif kind == "SUN": l.angle = size
    else: l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size = math.radians(angle); l.spot_blend = blend
    o = add(bpy.data.objects.new("l", l)); o.location = p
    if t is not None: o.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler()
    return o


def fog(size, p, density, aniso=.55, col=(.82, .90, 1.0), noise_=None, name="fog", falloff=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Color"].default_value = (*col, 1); v.inputs["Anisotropy"].default_value = aniso; v.inputs["Density"].default_value = density; nt.links.new(v.outputs[0], o.inputs["Volume"])
    if noise_ or falloff:
        ge = N(m, "NewGeometry"); d = density
        if noise_: q = noi(m, ge.outputs["Position"], noise_[0], 4, .6); d = mt(m, "MULTIPLY", rng(m, q, noise_[1], noise_[2], 0, 1), density)
        if falloff: c, r, zs = falloff; s = N(m, "VectorMath", _operation="SUBTRACT"); L(m, ge.outputs["Position"], s.inputs[0]); s.inputs[1].default_value = c; k = N(m, "VectorMath", _operation="MULTIPLY"); L(m, s.outputs[0], k.inputs[0]); k.inputs[1].default_value = (1 / r[0], 1 / r[1], 1 / r[2]); ln = N(m, "VectorMath", _operation="LENGTH"); L(m, k.outputs[0], ln.inputs[0]); d = mt(m, "MULTIPLY", d, mt(m, "EXPONENT", mt(m, "MULTIPLY", mt(m, "POWER", ln.outputs["Value"], 2), -zs)))
        L(m, d, v.inputs["Density"])
    b = box(size, m, p, bev=0); return b


# ------------------------------------------------------------------ rain
def rain(cam, look, near=.35, far=26, n=26000, length=.05, r=.0011, seed=5, wind=(.10, .16), half=(.36, .62), avoid=(), keep=.30, name="rain", bright=0.0, alpha=.17):
    """Drops filling the camera's view. length 0 is time standing still: round beads, slightly flattened by the air."""
    g = np.random.default_rng(seed); q = (V(look) - V(cam)).to_track_quat("-Z", "Y"); R = np.array(q.to_matrix()); d = (near ** 3 + g.random(n) * (far ** 3 - near ** 3)) ** (1 / 3) if far < 4 else near * (far / near) ** (g.random(n) ** .62); x, y = (g.random(n) * 2 - 1) * half[0] * d * 1.15, (g.random(n) * 2 - 1) * half[1] * d * 1.15; p = np.array(cam) + np.stack([x, y, -d], 1) @ R.T
    for c, rad in avoid: p = p[np.linalg.norm((p - np.array(c)) / np.array(rad), axis=1) > 1]
    n = len(p); d = np.linalg.norm(p - np.array(cam), axis=1); rr = r * (.55 + .9 * g.random(n) ** 2) * np.clip(d / 5, 1, 4.5)   # far drops drawn a little larger so they survive the pixel grid
    if length:
        ax = np.array([wind[0], wind[1], -1.0]); ax /= np.linalg.norm(ax); ax = ax + g.normal(0, .012, (n, 3)); L_ = length * (.6 + .8 * g.random(n)); sx = np.cross(ax, [0, 1, 0]); sx /= np.linalg.norm(sx, axis=1)[:, None]; sy = np.cross(ax, sx); k = 5; t = np.arange(k) * 2 * pi / k
        ring = p[:, None] + rr[:, None, None] * (np.cos(t)[None, :, None] * sx[:, None] + np.sin(t)[None, :, None] * sy[:, None]); v = np.concatenate([(p - ax * L_[:, None] / 2)[:, None], ring, (p + ax * L_[:, None] / 2)[:, None]], 1).reshape(-1, 3); b = np.array([[0, 1 + i, 1 + (i + 1) % k] for i in range(k)] + [[k + 1, 1 + (i + 1) % k, 1 + i] for i in range(k)]); f = (b[None] + (np.arange(n) * (k + 2))[:, None, None]).reshape(-1, 3)
    else:
        import bmesh; me = bpy.data.meshes.new("i"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(me); bm.free(); iv = np.array([a.co[:] for a in me.vertices]); fi = np.array([a.vertices[:] for a in me.polygons]); wob = 1 + g.normal(0, .06, (n, 1, 3)); v = (p[:, None] + iv[None] * rr[:, None, None] * np.array([1, 1, .88]) * wob).reshape(-1, 3); f = (fi[None] + (np.arange(n) * len(iv))[:, None, None]).reshape(-1, 3)
    m = P("rainw" + name, (1, 1, 1), 0.0, trans=1, ior=1.333, emit=COLD if bright else None, es=bright)
    if length: bsdf(m).inputs["Alpha"].default_value = alpha
    o = big(name, v, f, m); o.visible_shadow = False; return o


def big(name, v, f, m, parent=None, smooth=True):   # a large triangle mesh, quickly
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set("vertex_index", np.asarray(f, np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(len(f), dtype=np.int32) * k); me.materials.append(m); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.full(len(f), smooth)); return add(bpy.data.objects.new(name, me), parent)


def splash(root, n=2600, seed=8, h=.030):   # the halo of broken drops that rain knocks off a hard surface
    import drone as D; g = np.random.default_rng(seed); dr = [c for c in root.children if c.name.startswith("drops")]
    if not dr: return
    me = dr[0].data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 42, 3).mean(1); top = co[co[:, 2] > .004]; c = top[g.integers(0, len(top), n)]; dirs = g.normal(0, 1, (n, 3)); dirs[:, 2] = np.abs(dirs[:, 2]) * 1.5; dirs /= np.linalg.norm(dirs, axis=1)[:, None]; p = c + dirs * (g.exponential(h, n))[:, None]; import bmesh; m2 = bpy.data.meshes.new("i"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(m2); bm.free(); iv = np.array([a.co[:] for a in m2.vertices]); fi = np.array([a.vertices[:] for a in m2.polygons]); rr = .00022 + .0007 * g.random(n) ** 3
    v = (p[:, None] + iv[None] * rr[:, None, None]).reshape(-1, 3); f = (fi[None] + (np.arange(n) * len(iv))[:, None, None]).reshape(-1, 3); o = big("splash", v, f, D.water(), root); o.visible_shadow = False; return o


# ------------------------------------------------------------------ concrete
def concrete(name, base="dirty_concrete", size=3.4, second="concrete_layers_02", dark=.55, joints=None, stain=1.0, wetness=.6, coord="Object", bumpd=.012):
    """Two scans mixed so neither repeats, rain streaks down the face, pour lines and joints, a wet film."""
    if name in MC: return MC[name]
    m = P(name); b = bsdf(m); tc = N(m, "TexCoord"); co = tc.outputs[coord]; k = rng(m, noi(m, co, .11, 4), .42, .58, 0, 1); k2 = rng(m, noi(m, co, .9, 6, .6), .35, .7, 0, 1)
    c = mix(m, k, tex(m, base, "col", co, size), tex(m, second, "col", co, size * 1.37)); r = mix(m, k, tex(m, base, "rough", co, size), tex(m, second, "rough", co, size * 1.37)); h = mix(m, k, tex(m, base, "disp", co, size), tex(m, second, "disp", co, size * 1.37))
    hs = N(m, "HueSaturation", Saturation=.45, Value=1); L(m, c, hs.inputs["Color"]); c = mix(m, 1, hs.outputs[0], (dark, dark * 1.02, dark * 1.06), "MULTIPLY")
    s = rng(m, noi(m, co, .55, 7, .62, (1, 1, .045)), .46, .66, 0, 1); s2 = rng(m, noi(m, co, 1.9, 6, .6, (1, 1, .03)), .5, .7, 0, 1); st = mt(m, "MULTIPLY", mt(m, "MAXIMUM", s, mt(m, "MULTIPLY", s2, .7)), stain); c = mix(m, mt(m, "MULTIPLY", st, .78), c, (.018, .020, .021)); lime = rng(m, noi(m, co, 1.1, 6, .6, (1, 1, .05)), .62, .72, 0, .35 * stain); c = mix(m, lime, c, (.34, .36, .37)); c = mix(m, mt(m, "MULTIPLY", k2, .35), c, (.05, .055, .055))
    if joints:   # (horizontal lift height, vertical joint spacing, groove width)
        sp = N(m, "SeparateXYZ"); L(m, co, sp.inputs[0])
        def gr(a, every, w): f = mt(m, "ABSOLUTE", mt(m, "SUBTRACT", mt(m, "FRACT", mt(m, "ADD", mt(m, "DIVIDE", a, every), 1000.5)), .5)); return mt(m, "SUBTRACT", 1, mt(m, "SMOOTH_MIN", 1, mt(m, "DIVIDE", f, w / every), .2), clamp=True)
        j = mt(m, "MAXIMUM", gr(sp.outputs[2], joints[0], joints[2]), gr(sp.outputs[1], joints[1], joints[2] * 1.6)); c = mix(m, mt(m, "MULTIPLY", j, .8), c, (.012, .013, .014)); h = mix(m, j, h, (0, 0, 0))
    L(m, c, b.inputs["Base Color"]); w = rng(m, noi(m, co, .35, 5, .6, (1, 1, .3)), .35, .62, 0, 1); rr = mt(m, "MULTIPLY", rng(m, r, 0, 1, .30, .92), mt(m, "SUBTRACT", 1, mt(m, "MULTIPLY", w, wetness * .62))); L(m, rr, b.inputs["Roughness"]); L(m, mt(m, "MULTIPLY", w, wetness * .7), b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = .10; bump(m, h, .85, bumpd); return m


# ------------------------------------------------------------------ the dam
CREST, BASE, SL = 46.0, -80.0, .55
def fx(z): return -92 + (CREST - z) * SL   # x of the face at height z
def whitewater(name="ww", seed=0, a0=.5, scale=.55):
    if name in MC: return MC[name]
    m = P(name, (.80, .86, .92), .42); b = bsdf(m); co = N(m, "TexCoord").outputs["UV"]; mp = N(m, "Mapping"); mp.inputs["Location"].default_value = (seed * 7.3, seed * 3.1, 0); L(m, co, mp.inputs[0]); fl = N(m, "CombineXYZ"); va = N(m, "VectorMath", _operation="ADD"); L(m, mp.outputs[0], va.inputs[0]); L(m, fl.outputs[0], va.inputs[1]); H.setdefault("flow", []).append(fl.inputs[1]); co = va.outputs[0]; n1 = noi(m, co, scale, 9, .66, (1, .10, 1)); n2 = noi(m, co, scale * 4.2, 8, .7, (1, .16, 1)); n = mt(m, "ADD", mt(m, "MULTIPLY", n1, .6), mt(m, "MULTIPLY", n2, .4)); L(m, rng(m, n, a0 - .10, a0 + .10, 0, 1), b.inputs["Alpha"]); L(m, mix(m, rng(m, n, .4, .62, 0, 1), (.20, .29, .36), (.86, .92, .97)), b.inputs["Base Color"]); b.inputs["Subsurface Weight"].default_value = 0; bump(m, n, 1, .5); return m


PZ, PX = -30.0, -42.0   # floor and mouth of the tunnel
def portal(m):
    sc = section(); w, h, d = 4.3, 8.2, 14; k = len(sc); out = []
    for y, z in sc: out.append((-w, z * h / 5) if y <= -TW + .001 and z < TH else (w, z * h / 5) if y >= TW - .001 and z < TH else (max(-w, min(w, y * 2.2)), h))
    v = [(PX, y, PZ + z) for y, z in sc] + [(PX, y, PZ + z) for y, z in out]; mesh("pface", v, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], m, smooth=False)
    for i in (-1, 1): box((d, .3, h), m, (PX - d / 2, i * (w - .15), PZ + h / 2), bev=0)
    box((d + 1.2, 2 * w + .8, .7), m, (PX - d / 2 + .5, 0, PZ + h + .3), bev=.06); box((5, 2 * w + 3, .8), m, (PX + 2, 0, PZ - .42), bev=.06); mesh("lip", [(PX + dx, y * r, PZ + (z - 0) * r2) for dx, r, r2 in ((.0, 1, 1), (.16, 1, 1), (.16, 1.10, 1.06), (.0, 1.10, 1.06)) for y, z in sc], [(r * k + c, r * k + c + 1, (r + 1) * k + c + 1, (r + 1) * k + c) for r in range(3) for c in range(k - 1)], m)
    for i in (-1, 1):
        for z in (0, .5, 1.0): tube([(PX + 4.3, i * 5.4, PZ + .1 + z), (PX - .1, i * 5.4, PZ + .1 + z)], .03, dsteel())
        for x in np.arange(0, 4.6, 1.1): tube([(PX + x, i * 5.4, PZ - .1), (PX + x, i * 5.4, PZ + 1.1)], .03, dsteel())
        box((.14, .7, .14), glow("lamp", (.80, .90, 1.0), 40), (PX + .1, i * 3.3, PZ + 5.6), bev=.02); light("SPOT", (PX + .4, i * 3.3, PZ + 5.5), 220, (PX + 3, i * 3.0, PZ), .15, angle=130)


def shift(v):   # slide everything built so far
    for o in kit.S.collection.objects:
        if o.parent is None: o.location = V(o.location) + V(v)


def dam(flow=0.0):
    con = concrete("damc", size=5.2, dark=.62, joints=(3.0, 15.0, .10), bumpd=.05, wetness=.8); con2 = concrete("damp", size=4.0, dark=.60, bumpd=.03, wetness=.7); Y = 190
    q = lambda y0, y1, z0, z1: mesh("face", [(fx(z), y, z) for z in (z1, z0) for y in (y0, y1)], [(0, 2, 3, 1)], con, smooth=False)
    q(-Y, -2.3, BASE, CREST); q(2.3, Y, BASE, CREST); q(-2.3, 2.3, BASE, PZ); q(-2.3, 2.3, PZ + 4.9, CREST); portal(con2)
    box((16, 2 * Y, 5), con2, (-100, 0, CREST + 2.5 - 2.4), bev=.2); box((.5, 2 * Y, 1.3), con2, (-91.8, 0, CREST + 3.2), bev=.05)
    for y in np.arange(-Y, Y, 3.0): box((.9, .5, 1.5), con2, (-91.7, y, CREST + 1.9), bev=.06)   # brackets under the walkway
    bays = [-30.5, -10.2, 10.2, 30.5]; wd = 15.6; gm = smudge(P("gate", (.085, .10, .115), .5, .6), .35, .7, .4)
    for i, y in enumerate(bays + [bays[-1] + 20.35]):   # piers
        yy = y - 10.15; box((21, 4.4, 17), con2, (-94, yy, CREST + 3), bev=.5); lathe([(0, -5.4), (2.2, -5.4), (2.2, 11.6), (0, 11.6)], con2, (-83.5, yy, CREST), (0, 0, 1), 32); box((9, 5.6, 1.2), con2, (-95, yy, CREST + 12), bev=.15)
        for s in (-1, 1): box((.35, .35, 2.6), dsteel(), (-90.6, yy + s * 1.7, CREST + 13.8), bev=.03)
    box((8.4, 88, 1.5), con2, (-95.5, 0, CREST + 13.3), bev=.12); [box((.10, 88, .10), dsteel(), (-91.1, 0, CREST + 14.05 + k * .55), bev=0) for k in range(1, 3)]; [box((.09, .09, 1.25), dsteel(), (-91.1, y, CREST + 14.6), bev=0) for y in np.arange(-44, 44, 2.2)]
    for i, y in enumerate(bays):   # raised gates with ribs, water pouring under them
        th = np.linspace(-.10, .62, 14); R = 14.0; gv = [(-105 + R * math.cos(t), yy, CREST + 1.5 + R * math.sin(t)) for t in th for yy in (y - wd / 2, y + wd / 2)]; g = mesh("gate", gv, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(13)], gm)
        for t in th[1::2]: box((.5, wd, .28), gm, (-105 + (R + .2) * math.cos(t), y, CREST + 1.5 + (R + .2) * math.sin(t)), (0, -t, 0), .03)
        for s in np.linspace(-1, 1, 7): [box((.42, .24, 1.7), gm, (-105 + (R + .22) * math.cos(t), y + s * (wd / 2 - .3), CREST + 1.5 + (R + .22) * math.sin(t)), (0, -t, 0), .02) for t in th[1:-1:2]]
        rows, cols = 220, 46; g_ = np.random.default_rng(i)   # the falling sheet, thickening as it breaks up
        for lay, (off, a0, seed) in enumerate(((.35, .42, 1), (1.0, .50, 2), (1.9, .56, 3))):
            z = np.linspace(CREST - .5, BASE, rows); ys = np.linspace(-wd / 2, wd / 2, cols); vv = []; uv = []
            for a, zz in enumerate(z):
                s = a / (rows - 1); spread = 1 + .10 * s
                for c in ys: q = noise.noise(V((c * .35 + i * 9, zz * .06 + flow * .06 + lay * 5, seed))) + .5 * noise.noise(V((c * 1.1, zz * .16 + flow * .16, seed + 3))); vv.append((fx(zz) + off * (.25 + s * 1.5) + q * (.15 + 1.5 * s), y + c * spread, zz)); uv.append((c, zz + flow))
            f = np.array([(a * cols + c, a * cols + c + 1, (a + 1) * cols + c + 1, (a + 1) * cols + c) for a in range(rows - 1) for c in range(cols - 1)]); mesh("sheet", vv, f, whitewater(f"ww{lay}{i}", seed * 3 + i, a0), uv=uv)
    for s in (-1, 1):   # training walls beside the chute
        v = [(fx(z) + d, s * 42 + w, z) for z in (CREST, BASE) for d in (-1, 4.5) for w in (-1, 1)]; mesh("wall", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (2, 3, 7, 6)], con2, smooth=False)
    rk = bpy.data.materials.new("rock"); rk.use_nodes = True; rm = rk; n = noi(rm, N(rm, "TexCoord").outputs["Object"], .12, 12, .68); L(rm, mix(rm, n, (.010, .012, .013), (.075, .082, .088)), bsdf(rm).inputs["Base Color"]); L(rm, rng(rm, n, .3, .7, .22, .6), bsdf(rm).inputs["Roughness"]); bump(rm, n, 1, 1.6)
    for s in (-1, 1):   # canyon walls
        nx, nz = 110, 90; vv = []
        for a in range(nx):
            for c in range(nz):
                x, z = -150 + a * 3.4, BASE - 5 + c * 2.6; o = V((x * .012, z * .014, s * 3.0)); q = noise.fractal(o, .9, 2.1, 6) * 26 + noise.ridged_multi_fractal(o * 3.2, .9, 2.1, 5, 1, 2) * 5; vv.append((x, s * (118 + (z - BASE) * .30 + q - max(0, x) * .10), z))
        f = [(a * nz + c, (a + 1) * nz + c, (a + 1) * nz + c + 1, a * nz + c + 1)[::s] for a in range(nx - 1) for c in range(nz - 1)]; mesh("cliff", vv, f, rk)
    wm = P("river", (.010, .016, .020), .10, spec=.6); n = noi(wm, N(wm, "TexCoord").outputs["Object"], .5, 9, .7); bump(wm, n, 1, .8); foam = rng(wm, noi(wm, N(wm, "TexCoord").outputs["Object"], .10, 10, .72), .47, .6, 0, 1); L(wm, mix(wm, foam, (.010, .016, .020), (.72, .8, .86)), bsdf(wm).inputs["Base Color"]); L(wm, rng(wm, foam, 0, 1, .08, .6), bsdf(wm).inputs["Roughness"]); mesh("river", [(-60, -200, BASE + 1), (260, -200, BASE + 1), (260, 200, BASE + 1), (-60, 200, BASE + 1)], [(0, 1, 2, 3)], wm)
    lm = glow("lamp", (.80, .90, 1.0), 40)
    for y in np.arange(-176, 180, 22.0):   # lamps along the crest
        if abs(y) < 44: continue
        tube([(-93, y, CREST + 3), (-93, y, CREST + 9), (-91.4, y, CREST + 9.6)], .09, dsteel()); box((.9, .35, .14), lm, (-91.0, y, CREST + 9.5), bev=.02); light("SPOT", (-91, y, CREST + 9.3), 900, (-88, y, 0), .2, angle=120)
    for y in bays: light("SPOT", (-83, y, CREST + 13), 5200, (-60, y, -30), .4, angle=74, blend=.7); box((.4, 1.1, .3), lm, (-90.4, y, CREST + 12.4), bev=.03)
    for y in (-52, 52): light("SPOT", (10, y, BASE + 6), 9000, (-60, y * .35, -20), .8, angle=64, blend=.8)


# ------------------------------------------------------------------ the inspection tunnel (runs along -X from x = 0)
TW, TH = 2.35, 2.7   # half width, wall height before the arch
def section(k=30, w=TW, h=TH): return [(-w, 0), (-w, h * .5)] + [(-w * math.cos(t), h + w * .92 * math.sin(t)) for t in np.linspace(0, pi, k)] + [(w, h * .5), (w, 0)]
def tunnel(length=120, every=3.0, lamps=9.0, water_=True, x0=0.0, dim=1.0, lamp_e=95):
    con = concrete("tunc", "dirty_concrete", 2.6, "concrete_layers_02", .52, stain=.9, wetness=.85, bumpd=.010); con2 = concrete("tunf", "concrete_floor_worn_001", 2.6, "wet_mossy_concrete_wall", .50, stain=.5, wetness=.9, bumpd=.008); sc = section(); k = len(sc)
    n = int(length / every)
    for i in range(n):   # poured rings with an open joint between them
        a, b = x0 - i * every - .012, x0 - (i + 1) * every + .012; j = [(.0, 0), (.02, .022)]; xs = [a, a - .02, b + .02, b]; off = [.030, 0, 0, .030]; vv = [(x, y * (1 + o / TW), z + (o if z > TH * .9 else 0)) for x, o in zip(xs, off) for y, z in sc]; o = mesh("ring", vv, [(r * k + c, r * k + c + 1, (r + 1) * k + c + 1, (r + 1) * k + c) for r in range(3) for c in range(k - 1)], con); edge(o, 24)
        for y in (-TW * .62, TW * .62): lathe([(0, .004), (.018, .004), (.022, 0)], black_(), (a - every * .25, y * 1.0, 0), (0, 0, 1), 16)
    mesh("back", [(x0 + .2, -TW - .1, -.1), (x0 - length, -TW - .1, -.1), (x0 - length, -TW - .1, 6), (x0 + .2, -TW - .1, 6), (x0 + .2, TW + .1, -.1), (x0 - length, TW + .1, -.1), (x0 - length, TW + .1, 6), (x0 + .2, TW + .1, 6)], [(0, 1, 2, 3), (4, 7, 6, 5), (3, 2, 6, 7)], P("void", (.004, .004, .004), .9), smooth=False)
    nx, ny = int(length * 6), 40; xs, ys = np.linspace(x0 + .5, x0 - length, nx), np.linspace(-TW, TW, ny); vv = [(x, y, .018 * noise.noise(V((x * .5, y * .8, 0))) + .010 * noise.noise(V((x * 2.1, y * 2.1, 4))) + .030 * (abs(y) / TW) ** 3) for x in xs for y in ys]; big("floor", np.array(vv), np.array([(a * ny + b, a * ny + b + 1, (a + 1) * ny + b + 1, (a + 1) * ny + b) for a in range(nx - 1) for b in range(ny - 1)]), con2)
    if water_:   # a skin of water over the low parts, ringed by drips
        wm = P("puddle", (.006, .008, .010), .015, spec=.6, coat=0); co = N(wm, "TexCoord").outputs["Object"]; rp = noi(wm, co, 9, 3, .5); bump(wm, rp, .10, .006); mesh("puddle", [(x0 + .5, -TW, .004), (x0 - length, -TW, .004), (x0 - length, TW, .004), (x0 + .5, TW, .004)], [(0, 3, 2, 1)], wm)
    rst = pipe_paint(); cab = P("cab", (.012, .012, .013), .42)
    for y, z, r in ((TW - .20, .62, .105), (TW - .16, .95, .060), (TW - .15, 1.13, .045)):
        lathe([(r, 0), (r, length)], rst, (x0, y, z), (-1, 0, 0), 28)
        for i in range(int(length / every)): x = x0 - (i + .5) * every; lathe([(r, -.05), (r * 1.55, -.05), (r * 1.55, -.012), (r * 1.15, -.012), (r * 1.15, .012), (r * 1.55, .012), (r * 1.55, .05), (r, .05)], rst, (x, y, z), (1, 0, 0), 28); box((.05, .24, .03), dsteel(), (x + .45, TW - .08, z - r - .015), bev=.004)
    for j in range(5): tube([(x0 - i * 1.5, -TW + .10 + .0, 2.35 + j * .045 - .022 * (i % 2)) for i in range(int(length / 1.5) + 1)], .014, cab, res=4)
    for i in range(int(length / 1.5)): box((.03, .16, .30), dsteel(), (x0 - i * 1.5, -TW + .07, 2.44), bev=.004)
    with bpy.data.libraries.load(os.path.join(MOD, "industrial_wall_lamp", "industrial_wall_lamp.blend")) as (a, b): b.objects = a.objects
    src = [o for o in b.objects if o and o.type == "MESH"]; pos = []
    for i in range(int(length / lamps)):
        x = x0 - 2.2 - i * lamps; e = empty((x, -TW + .02, 2.02)); e.scale = (1.35,) * 3; e.rotation_euler = (0, 0, pi / 2 + pi / 2); pos.append((x, -TW + .16, 2.10))
        for o in src: c = bpy.data.objects.new("lampm", o.data); add(c, e); c.matrix_local = o.matrix_basis.copy(); c.visible_shadow = False
        light("AREA", (x, -TW + .20, 2.12), lamp_e * dim, (x, 0, 1.6), .16, (.80, .90, 1.0), sy=.30)
    return pos
def pipe_paint():
    """Old dark paint on steel: chipped to rust at the scars, streaked by drips, with a broken film of water."""
    if "pipe" in kit.MC: return kit.MC["pipe"]
    m = P("pipe", (.05, .06, .066), .5, .0, spec=.5); b = bsdf(m); co = N(m, "TexCoord").outputs["Object"]
    big_ = noi(m, co, 7, 8, .66); fine = noi(m, co, 60, 10, .72); run = noi(m, co, 26, 6, .62, (.8, 1, .16)); chip = rng(m, mt(m, "ADD", mt(m, "MULTIPLY", big_, .55), mt(m, "MULTIPLY", fine, .45)), .545, .565, 0, 1); grime = rng(m, run, .42, .68, 0, 1)
    paint = mix(m, grime, (.050, .061, .068), (.014, .016, .017)); rust = mix(m, fine, (.030, .017, .011), (.085, .046, .026)); L(m, mix(m, chip, paint, rust), b.inputs["Base Color"])
    wet_ = rng(m, noi(m, co, 11, 7, .6), .44, .56, 0, 1); L(m, mix(m, wet_, mix(m, chip, (.42,) * 3, (.86,) * 3), (.10,) * 3), b.inputs["Roughness"])
    h = mt(m, "SUBTRACT", mt(m, "MULTIPLY", noi(m, co, 240, 4, .6), .30), mt(m, "MULTIPLY", chip, .75)); bump(m, mt(m, "ADD", h, mt(m, "MULTIPLY", fine, .35)), .55, .0011); return m
def flange_detail(x):
    """Bolt heads round the three flanges at x, and rain hanging on the pipes near them."""
    g = np.random.default_rng(4); st = smudge(P("bolthead", (.060, .062, .064), .45, .9), .28, .6, 40); p, nv = [], []
    for y, z, r in ((TW - .20, .62, .105), (TW - .16, .95, .060), (TW - .15, 1.13, .045)):
        n = 10 if r > .1 else 8; k = r * .115
        for i in range(n):
            a = 2 * pi * (i + .5) / n; q = V((0, math.cos(a), math.sin(a))) * r * 1.34
            for s in (-1, 1): c = V((x, y, z)) + q + V((s * .049, 0, 0)); lathe([(k * 1.45, 0), (k * 1.45, r * .02), (0, r * .02)], st, c, (s, 0, 0), 20); lathe([(k, 0), (k, r * .14), (k * .86, r * .16), (0, r * .16)], st, c + V((s * r * .02, 0, 0)), (s, 0, 0), 6, sharp=20); lathe([(k * .55, 0), (k * .55, r * .26), (0, r * .26)], st, c + V((s * r * .02, 0, 0)), (s, 0, 0), 14)
        m = 900; a = g.normal(pi / 2, 1.15, m); dx = g.uniform(-.55, .8, m); on = np.abs(dx) < .05; rr = np.where((np.abs(dx) > .012) & on, r * 1.55, np.where(on, r * 1.15, r)); d = np.stack([0 * a, np.cos(a), np.sin(a)], 1); p.append(np.stack([x + dx, 0 * a + y, 0 * a + z], 1) + d * rr[:, None]); nv.append(d)
    p, nv = np.concatenate(p), np.concatenate(nv); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); iv = np.array([v.co[:] for v in bm.verts]); fi = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); vs = []
    for q, n in zip(p, nv): s = .0007 + .0034 * g.random() ** 3.4; vs.append(q + (iv * (s, s, s * .5)) @ np.array(frame(n).to_matrix()).T)
    import drone; big("pipedrops", np.concatenate(vs), np.concatenate([fi + i * len(iv) for i in range(len(p))]), drone.water())
def black_(): return P("blk", (.01, .01, .011), .5)


# ------------------------------------------------------------------ the two links, made visible
def strand(pts, r=.0011, es=10, beads=0, seed=2, parent=None, pulses=None):
    """The glass strand: a clear skin, light inside, beads of water hanging along it."""
    pts = [V(p) for p in pts]; tube(pts, r, P("skin", (.9, .96, 1), .02, trans=1, ior=1.45), parent, 12); m = glow("core", (.16, .46, 1.0), es)
    if pulses and "corep" not in m: m["corep"] = 1; co = N(m, "TexCoord").outputs["Generated"]
    tube(pts, r * .55, m, parent, 12); g = random.Random(seed); cu = [V(p) for p in pts]; ln = [0]
    for a, b in zip(cu, cu[1:]): ln.append(ln[-1] + (b - a).length)
    for _ in range(beads):
        t = g.random() * ln[-1]; i = max(0, next(k for k, l in enumerate(ln) if l >= t) - 1); f = (t - ln[i]) / max(1e-6, ln[i + 1] - ln[i]); p = cu[i].lerp(cu[i + 1], f); s = r * g.uniform(1.6, 4.2) * (1 if g.random() < .85 else 1.5); import drone as D; lathe([(0, -1.35 * s), (.55 * s, -1.15 * s), (.95 * s, -.55 * s), (1.0 * s, 0), (.72 * s, .62 * s), (.3 * s, .95 * s), (0, 1.1 * s)], D.water(), p - V((0, 0, s * .35)), (0, 0, 1), 18, parent, 80)
def spline(P_, n=24):
    P_ = [V(p) for p in P_]; P_ = [2 * P_[0] - P_[1]] + P_ + [2 * P_[-1] - P_[-2]]; out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P_[-2]]


def wave(p, r, a=1.0, thick=.05, col=(.12, .36, 1.0), broken=0.0, es=3.0):
    """One radio wavefront: a shell of light seen at its rim, torn where it has been scattered."""
    m = bpy.data.materials.new("wave"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); lw = N(m, "LayerWeight", Blend=.5); rim = mt(m, "POWER", lw.outputs["Facing"], 22.0); co = N(m, "NewGeometry").outputs["Position"]; f = mt(m, "MULTIPLY", mt(m, "ADD", rim, .004), a)
    n = noi(m, co, 1.7, 7, .66); f = mt(m, "MULTIPLY", f, rng(m, n, .30 + .22 * broken, .55 + .08 * broken, 1 - .3 - .7 * broken, 1.0))
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); L(m, mt(m, "MULTIPLY", f, es), e.inputs[1]); t = nt.nodes.new("ShaderNodeBsdfTransparent"); ad = nt.nodes.new("ShaderNodeAddShader"); L(m, e.outputs[0], ad.inputs[0]); L(m, t.outputs[0], ad.inputs[1]); L(m, ad.outputs[0], o.inputs[0])
    import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=r); me = bpy.data.meshes.new("wave"); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), True)); me.materials.append(m); w = add(bpy.data.objects.new("wave", me)); w.location = p; w.visible_shadow = False; return w


def rings(mats, src):
    """Wavefronts drawn where they meet the concrete. src: dicts of c, gap, reach, es, broken, col. Returns live handles per sender."""
    out = [dict(c=[], ph=[], es=[]) for _ in src]
    for m in mats:
        b = bsdf(m); po = N(m, "NewGeometry").outputs["Position"]; tot = None
        for k, q_ in enumerate(src):
            gap, reach, es, broken, col = q_.get("gap", .55), q_.get("reach", 5.2), q_.get("es", 9), q_.get("broken", .8), q_.get("col", (.10, .34, 1.0))
            s = N(m, "VectorMath", _operation="SUBTRACT"); L(m, po, s.inputs[0]); s.inputs[1].default_value = q_["c"]; ln = N(m, "VectorMath", _operation="LENGTH"); L(m, s.outputs[0], ln.inputs[0]); d = ln.outputs["Value"]; q = noi(m, po, 1.3, 5, .6); d2 = mt(m, "ADD", d, mt(m, "MULTIPLY", mt(m, "SUBTRACT", q, .5), mt(m, "MULTIPLY", d, .055 * broken)))
            ph = N(m, "Value"); ph.outputs[0].default_value = 0; ev = N(m, "Value"); ev.outputs[0].default_value = es; f = mt(m, "FRACT", mt(m, "SUBTRACT", mt(m, "ADD", mt(m, "DIVIDE", d2, gap), 1000), ph.outputs[0])); edge_ = mt(m, "ADD", mt(m, "POWER", f, 34), mt(m, "MULTIPLY", mt(m, "POWER", f, 4), .16)); fall = mt(m, "EXPONENT", mt(m, "MULTIPLY", d, -3.0 / reach)); tr = rng(m, noi(m, po, 2.6, 7, .66), .40, .60, 0, 1); keep = mt(m, "SUBTRACT", 1, mt(m, "MULTIPLY", mt(m, "SUBTRACT", 1, tr), mt(m, "MULTIPLY", mt(m, "DIVIDE", d, reach), broken, clamp=True)), clamp=True)
            v = mt(m, "MULTIPLY", mt(m, "MULTIPLY", mt(m, "MULTIPLY", edge_, fall), keep), ev.outputs[0]); c = mix(m, 1, col, v, "MULTIPLY"); tot = c if tot is None else mix(m, 1, tot, c, "ADD"); out[k]["c"].append(s.inputs[1]); out[k]["ph"].append(ph.outputs[0]); out[k]["es"].append(ev.outputs[0])
        L(m, tot, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1
    return out


def haze(dist, col, power=1.0, top=0.0):
    """Distance haze in every surface: far things sink into the colour of the horizon."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith(("rainw", "bolt")): continue
        o = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not o or not o.inputs["Surface"].links: continue
        src = o.inputs["Surface"].links[0].from_socket; f = mt(m, "SUBTRACT", 1, mt(m, "EXPONENT", mt(m, "MULTIPLY", mt(m, "POWER", mt(m, "DIVIDE", N(m, "CameraData").outputs["View Distance"], dist), power), -1))); f = mt(m, "MULTIPLY", f, N(m, "LightPath").outputs["Is Camera Ray"]); e = N(m, "Emission"); e.inputs[0].default_value = (*col, 1); x = m.node_tree.nodes.new("ShaderNodeMixShader"); L(m, f, x.inputs[0]); L(m, src, x.inputs[1]); L(m, e.outputs[0], x.inputs[2]); L(m, x.outputs[0], o.inputs["Surface"])


def camera(p, t, lens, f=2.8, focus=None, roll=0.0):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.clip_end = 40000; c.clip_start = .01; c.dof.use_dof = f is not None
    if f: c.dof.aperture_fstop = f; c.dof.focus_distance = (V(focus if focus is not None else t) - V(p)).length; c.dof.aperture_blades = 9
    o = add(bpy.data.objects.new("cam", c)); o.location = p; q = (V(t) - V(p)).to_track_quat("-Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll); kit.S.camera = o; return o


def path(x): return V((x, .55 * math.sin(x * .085) + .3 * math.sin(x * .031), .45 * math.sin(x * .066 + 1.2)))
def glass_core(length=150, t=0.0, R=1.0, n=15, seed=4):
    """Inside the strand, enormously enlarged: light keeps bouncing off the wall, so it stays in and races along."""
    k, m_ = 64, 520; xs = np.linspace(-4, length, m_); v = []; uv = []
    for x in xs:
        p = path(x); d = (path(x + .1) - p).normalized(); q = frame(d)
        for j in range(k): a = 2 * pi * j / k; v.append(p + q @ V((R * math.cos(a), R * math.sin(a), 0))); uv.append((j / k, x))
    f = np.array([(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(m_ - 1) for j in range(k)])
    m = P("corewall", (.004, .010, .026), .06, spec=.5, coat=.4); b = bsdf(m); po = N(m, "NewGeometry").outputs["Position"]; mp = N(m, "Mapping"); mp.inputs["Scale"].default_value = (.045, 7, 7); mp.inputs["Location"].default_value = (-t * .9, 0, 0); L(m, po, mp.inputs[0]); s1 = noi(m, mp.outputs[0], 1.0, 6, .62); s2 = noi(m, mp.outputs[0], 3.1, 5, .6); st = mt(m, "ADD", rng(m, s1, .56, .74, 0, 1), mt(m, "MULTIPLY", rng(m, s2, .60, .74, 0, 1), .5))
    b.inputs["Emission Color"].default_value = (.10, .36, 1, 1); L(m, mt(m, "MULTIPLY", st, .30), b.inputs["Emission Strength"]); L(m, rng(m, s1, .3, .7, .03, .22), b.inputs["Roughness"]); H["wall"] = mp.inputs["Location"]; mesh("core", [tuple(x) for x in v], f, m); g = random.Random(seed); H["rays"] = []
    for i in range(n):   # each ray: straight runs from wall to wall
        a, da, x = g.uniform(0, 2 * pi), g.uniform(2.2, 3.6) * g.choice((-1, 1)), -4 + g.uniform(0, 6); pts = []; step = g.uniform(5, 13)
        while x < length: q = frame((path(x + .1) - path(x)).normalized()); pts.append(path(x) + q @ V((R * .985 * math.cos(a), R * .985 * math.sin(a), 0))); x += step; a += da
        tube(pts, .0015, beam(glow("ray", (.08, .32, 1.0), 2.4), .4, 2.2, 1.0), res=3); u = [(pts[j + 1] - pts[j]).length for j in range(len(pts) - 1)]; H["rays"].append((pts, u, np.concatenate([[0], np.cumsum(u)]), g.uniform(17, 23), g.uniform(0, 30)))
    pulses(t)
    e = path(length); box((.2, 3, 3), glow("end", (.62, .82, 1), 9), e, bev=0); light("AREA", path(length - 1), 500, path(0), 1.6, (.55, .78, 1)); return path


def beam(m, near=.6, far=4.4, k=2.0):
    """A beam of light, not a tube: soft at its edges, and gone before it touches the lens."""
    if "beam" in m: return m
    m["beam"] = 1; nt = m.node_tree; o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); w = N(m, "LayerWeight"); w.inputs["Blend"].default_value = .5; d = N(m, "CameraData").outputs["View Distance"]
    f = mt(m, "MULTIPLY", rng(m, w.outputs["Facing"], .05, .85, 1, 0), mt(m, "POWER", rng(m, d, near, far, 0, 1), k)); x = N(m, "MixShader"); L(m, f, x.inputs[0]); L(m, N(m, "BsdfTransparent").outputs[0], x.inputs[1]); L(m, bsdf(m).outputs[0], x.inputs[2]); L(m, x.outputs[0], o.inputs["Surface"]); return m


def pulses(t, back=0.0, x0=-1e9, x1=1e9):
    """Pulses of light at time t. back > 0 adds the commands coming the other way."""
    for o in H.get("pulse", []): d = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(d)
    out = H["pulse"] = []; hot, tail, cmd, ctail = (beam(m) for m in (glow("pulse", (.45, .72, 1.0), 40), glow("tail", (.14, .44, 1.0), 15), glow("cmd", (.78, .90, 1.0), 60), glow("ctail", (.50, .74, 1.0), 9)))
    for i, (pts, u, cu, sp, ph) in enumerate(H["rays"]):
        at = lambda s: (lambda j: pts[j].lerp(pts[j + 1], (s - cu[j]) / max(1e-6, u[j])))(min(len(u) - 1, max(0, int(np.searchsorted(cu, s, "right")) - 1)))
        for way, m1, m2 in ((1, hot, tail), (-1, cmd, ctail)):
            if way < 0 and (not back or i % 2): continue
            for c in np.arange((ph + way * t * sp) % 30 - 30, cu[-1], 30.0):
                for a0, a1, r, m in ((0, 1.9, .0046, m1), (-4.5, 0, .0026, m2)):
                    if way < 0: a0, a1 = -a1, -a0; r *= back
                    s0, s1 = max(0, c + a0), min(cu[-1], c + a1)
                    if s1 - s0 < .05 or s1 < x0 or s0 > x1: continue
                    out.append(tube([at(s) for s in [s0, *[c_ for c_ in cu if s0 < c_ < s1], s1]], r * 1.35, m, res=3))
