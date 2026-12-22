"""The ZUREL luxury autonomous GT for "Urban canyon": a sculpted subdivision-surface body (half cage, mirrored),
black floating roof, full-width light blades, 22-inch aero wheels, and its sensor suite built in: roof lidar,
camera pods in place of mirrors, fender cameras, front radar panel and the GPS fin the story is about.

    root, wheels, gps_local = lux_vehicle.build(coll, globals())     # from urban.py

Generic and illustrative: not a real model or product.
"""
import math
from types import SimpleNamespace

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERO = dict(
    yr=-2.52, yf=2.58, W=0.995,
    belt=[(-2.52, 0.97), (-2.36, 1.01), (-1.9, 1.03), (-0.6, 1.01), (0.95, 0.99), (1.6, 0.95), (2.2, 0.87),
          (2.58, 0.79)],
    H=[(-2.52, 0.015), (-2.40, 0.05), (-2.16, 0.30), (-1.30, 0.52), (-0.45, 0.585), (-0.02, 0.565), (0.93, 0.025),
       (2.58, 0.03)],
    zb=[(-2.52, 0.46), (-2.40, 0.28), (-2.05, 0.23), (2.0, 0.21), (2.42, 0.25), (2.58, 0.37)],
    rf=0.56, rr=0.42, pf=3.0, pr=3.4, roof_w=0.68,
    axles=(-1.55, 1.55), wr=0.40, arch=0.445, track=0.86,
)
NR = 16   # points per half cross-section, bottom centre -> roof centre


def _ip(pts, y):
    return float(np.interp(y, [p[0] for p in pts], [p[1] for p in pts]))


