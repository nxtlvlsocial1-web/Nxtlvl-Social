"""The hero drone. +X is forward, +Z is up, metres. kind="fiber" carries the spool of glass, kind="radio" the antennas."""
from kit import *
import kit
BLUE = (.10, .34, 1.0)
TEX = os.path.join(AS, "tex")


# ------------------------------------------------------------------ materials
def wet(m, lo, hi, scale=9.0):   # rain on a surface: a thin glossy film with runs and beads in its bump
    b = bsdf(m); smudge(m, lo, hi, scale); b.inputs["Coat Weight"].default_value = .55; b.inputs["Coat Roughness"].default_value = .04
    f = N(m, "TexNoise", Scale=34, Detail=4, Roughness=.6); L(m, coords(m, scale=(1, 1, .22)), f.inputs["Vector"])
    bn = N(m, "Bump", Strength=.22, Distance=.0016); L(m, f.outputs["Fac"], bn.inputs["Height"]); L(m, bn.outputs[0], b.inputs["Coat Normal"]); return m


def shell():   # moulded matt black casing, fine grain, wet
    if "shell" in MC: return MC["shell"]
    m = P("shell", (.016, .017, .019), .46); g = N(m, "TexNoise", Scale=1500, Detail=2); L(m, coords(m), g.inputs["Vector"]); bump(m, g.outputs["Fac"], .10, .0002); return wet(m, .34, .56)


def grey(): return MC["grey"] if "grey" in MC else wet(P("grey", (.055, .058, .064), .4), .28, .48, 14)
def alu():
    if "alu" in MC: return MC["alu"]
    m = P("alu", (.30, .315, .335), .28, 1); g = N(m, "TexNoise", Scale=26, Detail=6); L(m, coords(m, scale=(1, 1, 60)), g.inputs["Vector"]); L(m, rng(m, g.outputs["Fac"], .3, .7, .16, .38), bsdf(m).inputs["Roughness"]); return m
def black(): return MC["black"] if "black" in MC else smudge(P("black", (.010, .011, .012), .4), .28, .5, 20)