def _ss(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def plan_w(P, y):
    if y > P["yf"] - P["rf"]:
        t = min(1.0, (y - (P["yf"] - P["rf"])) / P["rf"])
        return (1 - t ** P["pf"]) ** (1 / P["pf"])
    if y < P["yr"] + P["rr"]:
        t = min(1.0, ((P["yr"] + P["rr"]) - y) / P["rr"])
        return (1 - t ** P["pr"]) ** (1 / P["pr"])
    return 1.0


def section(P, y):
    zb, belt, H = _ip(P["zb"], y), _ip(P["belt"], y), _ip(P["H"], y)
    Wy = P["W"] * plan_w(P, y)
    zm = zb + 0.5 * (belt - zb)
    pts = [(0.0, zb), (0.5 * Wy, zb), (0.88 * Wy, zb + 0.005), (0.965 * Wy, zb + 0.07), (0.985 * Wy, zb + 0.16),
           (Wy, zm), (0.995 * Wy, belt - 0.20), (0.992 * Wy, belt - 0.135), (0.99 * Wy, belt - 0.11),
           (0.975 * Wy, belt - 0.05), (0.955 * Wy, belt - 0.022), (0.93 * Wy, belt)]
    wb = 0.93 * Wy
    wr = min(P["roof_w"] * plan_w(P, y), wb - 0.22)
    g = _ss(0.06, 0.3, H)
    gh = [(wb - 0.035, belt + 0.05), (wr + 0.04, belt + H - 0.10), (wr * 0.6, belt + H - 0.012), (0.0, belt + H)]
    hd = [(wb * 0.8, belt + 0.35 * H + 0.01), (wb * 0.55, belt + 0.7 * H + 0.015), (wb * 0.28, belt + 0.92 * H + 0.018),
          (0.0, belt + H + 0.02)]
    for a, b in zip(hd, gh):
        pts.append((a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g))
    return pts, g


def stations(P):
    ys = []
    nf = [0, 0.22, 0.4, 0.55, 0.68, 0.79, 0.87, 0.93, 0.97, 0.99, 1.0]
    yr0, yf0 = P["yr"] + P["rr"], P["yf"] - P["rf"]
    ys += [yr0 - t * P["rr"] for t in reversed(nf)]
    n = int((yf0 - yr0) / 0.11)
    ys += list(np.linspace(yr0, yf0, n + 1)[1:-1])
    ys += [yf0 + t * P["rf"] for t in nf]
    return ys


def top_z(P, y):
    return _ip(P["belt"], y) + _ip(P["H"], y)


# ------------------------------------------------------------------------------------------- materials
def mr(U, nt, v, a, b):
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    n.clamp = True
    U._in(nt, n.inputs["Value"], v)
    n.inputs["From Min"].default_value = a
    n.inputs["From Max"].default_value = b
    return n.outputs["Result"]


def lux_paint(U, name, base, metal=1.0, rough=0.3, gaps=True):
    """Metallic paint with flake, a glassy clear coat, and shut lines/flush handles cut in by object position."""
    m, nt, out = U.new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    o = tc.outputs["Object"]
    x, y, z = U.sep(nt, o)
    nx, ny, nz = U.sep(nt, tc.outputs["Normal"])
    flake = U.noise(nt, o, 2600.0, 1.0)["Fac"]
    gap = 0.0
    hnd = 0.0
    if gaps:
        ax, ay = U.mth(nt, "ABSOLUTE", x), U.mth(nt, "ABSOLUTE", y)
        side = mr(U, nt, U.mth(nt, "ABSOLUTE", nx), 0.5, 0.7)
        top = mr(U, nt, nz, 0.55, 0.75)
        rear = mr(U, nt, U.mth(nt, "MULTIPLY", ny, -1.0), 0.45, 0.65)

        def line(v, k, w=0.0016):
            return U.mth(nt, "SUBTRACT", 1.0, mr(U, nt, U.mth(nt, "ABSOLUTE", U.mth(nt, "SUBTRACT", v, k)), w, w * 2.2))

        def band(v, a, b):
            return U.mth(nt, "MULTIPLY", mr(U, nt, v, a, a + 0.004), U.mth(nt, "SUBTRACT", 1.0, mr(U, nt, v, b, b + 0.004)))

        doors = U.mth(nt, "MAXIMUM", U.mth(nt, "MAXIMUM", line(y, 0.88), line(y, -0.56)), line(y, -1.84))
        doors = U.mth(nt, "MULTIPLY", doors, band(z, 0.31, 1.0))
        sill = U.mth(nt, "MULTIPLY", line(z, 0.33), band(y, -1.84, 0.88))
        sidecut = U.mth(nt, "MULTIPLY", U.mth(nt, "MAXIMUM", doors, sill), side)
        hood = U.mth(nt, "MAXIMUM", U.mth(nt, "MULTIPLY", line(ax, 0.80), band(y, 0.98, 2.33)),
                     U.mth(nt, "MULTIPLY", U.mth(nt, "MAXIMUM", line(y, 0.98), line(y, 2.33)), band(ax, -0.01, 0.80)))
        hood = U.mth(nt, "MULTIPLY", hood, top)
        tail = U.mth(nt, "MAXIMUM", U.mth(nt, "MULTIPLY", line(z, 0.62), band(ax, -0.01, 0.75)),
                     U.mth(nt, "MULTIPLY", line(ax, 0.75), band(z, 0.62, 1.0)))
        tail = U.mth(nt, "MULTIPLY", tail, rear)
        gap = U.mth(nt, "MAXIMUM", U.mth(nt, "MAXIMUM", sidecut, hood), tail)
        h1 = U.mth(nt, "MULTIPLY", band(y, -0.40, -0.16), band(z, 0.905, 0.922))
        h2 = U.mth(nt, "MULTIPLY", band(y, -1.70, -1.46), band(z, 0.912, 0.929))
        hnd = U.mth(nt, "MULTIPLY", U.mth(nt, "MAXIMUM", h1, h2), side)
    col = U.mixc(nt, gap, base, (0.004, 0.004, 0.005, 1))
    col = U.mixc(nt, hnd, col, (0.75, 0.76, 0.78, 1))
    rgh = U.mth(nt, "MULTIPLY_ADD", flake, 0.12, rough - 0.06)
    nrm = U.bump(nt, U.mth(nt, "SUBTRACT", U.mth(nt, "MULTIPLY", flake, 0.15), gap if gaps else 0.0), 0.6, 0.0015)
    cnm = U.bump(nt, U.mth(nt, "MULTIPLY", gap, -1.0) if gaps else flake, 0.7 if gaps else 0.0, 0.0015)
    p = U.principled(nt, base=col, metal=metal, rough=rgh, coat=U.mth(nt, "SUBTRACT", 1.0, gap) if gaps else 1.0,
                     coat_rough=0.025, normal=nrm)
    nt.links.new(cnm, p.inputs["Coat Normal"])
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def materials(U):
    g = bpy.data.materials.get
    if g("LxPaint"):
        return {k: g(v) for k, v in MATNAMES.items()}
    lux_paint(U, "LxPaint", (0.60, 0.615, 0.64, 1), 1.0, 0.28)
    U.simple("LxGlass", (0.004, 0.0045, 0.006, 1), 0.015, coat=1.0)
    U.simple("LxPiano", (0.003, 0.003, 0.0035, 1), 0.06, coat=1.0)
    U.simple("LxChrome", (0.82, 0.83, 0.85, 1), 0.1, metal=1.0)
    U.emit("LxDrl", (0.92, 0.96, 1.0, 1), 28.0)
    U.emit("LxTail", (1.0, 0.02, 0.012, 1), 30.0)
    U.simple("LxTrim", (0.012, 0.012, 0.013, 1), 0.45, nscale=80.0, nbump=0.15)
    U.simple("LxLiner", (0.008, 0.008, 0.009, 1), 0.85, nscale=50.0, nbump=0.4)
    U.simple("LxAlu", (0.6, 0.61, 0.63, 1), 0.22, metal=1.0, nscale=300.0)
    U.simple("LxTire", (0.016, 0.016, 0.017, 1), 0.7, nscale=140.0, nbump=0.15)
    U.simple("LxGun", (0.035, 0.037, 0.04, 1), 0.3, metal=1.0, coat=0.6)
    U.simple("LxPolish", (0.78, 0.79, 0.8, 1), 0.12, metal=1.0, coat=0.5)
    U.simple("LxDisc", (0.32, 0.32, 0.33, 1), 0.38, metal=1.0, nscale=220.0)
    U.simple("LxAccent", U.ACCENT, 0.25, coat=0.8)
    U.simple("LxLogo", (0.012, 0.013, 0.015, 1), 0.3, metal=0.4, coat=0.8)
    U.emit("LxBadge", (0.86, 0.93, 1.0, 1), 9.0)
    U.emit("LxBlue", (0.25, 0.6, 1.0, 1), 30.0)
    U.simple("LxLens", (0.0, 0.0, 0.0, 1), 0.01, coat=1.0)
    return {k: g(v) for k, v in MATNAMES.items()}


MATNAMES = {"paint": "LxPaint", "glass": "LxGlass", "piano": "LxPiano", "chrome": "LxChrome", "drl": "LxDrl",
            "tail": "LxTail", "trim": "LxTrim", "liner": "LxLiner", "alu": "LxAlu", "tire": "LxTire", "gun": "LxGun",
            "polish": "LxPolish", "disc": "LxDisc", "accent": "LxAccent", "logo": "LxLogo", "badge": "LxBadge",
            "blue": "LxBlue", "lens": "LxLens"}
BODY_MATS = ["paint", "glass", "piano", "chrome", "drl", "tail", "trim", "liner", "alu"]


# ------------------------------------------------------------------------------------------- body
def body(U, P, M, coll, parent, name="Body", paint=None):
    ys = stations(P)
    bm = bmesh.new()
    grid, gs = [], []
    for y in ys:
        pts, g = section(P, y)
        grid.append([bm.verts.new((x, y, z)) for (x, z) in pts])
        gs.append(g)
    for j in range(len(ys) - 1):
        yc = 0.5 * (ys[j] + ys[j + 1])
        g = 0.5 * (gs[j] + gs[j + 1])
        for r in range(NR - 1):
            f = bm.faces.new((grid[j][r], grid[j + 1][r], grid[j + 1][r + 1], grid[j][r + 1]))
            mi = 0
            if r >= 11 and g > 0.5:
                if r == 11:
                    mi = 3 if -2.05 < yc < 0.9 else 0
                elif r == 12:
                    mi = 2 if (-0.62 < yc < -0.5 or yc < -1.98 or yc > 0.62) else 1
                elif r == 13:
                    mi = 2 if -1.98 < yc < -0.05 else 1
                else:
                    mi = 1
            elif r == 7 and yc > P["yf"] - 0.3:
                mi = 4
            elif r == 9 and yc < P["yr"] + 0.26:
                mi = 5
            elif 2 <= r <= 5 and yc > P["yf"] - 0.16:
                mi = 2
            elif r <= 3 and yc < P["yr"] + 0.22:
                mi = 6
            elif r == 3 and -1.1 < yc < 1.1:
                mi = 8
            f.material_index = mi
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.003)
    mats = [M[k] for k in BODY_MATS]
    if paint is not None:
        mats[0] = paint
    o = U.bm_obj(name, bm, mats, coll, parent, smooth=True)
    mi = o.modifiers.new("mirror", "MIRROR")
    mi.use_clip = True
    mi.use_mirror_merge = True
    mi.merge_threshold = 0.004
    ss = o.modifiers.new("subsurf", "SUBSURF")
    ss.levels, ss.render_levels = 1, 2
    # wheel wells: cut with cylinders, the cut faces take the liner
    cb = bmesh.new()
    for sx in (-1, 1):
        for ya in P["axles"]:
            U.cyl(cb, P["arch"], 0.8, (sx * 0.92, ya, P["wr"]), rot=U.roty(math.pi / 2), seg=64, mat=0)
    cut = U.bm_obj(name + "Wells", cb, [M["liner"]], coll, parent)
    cut.hide_render = True
    cut.display_type = "WIRE"
    bo = o.modifiers.new("wells", "BOOLEAN")
    bo.operation = "DIFFERENCE"
    bo.object = cut
    bo.solver = "EXACT"
    try:
        bo.material_mode = "TRANSFER"
    except Exception:
        pass
    bv = o.modifiers.new("lip", "BEVEL")
    bv.width = 0.008
    bv.segments = 2
    bv.limit_method = "ANGLE"
    bv.angle_limit = math.radians(55)
    return o