def carbon():   # 2x2 twill under clear resin
    if "carbon" in MC: return MC["carbon"]
    m = P("carbon", (.02, .02, .022), .3); co = coords(m); s = N(m, "SeparateXYZ"); L(m, co, s.inputs[0])
    def mt(op, a, b=0):
        n = N(m, "Math", _operation=op)
        for i, x in enumerate((a, b)):
            if hasattr(x, "links"): L(m, x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[0]
    k = 900; u, v = mt("FLOOR", mt("MULTIPLY", s.outputs[0], k)), mt("FLOOR", mt("MULTIPLY", mt("ADD", s.outputs[1], s.outputs[2]), k)); w = mt("GREATER_THAN", mt("FLOORED_MODULO", mt("ADD", u, v), 4), 1.5)
    c = N(m, "MixRGB"); c.inputs[1].default_value = (.009, .009, .010, 1); c.inputs[2].default_value = (.020, .021, .023, 1); L(m, w, c.inputs[0]); L(m, c.outputs[0], bsdf(m).inputs["Base Color"]); L(m, rng(m, w, 0, 1, .30, .38), bsdf(m).inputs["Roughness"])
    i = bsdf(m).inputs; i["Coat Weight"].default_value = 1; i["Coat Roughness"].default_value = .05; f = N(m, "TexNoise", Scale=60, Detail=3); L(m, coords(m), f.inputs["Vector"]); bn = N(m, "Bump", Strength=.15, Distance=.001); L(m, f.outputs["Fac"], bn.inputs["Height"]); L(m, bn.outputs[0], i["Coat Normal"]); return m


def bladem(): return MC["bladem"] if "bladem" in MC else smudge(P("bladem", (.005, .0055, .006), .25, spec=.32), .14, .30, 20)
def lens_glass(): return P("lensglass", (.004, .005, .010), .02, 0, 1, spec=.9)
def water(): return P("water", (1, 1, 1), .0, trans=1, ior=1.333)
def led(es=26, name="led"): return glow(name, BLUE, es)
def glassfiber(): return P("glassfiber", (.085, .15, .24), .16, .30, .8)


def decal(img, size, p, rot, parent, es=.0):   # a printed logo on a plate just above the surface
    k = "dec_" + img
    if k not in MC:
        m = P(k, (.86, .88, .91), .38); t = N(m, "TexImage", _image=bpy.data.images.load(os.path.join(TEX, img), check_existing=True)); t.extension = "CLIP"; uv = N(m, "TexCoord"); L(m, uv.outputs["UV"], t.inputs[0]); L(m, t.outputs["Alpha"], bsdf(m).inputs["Alpha"]); bsdf(m).inputs["Emission Color"].default_value = (.75, .87, 1, 1); bsdf(m).inputs["Emission Strength"].default_value = es
    im = bpy.data.images[img]; h = size * im.size[1] / im.size[0]; o = mesh("decal", [(-size / 2, -h / 2, 0), (size / 2, -h / 2, 0), (size / 2, h / 2, 0), (-size / 2, h / 2, 0)], [(0, 1, 2, 3)], MC[k], parent, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = p; o.rotation_euler = rot; return o


# ------------------------------------------------------------------ shapes
def loft(st, m, parent, half=None, seg=72, n=3.2, inset=0.0, gap=.0):
    """st: (x, half width, top, bottom, z centre). half: 'up' or 'dn' keeps one side of the seam; None is the whole body."""
    v, f = [], []; full = half is None; a = np.linspace(0, 2 * pi, seg, endpoint=False) if full else np.linspace(0, pi, seg) * (1 if half == "up" else -1); k = len(a)
    for x, w, t, b, zc in st:
        for q in a: c, s = math.cos(q), math.sin(q); y = math.copysign(abs(c) ** (2 / n), c) * max(w - inset, .0006); h = (t if s >= 0 else b) - inset; z = math.copysign(abs(s) ** (2 / n), s) * max(h, .0005); v.append((x, y, zc + z + (0 if full else gap * (1 if half == "up" else -1))))
    for i in range(len(st) - 1): f += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k if full else k - 1)]
    f += [tuple(range(k)), tuple(range((len(st) - 1) * k, len(st) * k))]; o = mesh("loft", v, f, m, parent); edge(o, 34)
    if not full: s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0016; s.offset = -1
    return o