# ------------------------------------------------------------------------------------------- wheels
def lathe(bm, prof, seg, mat):
    rings = []
    for (x, r) in prof:
        rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg)))
                      for k in range(seg)])
    for i in range(len(rings) - 1):
        for k in range(seg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
            f.material_index = mat
            f.smooth = True


def wheel(U, P, M, coll, root, at, side):
    hub = U.link(bpy.data.objects.new("Wheel", None), coll)
    hub.parent = root
    hub.location = at
    R = P["wr"]
    s = side
    bm = bmesh.new()
    lathe(bm, [(-0.138 * s, 0.29), (-0.146 * s, 0.335), (-0.142 * s, 0.375), (-0.125 * s, R - 0.004),
               (-0.09 * s, R), (0.09 * s, R), (0.125 * s, R - 0.004), (0.142 * s, 0.375), (0.146 * s, 0.335),
               (0.138 * s, 0.29)], 96, 0)
    lathe(bm, [(-0.13 * s, 0.272), (-0.13 * s, 0.29), (0.112 * s, 0.29), (0.137 * s, 0.293), (0.145 * s, 0.283),
               (0.134 * s, 0.27), (0.11 * s, 0.262)], 96, 1)
    # ten twisted aero spokes: polished faces, gunmetal sides
    for k in range(10):
        a = 2 * math.pi * k / 10
        tw = math.radians(7)
        r0, r1 = 0.07, 0.266
        w0, w1 = 0.017, 0.03
        x0, x1 = 0.098 * s, 0.122 * s
        fr = []
        for (rr, ang, xx) in ((r0, a - w0 / r0, x0), (r1, a + tw - w1 / r1, x1), (r1, a + tw + w1 / r1, x1),
                              (r0, a + w0 / r0, x0)):
            fr.append(Vector((xx, rr * math.cos(ang), rr * math.sin(ang))))
        bk = [v - Vector((0.04 * s, 0, 0)) for v in fr]
        vf = [bm.verts.new(v) for v in fr]
        vb = [bm.verts.new(v) for v in bk]
        faces = [(vf[0], vf[1], vf[2], vf[3]), (vb[3], vb[2], vb[1], vb[0])]
        for i in range(4):
            faces.append((vf[i], vb[i], vb[(i + 1) % 4], vf[(i + 1) % 4]))
        for n, fv in enumerate(faces):
            f = bm.faces.new(fv)
            f.material_index = 2 if n == 0 else 1
    U.cyl(bm, 0.075, 0.05, (0.09 * s, 0, 0), rot=U.roty(math.pi / 2), seg=40, mat=1)
    U.cyl(bm, 0.05, 0.012, (0.119 * s, 0, 0), rot=U.roty(math.pi / 2), seg=40, mat=2)
    U.cyl(bm, 0.056, 0.006, (0.116 * s, 0, 0), rot=U.roty(math.pi / 2), seg=40, mat=4)
    U.cyl(bm, 0.215, 0.028, (-0.01 * s, 0, 0), rot=U.roty(math.pi / 2), seg=64, mat=3)
    U.cyl(bm, 0.1, 0.05, (-0.03 * s, 0, 0), rot=U.roty(math.pi / 2), seg=32, mat=1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    U.bm_obj("Rim", bm, [M["tire"], M["gun"], M["polish"], M["disc"], M["accent"]], coll, hub)
    # caliper (does not spin)
    cb = bmesh.new()
    U.box(cb, (0.07, 0.2, 0.13), (0.035 * s, -0.11, 0.15), rot=U.rotx(0.6), mat=0)
    cal = U.bm_obj("Caliper", cb, [M["accent"]], coll, root)
    cal.location = Vector(at)
    mb = cal.modifiers.new("bev", "BEVEL")
    mb.width, mb.segments = 0.015, 3
    return hub


# ------------------------------------------------------------------------------------------- branding
def flat_decal(U, name, polys, to3d, mat, coll, parent, target, off=0.0012):
    bm = bmesh.new()
    for poly in polys:
        vs = [bm.verts.new(to3d(x, y)) for (x, y) in poly]
        for i in range(len(vs)):
            bm.edges.new((vs[i], vs[(i + 1) % len(vs)]))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
    o = U.bm_obj(name, bm, [mat], coll, parent)
    sw = o.modifiers.new("wrap", "SHRINKWRAP")
    sw.target = target
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.wrap_mode = "OUTSIDE_SURFACE"
    sw.offset = off
    return o


def logo_polys(U):
    paths = U.svg_paths(U.LOGO_SVG)
    return paths


def bounds(polys):
    pts = [p for poly in polys for p in poly]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)


# ------------------------------------------------------------------------------------------- build
def build(coll, G, P=HERO):
    U = SimpleNamespace(**G)
    M = materials(U)
    root = U.link(bpy.data.objects.new("Vehicle", None), coll)
    bod = body(U, P, M, coll, root)
    # underbody shadow catcher plate (keeps the floor dark between the wheels)
    ub = bmesh.new()
    U.box(ub, (1.7, 4.4, 0.02), (0, 0.03, 0.24), mat=0)
    U.bm_obj("Under", ub, [M["liner"]], coll, root)
    # --- sensors
    bm = bmesh.new()
    zt = top_z(P, -0.08)
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0,
                              matrix=Matrix.Translation((0, -0.1, zt - 0.012)) @ Matrix.Diagonal((0.24, 0.13, 0.06, 1)))
    for f in bm.faces:
        f.smooth = True
    lid = U.bm_obj("Lidar", bm, [M["paint"]], coll, root, smooth=True)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=16, radius=1.0,
                              matrix=Matrix.Translation((0, -0.035, zt + 0.004)) @ Matrix.Diagonal((0.19, 0.07, 0.035, 1)))
    U.bm_obj("LidarWindow", bm, [M["glass"]], coll, root, smooth=True)
    bm = bmesh.new()
    U.box(bm, (0.26, 0.004, 0.005), (0, 0.032, zt + 0.0), mat=0)
    U.bm_obj("LidarLine", bm, [M["blue"]], coll, root)
    # camera pods in place of mirrors
    for sx in (-1, 1):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0,
                                  matrix=Matrix.Translation((sx * 1.075, 0.70, 1.07)) @ Matrix.Diagonal((0.055, 0.14, 0.048, 1)))
        for f in bm.faces:
            f.smooth = True
        U.bm_obj("Pod", bm, [M["paint"]], coll, root, smooth=True)
        bm = bmesh.new()
        U.box(bm, (0.12, 0.05, 0.02), (sx * 1.0, 0.72, 1.035), rot=U.roty(sx * 0.25), mat=0)
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.017,
                                  matrix=Matrix.Translation((sx * 1.075, 0.575, 1.07)))
        for f in bm.faces[-1:]:
            pass
        o = U.bm_obj("PodStalk", bm, [M["piano"]], coll, root)
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.0175,
                                  matrix=Matrix.Translation((sx * 1.076, 0.572, 1.07)))
        U.bm_obj("PodLens", bm, [M["lens"]], coll, root, smooth=True)
        bm = bmesh.new()
        U.box(bm, (0.004, 0.09, 0.006), (sx * 1.129, 0.72, 1.07), mat=0)
        U.bm_obj("PodLed", bm, [M["blue"]], coll, root)
        # fender cameras and corner radar
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0,
                                  matrix=Matrix.Translation((sx * 0.985, 1.30, 0.86)) @ Matrix.Diagonal((0.012, 0.035, 0.016, 1)))
        U.bm_obj("FenderCam", bm, [M["lens"]], coll, root, smooth=True)
    # GPS fin on the rear of the roof: the receiver the story is about
    yfin = -1.62
    zf = top_z(P, yfin) - 0.012
    prof = [(0.12, 0.0), (0.06, 0.028), (-0.02, 0.062), (-0.085, 0.072), (-0.11, 0.055), (-0.125, 0.0)]
    bm = bmesh.new()
    vs = [bm.verts.new((-0.032, yfin + yy, zf + zz)) for (yy, zz) in prof]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0.064, 0, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    fin = U.bm_obj("GPSFin", bm, [M["paint"]], coll, root, smooth=True)
    fs = fin.modifiers.new("ss", "SUBSURF")
    fs.levels = fs.render_levels = 2
    # a thin ZUREL-blue light line along the fin's spine, so the receiver reads on camera
    led = U.emit("FinLed", (0.17, 0.47, 1.0, 1.0), 30.0)
    bl = bmesh.new()
    spine = [(0.075, 0.022), (0.03, 0.043), (-0.02, 0.064), (-0.07, 0.074), (-0.095, 0.068)]
    for (y0, z0), (y1, z1) in zip(spine[:-1], spine[1:]):
        a_, b_ = Vector((0, yfin + y0, zf + z0 + 0.002)), Vector((0, yfin + y1, zf + z1 + 0.002))
        d = b_ - a_
        U.cyl(bl, 0.0045, d.length, (a_ + b_) / 2, d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4(), seg=8)
    U.bm_obj("GPSFinLed", bl, [led], coll, root)
    gps_local = Vector((0.0, yfin - 0.03, zf + 0.06))
    # headlight beams
    for sx in (-1, 1):
        lt = bpy.data.lights.new("Headlight", "SPOT")
        lt.energy = 420.0
        lt.spot_size = math.radians(55)
        lt.spot_blend = 0.6
        lt.shadow_soft_size = 0.05
        lt.color = (0.95, 0.97, 1.0)
        lo = U.link(bpy.data.objects.new("Headlight", lt), coll)
        lo.parent = root
        lo.location = (sx * 0.72, P["yf"] - 0.12, 0.68)
        lo.rotation_euler = (math.radians(84), 0, 0)
    # --- branding: ZUREL logo from the brand SVG
    paths = logo_polys(U)
    allp = [poly for ps in paths for poly in ps]
    cx, cy, w, h = bounds(allp)
    s = 0.95 / w
    for side in (1, -1):
        def door(x, y, side=side):
            return (side * 1.2, side * (x - cx) * s + 0.16, 0.62 - (y - cy) * s)
        flat_decal(U, "LogoDoor", allp, door, M["logo"], coll, root, bod)
    mark, word = paths[0], paths[1]
    mx, my, mw, mh = bounds(mark)
    ms = 0.15 / mw
    flat_decal(U, "BadgeFront", mark, lambda x, y: (-(x - mx) * ms, P["yf"] + 0.2, 0.47 - (y - my) * ms),
               M["badge"], coll, root, bod, 0.0018)
    wx, wy, ww, wh = bounds(word)
    ws = 0.5 / ww
    flat_decal(U, "BadgeRear", word, lambda x, y: ((x - wx) * ws, P["yr"] - 0.2, 0.84 - (y - wy) * ws),
               M["badge"], coll, root, bod, 0.0018)
    # ZUREL-blue pinstripe along the sill
    stripe = [[(-1.05, 0.0), (1.05, 0.0), (1.05, 0.012), (-1.05, 0.012)]]
    for side in (1, -1):
        flat_decal(U, "Stripe", stripe, lambda x, y, side=side: (side * 1.2, x, 0.425 + y), M["accent"], coll, root,
                   bod, 0.0012)
    # --- wheels
    wheels = []
    for sx in (-1, 1):
        for ya in P["axles"]:
            wheels.append(wheel(U, P, M, coll, root, (sx * P["track"], ya, P["wr"]), sx))
    return root, wheels, gps_local


# ------------------------------------------------------------------------------------------- background traffic
def _shift(pts, dz):
    return [(y, z + dz) for (y, z) in pts]


VARIANTS = {
    "sedan": dict(HERO, yr=-2.4, yf=2.45, W=0.93, belt=_shift(HERO["belt"], -0.12),
                  H=[(-2.4, 0.02), (-2.2, 0.05), (-1.75, 0.07), (-1.5, 0.36), (-0.6, 0.47), (0.2, 0.45), (1.0, 0.02),
                     (2.45, 0.03)], rf=0.5, rr=0.45, axles=(-1.42, 1.45), wr=0.34, arch=0.38, track=0.8, roof_w=0.62),
    "suv": dict(HERO, yr=-2.45, yf=2.45, W=0.98, belt=_shift(HERO["belt"], 0.12), zb=_shift(HERO["zb"], 0.06),
                H=[(-2.45, 0.03), (-2.38, 0.5), (-2.1, 0.6), (-0.4, 0.63), (0.3, 0.6), (1.05, 0.03), (2.45, 0.04)],
                pf=5.0, pr=6.0, rf=0.42, rr=0.3, axles=(-1.45, 1.45), wr=0.38, arch=0.42, track=0.84, roof_w=0.74),
    "hatch": dict(HERO, yr=-2.0, yf=2.1, W=0.89, belt=_shift(HERO["belt"], -0.08),
                  H=[(-2.0, 0.02), (-1.95, 0.4), (-1.7, 0.5), (-0.4, 0.53), (0.3, 0.5), (0.95, 0.03), (2.1, 0.03)],
                  pr=5.0, rr=0.3, rf=0.45, axles=(-1.3, 1.3), wr=0.33, arch=0.37, track=0.78, roof_w=0.62),
}
PALETTE = [(0.02, 0.02, 0.022), (0.6, 0.6, 0.62), (0.85, 0.85, 0.86), (0.05, 0.1, 0.22), (0.35, 0.03, 0.03),
           (0.2, 0.2, 0.21), (0.01, 0.01, 0.012), (0.5, 0.46, 0.4), (0.7, 0.72, 0.75), (0.08, 0.13, 0.1)]