def smooth_st(st, n=8):   # Catmull-Rom between the drawn stations
    P_ = np.array(st, float); P_ = np.vstack([2 * P_[0] - P_[1], P_, 2 * P_[-1] - P_[-2]]); out = []
    for i in range(1, len(P_) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = P_[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(x) for x in out] + [tuple(P_[-2])]


def screw(p, d, parent, r=.0023): return [lathe([(0, .0007), (r * .52, .0007), (r * .52, .0016), (r * .9, .0016), (r, .0009), (r, -.002)], alu(), p, d, 20, parent), lathe([(0, .0008), (r * .5, .0008)], black(), p, d, 6, parent)]


def blade(R, m, parent, ang, spin):   # one airfoil blade: chord, twist and sweep along the span
    v, f = [], []; k = 14; rs = np.linspace(.013, R, 30); prof = [(math.cos(t) * .5, .5 * math.sin(t)) for t in np.linspace(0, 2 * pi, k, endpoint=False)]
    for r in rs:
        s = r / R; c = R * (.055 + .20 * math.sin(pi * min(1, s * .95 + .06)) ** .85 * (1 - .42 * s)) * (1 if s < .96 else max(.25, (1.0 - s) / .04 * .9 + .1)); tw = math.radians(27 - 19 * s) * spin; sw = -.10 * R * s ** 2.2 * spin; th = c * (.13 - .06 * s)
        for a, b in prof: y = a * c * -spin; z = b * th + .06 * c * (1 - 4 * a * a); y, z = y * math.cos(tw) - z * math.sin(tw), y * math.sin(tw) + z * math.cos(tw); v.append((r, y + sw, z + .010 * s ** 2))
    for i in range(len(rs) - 1): f += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
    f += [tuple(range(k)), tuple(range(len(v) - k, len(v)))]; o = mesh("blade", v, f, m, parent); o.rotation_euler[2] = ang; edge(o, 50); return o


# ------------------------------------------------------------------ the aircraft
MOTORS = [(.185, .205, 1), (.185, -.205, -1), (-.175, .215, -1), (-.175, -.215, 1)]; PR = .127
def build(kind="fiber", spin0=0.0, led_es=26):
    root = empty(); root.name = "drone_" + kind; sh, gr, al, bk, cb = shell(), grey(), alu(), black(), carbon()
    st = smooth_st([(-.150, .030, .010, .010, .006), (-.146, .040, .020, .018, .006), (-.110, .050, .030, .026, .004), (-.040, .058, .038, .030, .002), (.040, .058, .037, .030, .001), (.100, .051, .029, .027, .000), (.138, .043, .020, .021, -.002), (.149, .036, .013, .013, -.003)])
    loft(st, sh, root, "up", gap=.0021); loft(st, sh, root, "dn", gap=.0021); loft([(x * .985, w, t, b, z) for x, w, t, b, z in st], bk, root, inset=.0034)
    # the light line in the seam, and the brow light on the nose
    e = led(led_es); pts = [(x, w - .0018, z) for x, w, t, b, z in st if x > .045]; [tube([(x, s * y, z) for x, y, z in pts], .00115, e, root) for s in (1, -1)]
    a = np.linspace(-1, 1, 15); x0, w0 = st[-1][0], st[-1][1]; tube([(x0 + .0012 - .003 * abs(q) ** 3, q * w0 * .93, -.003) for q in a], .0017, e, root)
    # raised spine cover with a printed logo, screws, vents
    sp = smooth_st([(-.118, .016, .004, .004, .030), (-.108, .026, .0070, .004, .0335), (-.030, .031, .0072, .004, .0385), (.045, .029, .0066, .004, .0372), (.080, .018, .0030, .004, .0325)], 6); loft(sp, gr, root, n=4)
    decal("zurel_word_white.png", .098, (-.022, 0, .0470), (0, math.radians(0), pi / 2 * 0), root)
    for x, y in ((-.098, .017), (-.098, -.017), (.058, .017), (.058, -.017)): screw((x, y, .0405 if x < 0 else .0412), (0, y * 3, 1), root)
    for i in range(9): box((.012, .0013, .017), al, (-.150, -.020 + i * .005, .006), bev=.0003, parent=root)
    # flank logos
    for s in (1, -1): decal("zurel_white.png", .074, (-.012, s * .0594, .0165), (pi / 2 - s * 0 + (-.16), 0, pi if s > 0 else 0), root)
    # nose: twin vision sensors under a black glass face
    face = [(.0, .012), (.0055, .012), (.0062, .0112), (.0062, 0)]
    for s in (1, -1): lathe([(0, .0012), (.0042, .0008), (.0050, .0014), (.0062, .0016), (.0066, .0004), (.0066, -.008)], gr, (.147, s * .021, .0052), (1, s * .10, .12), 32, root); lathe([(0, .0022), (.0026, .0016), (.0042, .0002)], lens_glass(), (.1465, s * .021, .0052), (1, s * .10, .12), 32, root)
    # arms, clamps, motors, propellers, feet
    props = []
    for i, (mx, my, sp_) in enumerate(MOTORS):
        s, fx = math.copysign(1, my), math.copysign(1, mx); a = V((fx * .082, s * .044, .004)); b = V((mx, my, .012)); d = (b - a).normalized(); q = frame(d); ln = (b - a).length
        v, f = [], []; k = 40
        for t in np.linspace(0, 1, 10): w, h = .0150 - .0045 * t, .0098 - .0024 * t; v += [a + d * ln * t + q @ V((w * math.copysign(abs(math.cos(z)) ** .72, math.cos(z)), h * math.copysign(abs(math.sin(z)) ** .72, math.sin(z)), 0)) for z in np.linspace(0, 2 * pi, k, endpoint=False)]
        u = q @ V((1, 0, 0))
        for j in range(9): f += [(j * k + c, j * k + (c + 1) % k, (j + 1) * k + (c + 1) % k, (j + 1) * k + c) for c in range(k)]
        mesh("arm", v, f, cb, root)
        lathe([(.0165, -.002), (.0182, 0), (.0182, .017), (.0168, .0185), (.012, .0185)], al, a + d * .004, d, 40, root); [lathe([(.0184, 0), (.0189, .0004), (.0189, .0022), (.0184, .0026)], bk, a + d * (.0075 + j * .0045), d, 40, root) for j in range(2)]
        p = V((mx, my, .012)); lathe([(0, -.0125), (.0145, -.0125), (.0170, -.0105), (.0182, -.004), (.0182, .0065), (.0170, .0085), (0, .0085)], sh, p, (0, 0, 1), 56, root)   # motor cup
        for j in range(14): t = j * 2 * pi / 14; box((.0052, .0034, .0062), copper(), p + V((.0128 * math.cos(t), .0128 * math.sin(t), .0125)), (0, 0, t), .0010, root)
        lathe([(0, .0092), (.0168, .0092), (.0168, .0102), (0, .0102)], bk, p, (0, 0, 1), 48, root)
        h = empty(p, root); h.rotation_euler[2] = spin0 * sp_ + i * 1.1; props.append((h, sp_))
        lathe([(.0152, .0165), (.0176, .0160), (.0180, .0168), (.0180, .0262), (.0166, .0282), (.0070, .0298), (.0062, .0345), (.0040, .0362), (0, .0364)], al, (0, 0, 0), (0, 0, 1), 64, h)
        for j in range(7): t = j * 2 * pi / 7; box((.0070, .0026, .0010), bk, (.0117 * math.cos(t), .0117 * math.sin(t), .0291), (0, -.0, t), .0004, h)
        for j in range(3): blade(PR, bladem(), None, 0, sp_); o = kit.S.collection.objects[-1]; o.parent = h; o.location = (0, 0, .0312); o.rotation_euler[2] = j * 2 * pi / 3
        # foot with a soft end, and a status light under each motor
        ft = p + V((0, 0, -.012)); tube([ft, ft + V((fx * .003, s * .003, -.030)), ft + V((fx * .010, s * .010, -.066))], [.0056, .0046, .0036], cb, root); lathe([(0, -.006), (.0040, -.0055), (.0058, -.002), (.0052, .006), (.003, .008)], rubber(), ft + V((fx * .010, s * .010, -.066)), (0, 0, 1), 24, root)
        lathe([(0, -.0030), (.0030, -.0026), (.0046, -.0008), (.0046, .001)], e if fx > 0 else glow("ledr", BLUE, led_es * .4), p + V((fx * .0135, s * .0135, -.004)), (fx, s, -.35), 20, root)
    # camera gimbal under the nose
    g = empty((.108, 0, -.045), root); lathe([(.010, .017), (.013, .014), (.013, .006), (.0105, .004)], bk, (0, 0, 0), (0, 0, 1), 36, g); [box((.0075, .0042, .040), gr, (0, s * .0262, -.012), bev=.0018, parent=g) for s in (1, -1)]; box((.0095, .056, .0055), gr, (0, 0, .0055), bev=.002, parent=g)
    b = empty((0, 0, -.021), g); r = .0215; lathe([(r * math.cos(t), r * math.sin(t)) for t in np.linspace(-pi / 2, pi / 2 * .62, 26)], sh, (0, 0, 0), (1, 0, .0), 56, b)
    lathe([(.0168, .0130), (.0172, .0176), (.0158, .0190), (.0140, .0186), (.0130, .0150), (.0126, .011)], al, (0, 0, 0), (1, 0, 0), 64, b); lathe([(.0128, .0166), (.0118, .0158), (.0100, .0135), (.0086, .0125)], bk, (0, 0, 0), (1, 0, 0), 56, b); lathe([(0, .0172), (.004, .0168), (.0082, .0152), (.0106, .0132)], lens_glass(), (0, 0, 0), (1, 0, 0), 56, b); lathe([(.0159, .0187), (.0163, .0193), (.0167, .0187)], led(led_es * .28, "ledc"), (0, 0, 0), (1, 0, 0), 64, b)
    out = dict(root=root, props=props, gimbal=g, exit=None)
    if kind == "fiber":   # the spool: a clear canister, thousands of turns of glass, a ceramic eye the strand leaves by
        z = -.056; x = -.052; [lathe([(.016, 0), (.0365, 0), (.0378, .0012), (.0378, .0052), (.0365, .0064), (.016, .0064)], gr, (x + dx, 0, z), (1, 0, 0), 72, root) for dx in (-.042, .036)]
        prof = [];
        for j in range(86): xx = -.034 + j * .068 / 86; prof += [(.0318, xx), (.0327, xx + .00040)]
        lathe(prof, glassfiber(), (x, 0, z), (1, 0, 0), 72, root, 60); out["wind"] = kit.S.collection.objects[-1]; lathe([(.0350, -.036), (.0355, -.036), (.0355, .036), (.0350, .036)], P("canister", (.93, .97, 1), .03, trans=1, ior=1.08), (x, 0, z), (1, 0, 0), 72, root)
        lathe([(.0325, 0), (.030, -.010), (.017, -.027), (.0075, -.037), (.0060, -.040), (.0045, -.038), (.0045, -.030)], sh, (x - .042, 0, z), (1, 0, 0), 64, root); lathe([(.0045, -.0395), (.0062, -.0405), (.0072, -.0385)], P("ceramic", (.85, .87, .9), .12, coat=1), (x - .042, 0, z), (1, 0, 0), 40, root)
        [box((.010, .0050, .034), al, (x + dx, s * .024, -.032), (s * .18, 0, 0), .0014, root) for dx in (-.024, .024) for s in (1, -1)]; out["exit"] = V((x - .083, 0, z)); decal("zurel_word_white.png", .040, (x, -.0383, z + .001), (pi / 2, 0, 0), root)
    else:   # four stub antennas and a transmitter box
        box((.070, .046, .017), gr, (-.055, 0, -.040), bev=.004, parent=root); [box((.0028, .040, .012), bk, (-.080 + j * .0085, 0, -.0475), bev=.0006, parent=root) for j in range(7)]
        for s in (1, -1):
            for dx, ln in ((-.118, .098), (-.086, .080)): p0 = V((dx, s * .030, .024)); d = V((-.34, s * .30, 1)).normalized(); lathe([(.0052, 0), (.0056, .003), (.0050, .011), (.0032, .013)], al, p0, d, 28, root); lathe([(.0031, .012), (.0031, ln * .55), (.0058, ln * .58), (.0060, ln * .96), (.0045, ln), (0, ln + .0008)], bk, p0, d, 28, root)
    return out


def droplets(root, n=2600, seed=3, rmin=.0006, rmax=.0026, blades=False):
    """Beads of rain on every face that looks up or sideways, merged into one mesh parented to the drone."""
    r = np.random.default_rng(seed); dg = bpy.context.evaluated_depsgraph_get(); inv = root.matrix_world.inverted(); T, Nn = [], []
    def kids(o):
        for c in o.children: yield c; yield from kids(c)
    for o in kids(root):
        if o.type not in ("MESH",) or o.name.startswith(("decal", "drops")) or (o.name.startswith("blade") and not blades): continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); m = inv @ o.matrix_world; co = np.array([m @ v.co for v in me.vertices]); t = np.array([x.vertices[:] for x in me.loop_triangles])
        if len(t): T.append(co[t])
        ev.to_mesh_clear()
    T = np.concatenate(T); c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(c, axis=1) + 1e-12; nn = c / A[:, None]; ctr = T.mean(1); w = A * np.clip(nn[:, 2] * 1.0 + .35, .02, None); w[A < 1e-9] = 0; i = r.choice(len(T), n * 2, p=w / w.sum()); u, q = r.random((2, n * 2)); fl = u + q > 1; u[fl], q[fl] = 1 - u[fl], 1 - q[fl]; p = T[i, 0] + (T[i, 1] - T[i, 0]) * u[:, None] + (T[i, 2] - T[i, 0]) * q[:, None]; nv = nn[i]
    # keep only beads on the outside
    from mathutils.bvhtree import BVHTree
    bv = BVHTree.FromPolygons(T.reshape(-1, 3).tolist(), np.arange(len(T) * 3).reshape(-1, 3).tolist()); keep = [k for k in range(len(p)) if bv.ray_cast(V(p[k] + nv[k] * 4e-4), V(nv[k]), .05)[0] is None][:n]
    ico = bpy.data.meshes.new("i"); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(ico); bm.free(); iv = np.array([x.co[:] for x in ico.vertices]); fi = np.array([x.vertices[:] for x in ico.polygons]); vs, fs = [], []
    for j, k in enumerate(keep): s = rmin + (rmax - rmin) * r.random() ** 3.2; q_ = frame(nv[k]); st = 1 + r.random() * .5 * (1 - abs(nv[k][2])); M = np.array(q_.to_matrix()); vs.append(p[k] + (iv * (s, s * st, s * .55)) @ M.T); fs.append(fi + j * len(iv))
    vs, fs = np.concatenate(vs), np.concatenate(fs); return mesh("drops", vs, fs, water(), root)


def disc():   # what the eye sees of a spinning propeller: a dark, thin, streaked disc
    if "disc" in MC: return MC["disc"]
    m = P("disc", (.085, .092, .105), .38, spec=.8); b = bsdf(m); co = N(m, "TexCoord").outputs["Object"]; sp = N(m, "SeparateXYZ"); L(m, co, sp.inputs[0])
    def mt(op, a, b_=0, cl=False):
        n = N(m, "Math", _operation=op); n.use_clamp = cl
        for i, x in enumerate((a, b_)):
            if hasattr(x, "links"): L(m, x, n.inputs[i])
            else: n.inputs[i].default_value = x
        return n.outputs[0]
    th = mt("ARCTAN2", sp.outputs[1], sp.outputs[0]); r = mt("SQRT", mt("ADD", mt("MULTIPLY", sp.outputs[0], sp.outputs[0]), mt("MULTIPLY", sp.outputs[1], sp.outputs[1]))); lobe = mt("POWER", mt("ADD", mt("MULTIPLY", mt("SINE", mt("MULTIPLY", th, 3)), .5), .5), 3.0); body = mt("MULTIPLY", mt("SUBTRACT", 1, mt("POWER", mt("DIVIDE", r, PR), 7)), 1); rim = mt("POWER", mt("DIVIDE", r, PR), 40)
    L(m, mt("ADD", mt("MULTIPLY", body, mt("ADD", .10, mt("MULTIPLY", lobe, .40))), mt("MULTIPLY", rim, .34), True), b.inputs["Alpha"]); return m


def spin_discs(d):   # swap blades for discs; returns the discs so that they can turn
    out = []
    for h, sp in d["props"]:
        for c in h.children:
            if c.name.startswith("blade"): c.hide_render = True
        k = 96; v = [(r * math.cos(2 * pi * j / k), r * math.sin(2 * pi * j / k), .0325 + .010 * (r / PR) ** 2) for r in np.linspace(.013, PR, 8) for j in range(k)]; o = mesh("discs", v, [(a * k + j, a * k + (j + 1) % k, (a + 1) * k + (j + 1) % k, (a + 1) * k + j) for a in range(7) for j in range(k)], disc(), h); o.visible_shadow = False; out.append((o, sp))
    return out