def traffic_paint(U):
    m, nt, out = U.new_mat("TrafficPaint")
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    els = cr.color_ramp.elements
    els[0].position, els[1].position = 0.0, 1.0 / len(PALETTE)
    for i in range(2, len(PALETTE)):
        els.new(i / len(PALETTE))
    for e, c in zip(sorted(els, key=lambda e: e.position), PALETTE):
        e.color = (*c, 1.0)
    nt.links.new(oi.outputs["Random"], cr.inputs["Fac"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    fl = U.noise(nt, tc.outputs["Object"], 2000.0, 1.0)["Fac"]
    p = U.principled(nt, base=cr.outputs["Color"], metal=0.85, rough=U.mth(nt, "MULTIPLY_ADD", fl, 0.1, 0.25), coat=1.0,
                     coat_rough=0.04)
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def traffic_models(G):
    """One collection per body style, for instancing; colours vary per instance."""
    U = SimpleNamespace(**G)
    M = dict(materials(U))
    M["accent"] = M["gun"]
    paint = traffic_paint(U)
    out = []
    for name, P in VARIANTS.items():
        c = bpy.data.collections.new("Car_" + name)
        root = bpy.data.objects.new("CarRoot_" + name, None)
        c.objects.link(root)
        body(U, P, M, c, root, name="TBody_" + name, paint=paint)
        for sx in (-1, 1):
            for ya in P["axles"]:
                wheel(U, P, M, c, root, (sx * P["track"], ya, P["wr"]), sx)
        out.append(c)
    return out
