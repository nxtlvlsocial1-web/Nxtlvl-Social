"""The Option School, both reels: every 3D shot, rendered with EEVEE at 30 fps, timed to the voice.

blender -b --factory-startup -P blender/tos.py -- --reel 1 --mode stills --times 1.2,8 --out stills/r1
blender -b --factory-startup -P blender/tos.py -- --reel 1 --mode render --out plates/r1 [--shots candles,pit]
blender -b --factory-startup -P blender/tos.py -- --reel 1 --mode tracks --out build/tracks_r1.json

Reel 1: candles, floor, paths, pit, payoff1, notebook. Reel 2: block, payoff2, small, knob.
render skips frames that already exist, so it resumes after a stop. tracks projects the label anchors to pixels.

Reel 2's graph is drawn to scale from the figures on his screen (22650 iron butterfly, 8 lots, 520 qty):
max loss 83,720 at the start, then about 38,000 up / 90,792 down, then 46,332 on both sides.
Reel 1's tent is a simplified shape and is labelled "not to scale" on screen.
"""
import argparse
import json
import math
import os
import random
import sys
import time

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Euler, Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--reel", type=int, default=1)
ap.add_argument("--mode", default="stills")
ap.add_argument("--times", default="1")
ap.add_argument("--shots", default="")
ap.add_argument("--out", default="stills/r1")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--part", default="0/1")          # i/n: render every n-th frame starting at i
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "assets", "fonts")
FPS = 30
SHOTS = {1: [("candles", 0, 4.90), ("floor", 4.90, 11.26), ("paths", 11.26, 17.26), ("pit", 17.26, 20.10),
             ("payoff1", 20.10, 36.04), ("notebook", 42.52, 49.60)],
         2: [("block", 0, 7.80), ("payoff2", 7.80, 44.82), ("small", 44.82, 47.04), ("knob", 47.04, 55.00)]}

RED, GREEN, GOLD = (1.0, 0.035, 0.05), (0.04, 0.9, 0.28), (1.0, 0.62, 0.04)
BLUE, CYAN = (0.05, 0.28, 1.0), (0.10, 0.62, 1.0)
NIGHT, DANGER, CALM = (0.0025, 0.014, 0.062), (0.050, 0.004, 0.012), (0.004, 0.026, 0.10)


# ------------------------------------------------------------------ maths
def cl(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def ez(t, s, e):                                   # smooth start and stop
    u = cl((t - s) / (e - s)) if e > s else float(t >= s)
    return u * u * u * (u * (6 * u - 15) + 10)


def out(t, s, e):                                  # fast start, soft stop
    u = cl((t - s) / (e - s))
    return 1 - (1 - u) ** 4


def inn(t, s, e):                                  # accelerating, for falls
    u = cl((t - s) / (e - s))
    return u * u


def mix(p, q, u):
    return p + (q - p) * u


def mix3(p, q, u):
    return tuple(p[i] + (q[i] - p[i]) * u for i in range(3))


def track(t, keys):                                # value keys [(t, v)], eased between
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return mix(v0, v1, ez(t, t0, t1))
    return keys[-1][1]


def shake(t, hits):
    x = z = 0.0
    for h, amp in hits:
        d = t - h
        if 0 <= d < 0.7:
            k = amp * math.exp(-d * 7)
            x += k * math.sin(d * 61)
            z += k * math.cos(d * 73)
    return x, z


def cam_path(t, segs):
    """segs: list of continuous camera moves [(t, loc, target, lens), ...]; a new list is a cut. Catmull-Rom inside."""
    sg = segs[0]
    for s in segs:
        if t >= s[0][0] - 1e-6:
            sg = s
    T = [k[0] for k in sg]
    P = np.array([[*k[1], *k[2], k[3]] for k in sg], float)
    if len(sg) == 1:
        return P[0]
    i = max(0, min(len(T) - 2, sum(1 for q in T if q <= t) - 1))
    h = T[i + 1] - T[i]
    u = cl((t - T[i]) / h)

    def tan(j):
        if j == 0:
            return (P[1] - P[0]) / (T[1] - T[0])
        if j == len(T) - 1:
            return (P[-1] - P[-2]) / (T[-1] - T[-2]) * .5
        return (P[j + 1] - P[j - 1]) / (T[j + 1] - T[j - 1])
    u2, u3 = u * u, u * u * u
    return (2 * u3 - 3 * u2 + 1) * P[i] + (u3 - 2 * u2 + u) * h * tan(i) + (3 * u2 - 2 * u3) * P[i + 1] + (u3 - u2) * h * tan(i + 1)


# ------------------------------------------------------------------ scene pieces
class S:
    pass


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mat(name, col, emit=0.0, rough=0.3, metal=0.0, alpha=1.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Alpha"].default_value = alpha
    p.inputs["Specular IOR Level"].default_value = spec
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Emission Color"].default_value = (*col, 1)
    p.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    m["bsdf"] = p.name
    return m


def setm(m, emit=None, col=None, alpha=None, ecol=None):
    p = m.node_tree.nodes["Principled BSDF"]
    if emit is not None:
        p.inputs["Emission Strength"].default_value = emit
    if col is not None:
        p.inputs["Base Color"].default_value = (*col, 1)
        p.inputs["Emission Color"].default_value = (*col, 1)
    if ecol is not None:
        p.inputs["Emission Color"].default_value = (*ecol, 1)
    if alpha is not None:
        p.inputs["Alpha"].default_value = alpha


def mesh(name, v, f, m, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, q)) for q in v], [], f)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if m:
        me.materials.append(m)
    return link(bpy.data.objects.new(name, me))


BOXF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def boxv(x, y, z0, z1, w, d):
    return [(x - w / 2, y - d / 2, z0), (x + w / 2, y - d / 2, z0), (x + w / 2, y + d / 2, z0), (x - w / 2, y + d / 2, z0),
            (x - w / 2, y - d / 2, z1), (x + w / 2, y - d / 2, z1), (x + w / 2, y + d / 2, z1), (x - w / 2, y + d / 2, z1)]


def box(name, x, y, z0, z1, w, d, m, bevel=0.03):
    o = mesh(name, boxv(x, y, z0, z1, w, d), BOXF, m)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "NONE"
        b.harden_normals = False
    return o


def setv(o, v):
    o.data.vertices.foreach_set("co", np.asarray(v, dtype=np.float32).ravel())
    o.data.update()


class Tube:
    """A round line through N points lying in the xz plane (or on the floor), whose points can change every frame."""
    M = 8

    def __init__(self, name, pts, r, m, nrm=(0, 1, 0)):
        self.n, self.r, self.nrm = len(pts), r, np.array(nrm, float)
        f = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(self.n - 1) for j in range(8)]
        f += [tuple(range(7, -1, -1)), tuple((self.n - 1) * 8 + j for j in range(8))]
        self.o = mesh(name, self.verts(pts), f, m, True)

    def verts(self, pts):
        p = np.asarray(pts, float)
        d = np.gradient(p, axis=0)
        ln = np.linalg.norm(d, axis=1, keepdims=True)
        d = np.where(ln > 1e-9, d / np.maximum(ln, 1e-9), np.array([[1.0, 0, 0]]))
        n1 = np.broadcast_to(self.nrm, p.shape)
        n2 = np.cross(d, n1)
        n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9)
        an = np.arange(8) * math.pi / 4
        return (p[:, None, :] + self.r * (np.cos(an)[None, :, None] * n1[:, None, :] + np.sin(an)[None, :, None] * n2[:, None, :])).reshape(-1, 3)

    def set(self, pts):
        setv(self.o, self.verts(pts))


def ball(name, r, m, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def ring(name, r, th, m, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=th, major_segments=96, minor_segments=10, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def text(body, size, m, loc, rot=(math.pi / 2, 0, 0), extrude=0.02, font="tos-condensed-800.ttf", align="CENTER", bevel=0.0):
    c = bpy.data.curves.new("text", "FONT")
    c.body, c.size, c.extrude, c.bevel_depth = body, size, extrude, bevel
    c.font = bpy.data.fonts.load(os.path.join(FONTS, font), check_existing=True)
    c.align_x, c.align_y = align, "CENTER"
    c.materials.append(m)
    o = link(bpy.data.objects.new("text", c))
    o.location, o.rotation_euler = loc, rot
    return o


def area(loc, target, size, power, col, spec=0.0):
    L = bpy.data.lights.new("area", "AREA")
    L.shape, L.size, L.energy, L.color, L.specular_factor = "DISK", size, power, col, spec
    o = link(bpy.data.objects.new("area", L))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def nd(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def lines_mask(nt, step, width, offset=0.0):
    """1 on thin lines every `step` in object x and y."""
    tc, sep = nd(nt, "ShaderNodeTexCoord"), nd(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    res = []
    for ax, st in ((0, step[0]), (1, step[1])):
        pp, lt = nd(nt, "ShaderNodeMath", operation="PINGPONG"), nd(nt, "ShaderNodeMath", operation="LESS_THAN")
        ad = nd(nt, "ShaderNodeMath", operation="ADD")
        ad.inputs[1].default_value = offset
        nt.links.new(sep.outputs[ax], ad.inputs[0])
        nt.links.new(ad.outputs[0], pp.inputs[0])
        pp.inputs[1].default_value = st / 2
        nt.links.new(pp.outputs[0], lt.inputs[0])
        lt.inputs[1].default_value = width
        res.append(lt)
    mx = nd(nt, "ShaderNodeMath", operation="MAXIMUM")
    nt.links.new(res[0].outputs[0], mx.inputs[0])
    nt.links.new(res[1].outputs[0], mx.inputs[1])
    return mx.outputs[0]


def grid_floor(z=-1.25, col=(0.03, 0.10, 0.32), emit=0.7, rough=0.16):
    m = mat("Floor", (0.004, 0.008, 0.022), 0, rough)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    mk = lines_mask(nt, (1, 1), 0.0062)
    mu = nd(nt, "ShaderNodeMath", operation="MULTIPLY")
    mu.inputs[1].default_value = emit
    nt.links.new(mk, mu.inputs[0])
    nt.links.new(mu.outputs[0], p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value = (*col, 1)
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, z))
    o = bpy.context.object
    o.data.materials.append(m)
    s = S()
    s.o, s.p, s.mu = o, p, mu
    return s


def backdrop(z=2, y=24):
    m = bpy.data.materials.new("Glow")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    tc, vm, rmp = nd(nt, "ShaderNodeTexCoord"), nd(nt, "ShaderNodeVectorMath", operation="DISTANCE"), nd(nt, "ShaderNodeValToRGB")
    em, mo = nd(nt, "ShaderNodeEmission"), nd(nt, "ShaderNodeOutputMaterial")
    vm.inputs[1].default_value = (0.5, 0.42, 0.0)
    q = rmp.color_ramp
    q.interpolation = "EASE"
    q.elements[0].position, q.elements[0].color = 0.0, (*NIGHT, 1)
    q.elements[1].position, q.elements[1].color = 0.27, (0.0006, 0.0014, 0.005, 1)
    nt.links.new(tc.outputs["UV"], vm.inputs[0])
    nt.links.new(vm.outputs["Value"], rmp.inputs[0])
    nt.links.new(rmp.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], mo.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=70, location=(0, y, z), rotation=(math.pi / 2, 0, 0))
    o = bpy.context.object
    o.data.materials.append(m)
    s = S()
    s.o, s.el = o, q.elements[0]
    s.set = lambda c: setattr(s.el, "color", (*c, 1))
    return s


def dust(n=70, seed=3, box3=((-6, 6), (-5, 8), (-1, 6)), col=(0.35, 0.6, 1.0), r=0.011, emit=3.0):
    rnd = random.Random(seed)
    m = mat("Dust", col, emit)
    base = [(rnd.uniform(*box3[0]), rnd.uniform(*box3[1]), rnd.uniform(*box3[2]), rnd.uniform(0, 6.28), rnd.uniform(.5, 1.6)) for _ in range(n)]
    v, f = [], []
    for i, (x, y, z, ph, k) in enumerate(base):
        s = r * k
        v += [(x + s, y, z), (x - s, y, z), (x, y + s, z), (x, y - s, z), (x, y, z + s), (x, y, z - s)]
        b = 6 * i
        f += [(b, b + 2, b + 4), (b + 2, b + 1, b + 4), (b + 1, b + 3, b + 4), (b + 3, b, b + 4),
              (b + 2, b, b + 5), (b + 1, b + 2, b + 5), (b + 3, b + 1, b + 5), (b, b + 3, b + 5)]
    o = mesh("dust", v, f, m)
    o.visible_shadow = False

    def up(t):
        o.location = (0.12 * math.sin(t * .4), 0.1 * math.sin(t * .31), 0.05 * t % 1.0)
    return up


class Chips:
    """Little cubes thrown by hits: gravity, and they rest on the floor."""

    def __init__(self, n, m, origin, t0, floor, seed=1, speed=3.2, size=(.03, .10), spread=1.0, cone=1.0):
        rnd = random.Random(seed)
        self.t0, self.floor, self.it = t0, floor, []
        for i in range(n):
            s = rnd.uniform(*size)
            an = rnd.uniform(0, 6.283)
            v = rnd.uniform(.35, 1) * speed
            o = mesh(f"chip{seed}_{i}", boxv(0, 0, -s / 2, s / 2, s, s * rnd.uniform(.5, 1)), BOXF, m)
            self.it.append((o, Vector(origin) + Vector((math.cos(an) * spread * rnd.uniform(.4, 1), math.sin(an) * .6 * spread * rnd.uniform(.4, 1), 0)),
                            Vector((math.cos(an) * v * .7 * cone, math.sin(an) * v * .6 * cone, v * rnd.uniform(.5, 1.1))),
                            Vector((rnd.uniform(-9, 9), rnd.uniform(-9, 9), rnd.uniform(-9, 9))), s))

    def set(self, t):
        d = t - self.t0
        for o, p, v, w, s in self.it:
            o.hide_render = d < 0
            if d < 0:
                continue
            z0 = p.z
            disc = v.z ** 2 + 2 * 9 * (z0 - self.floor - s / 2)
            tl = (v.z + math.sqrt(max(disc, 0))) / 9
            u = min(d, tl)
            o.location = (p.x + v.x * u, p.y + v.y * u, z0 + v.z * u - 4.5 * u * u)
            o.rotation_euler = Euler(w * u)


# ------------------------------------------------------------------ the payoff graph
X0, X1, Y1 = -4.0, 4.0, 5.2
NX, NY = 200, 72
XS = np.linspace(X0, X1, NX + 1)
YS = Y1 * np.linspace(0, 1, NY + 1) ** 1.5
_erf = np.vectorize(math.erf)
_SG = 1.45 * np.sqrt(YS / Y1)[:, None]
_SG[0, 0] = 1e-5


def kernel(k):
    d = (XS[None, :] - k) / _SG
    c = (XS[None, :] - k) * .5 * (1 + _erf(d / math.sqrt(2))) + _SG * np.exp(-np.clip(d * d / 2, 0, 700)) / math.sqrt(2 * math.pi)
    c[0] = np.maximum(XS - k, 0)
    return c


def shape(p):
    """p = (left loss, right loss, peak, centre): a capped tent. Slopes are 1 where the wings allow it."""
    ll, rl, pk, c = p[:4]
    sl, sr = p[4], p[5]
    kl, kr = c - (pk + ll) / sl, c + (pk + rl) / sr
    return -ll + sl * kernel(kl) - (sl + sr) * kernel(c) + sr * kernel(kr)


class Payoff:
    def __init__(self):
        nv = NX + 1
        v = [(x, y, 0) for y in YS for x in XS]
        f = [(j * nv + i, j * nv + i + 1, (j + 1) * nv + i + 1, (j + 1) * nv + i) for j in range(NY) for i in range(NX)]
        self.surf = mesh("surface", v, f, self.mat("Surface", .24, .60, 1.7), True)
        fv = [(x, 0, z) for x in XS for z in (0, 0)]
        self.face = mesh("face", fv, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(NX)], self.mat("Face", .5, .42))
        self.edge = Tube("edge", [(x, 0, 0) for x in XS], 0.036, self.mat("Edge", 7.0, 1.0))
        for o in (self.surf, self.face, self.edge.o):
            o.data.attributes.new("hl", "FLOAT", "POINT")
        self.co = np.zeros((NY + 1, nv, 3), np.float32)
        self.co[..., 0], self.co[..., 1] = XS[None, :], YS[:, None]
        w = mat("White", (0.85, 0.92, 1.0), 3.0)
        n = 46
        v, f = [], []
        for i in range(n):
            x = X0 + (X1 - X0) * i / n
            L = (X1 - X0) / n * .55
            v += boxv(x + L / 2, -.03, -.011, .011, L, .022)
            f += [tuple(q + 8 * i for q in fc) for fc in BOXF]
        self.be = mesh("breakeven", v, f, w)
        self.white = w

    @staticmethod
    def mat(name, strength, alpha, grid=0.0):
        m = mat(name, (1, 1, 1), strength, .22, alpha=alpha)
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        g, sep, mr, cr = nd(nt, "ShaderNodeNewGeometry"), nd(nt, "ShaderNodeSeparateXYZ"), nd(nt, "ShaderNodeMapRange"), nd(nt, "ShaderNodeValToRGB")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -0.8, 2.3
        e = cr.color_ramp.elements
        e[0].position, e[0].color = 0.0, (1.0, 0.035, 0.05, 1)
        e[1].position, e[1].color = 1.0, (0.75, 1.0, 0.35, 1)
        for pos, c in ((0.245, (0.95, 0.05, 0.05, 1)), (0.272, (0.02, 0.55, 0.2, 1)), (0.7, (0.05, 0.95, 0.3, 1))):
            e.new(pos).color = c
        nt.links.new(g.outputs["Position"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], cr.inputs[0])
        nt.links.new(cr.outputs[0], p.inputs["Base Color"])
        nt.links.new(cr.outputs[0], p.inputs["Emission Color"])
        at = nd(nt, "ShaderNodeAttribute", attribute_name="hl")
        mu = nd(nt, "ShaderNodeMath", operation="MULTIPLY")
        nt.links.new(at.outputs["Fac"], mu.inputs[0])
        mu.inputs[1].default_value = strength
        if grid:
            mk = lines_mask(nt, (0.2, 0.2), 0.0062)
            for lo, hi, sock in ((strength, grid, mu.inputs[1]), (alpha, 1.0, p.inputs["Alpha"])):
                q = nd(nt, "ShaderNodeMapRange")
                q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = lo, hi
                nt.links.new(mk, q.inputs["Value"])
                nt.links.new(q.outputs[0], sock)
        nt.links.new(mu.outputs[0], p.inputs["Emission Strength"])
        return m

    def set(self, p, rise=1.0, hl=None):
        h = shape(p) * rise
        self.h = h
        self.p = p
        self.co[..., 2] = h
        setv(self.surf, self.co)
        z = h[0]
        fc = np.zeros((NX + 1, 2, 3), np.float32)
        fc[..., 0] = XS[:, None]
        fc[:, 1, 2] = z
        setv(self.face, fc)
        self.edge.set(np.stack([XS, np.zeros(NX + 1), z + .01], 1))
        hx = np.ones(NX + 1) if hl is None else hl(XS)
        self.surf.data.attributes["hl"].data.foreach_set("value", np.broadcast_to(hx, (NY + 1, NX + 1)).astype(np.float32).ravel())
        self.face.data.attributes["hl"].data.foreach_set("value", np.repeat(hx, 2).astype(np.float32))
        self.edge.o.data.attributes["hl"].data.foreach_set("value", np.repeat(np.maximum(hx, .35), 8).astype(np.float32))

    def z(self, x):
        return float(np.interp(x, XS, self.h[0]))

    def bes(self):
        ll, rl, pk, c, sl, sr = self.p
        return c - pk / sl, c + pk / sr


def zones(bl, br, w):
    """Emission multipliers for the left, middle and right zones, with soft borders."""
    def f(x):
        s1, s2 = 1 / (1 + np.exp(-(x - bl) * 14)), 1 / (1 + np.exp(-(x - br) * 14))
        return w[0] * (1 - s1) + w[1] * s1 * (1 - s2) + w[2] * s2
    return f


class Marker:
    def __init__(self, floor=-1.25):
        self.m = mat("Gold", GOLD, 5.0)
        self.b = ball("marker", .15, self.m)
        self.r = Tube("mrod", [(0, 0, floor), (0, 0, 0)], .013, self.m)
        self.f = floor

    def set(self, x, z, show=True):
        self.b.location = (x, -.03, z + .13)
        self.b.rotation_euler = (0, x / .15, 0)
        self.r.set([(x, -.03, self.f), (x, -.03, z + .05)])
        self.b.hide_render = self.r.o.hide_render = not show


def std_lights():
    area((-6, 9, 6), (0, 2, .5), 6, 900, (0.25, 0.45, 1.0))
    area((6, 9, 5), (0, 2, .5), 6, 700, (0.1, 0.8, 0.7))
    area((0, -7, 8), (0, 2, .5), 5, 260, (1.0, 0.95, 0.9))


def smooth_noise(t, seed=0.0):
    return .5 * math.sin(t * 1.7 + seed) + .3 * math.sin(t * 2.9 + seed * 2.1) + .2 * math.sin(t * 4.3 + seed * .7)


# ------------------------------------------------------------------ REEL 1
def candles():
    """Price falls candle by candle; at 'are we worried' everything stops in the air and the light turns calm."""
    fl, bd = grid_floor(-1.6), backdrop()
    std_lights()
    key = area((-4, -7, 7), (1, 0, 1), 2.5, 1100, (1, .75, .7), .06)
    area((6, 3, 3), (1, 0, 1), 3, 900, (.35, .5, 1), .0)
    lv = [2.75, 3.0, 2.85, 3.15, 2.95, 2.45, 2.55, 1.75, 1.0, 1.15, 0.25, -0.6]
    mr, mg = mat("CRed", (0.80, 0.012, 0.022), .55, .20, coat=.8), mat("CGreen", (0.015, 0.50, 0.14), .40, .20, coat=.8)
    N, C = len(lv) - 1, []
    for i in range(N):
        o, c = lv[i], lv[i + 1]
        m = mg if c > o else mr
        C.append((box(f"c{i}", 0, 0, 0, 1, .45, .45, m, .04), box(f"w{i}", 0, 0, 0, 1, .045, .045, m, 0), -3.0 + i * .6, o, c))
    chips = mat("Chips", (1, .05, .05), 2.2)
    rnd = random.Random(5)
    bits = [(mesh(f"bit{i}", boxv(0, 0, -s / 2, s / 2, s, s * .7), BOXF, chips), rnd.uniform(-4, 4.4), rnd.uniform(-3, 3.5), rnd.uniform(0, 9),
             rnd.uniform(1.6, 4.2), rnd.uniform(-5, 5)) for i, s in enumerate(rnd.uniform(.025, .085) for _ in range(130))]
    dm = mat("Dash", (0.9, 0.95, 1), 2.4)
    hi, lo = [], []
    for z in (3.15, -.6):
        for k in range(22):
            q = mesh("dash", boxv(-3.3 + k * .33, .0, z - .011, z + .011, .19, .022), BOXF, dm)
            (hi if z > 1 else lo).append((q, k))
    arr = Tube("arrow", [(3.62, 0, 3.1), (3.62, 0, 3.0)], .02, dm)
    segs = [[(0, (-1.3, -4.7, 2.2), (.25, 0, 2.55), 40), (.8, (1.7, -4.9, 1.3), (1.0, 0, 2.0), 40), (1.6, (3.9, -5.3, .1), (1.9, 0, .95), 40),
             (2.3, (5.0, -6.8, 0), (1.8, 0, .95), 40), (3.3, (3.8, -9.6, 1.2), (.35, 0, 1.75), 42), (4.9, (2.2, -10.2, 2.2), (.35, 0, 1.75), 42)]]

    def up(t):
        ft = min(t, 3.06) + max(t - 3.06, 0) * .04                    # time stops
        for i, (b, w, x, o, c) in enumerate(C):
            s = (i - 6.6) * .46
            u = 1.0 if i < 6 else (out(ft, s, s + .42) if i < N else 0)
            e = mix(o, c, u)
            if u <= 0:
                e = o
            top, bot = max(o, e), min(o, e)
            setv(b, boxv(x, 0, bot, max(top, bot + .004), .45, .45))
            setv(w, boxv(x, 0, bot - .16 * u, top + .14 * u, .045, .045))
            b.hide_render = w.hide_render = u <= 0
        for o, x, y, z, v, w in bits:
            zz = (z - v * ft) % 9.0 - 1.6
            o.location, o.rotation_euler = (x, y, zz), (w * ft, w * ft * .7, 0)
        k = ez(t, 4.05, 4.7)
        setm(mr, mix(.55, .22, k))
        setm(chips, mix(2.2, .5, k))
        bd.set(mix3(DANGER, CALM, k))
        key.data.color = mix3((1, .55, .5), (.6, .8, 1), k)
        for q, i in hi + lo:
            q.hide_render = t < 1.9 + i * .02
        d = ez(t, 2.0, 2.75)
        arr.o.hide_render = d <= 0
        arr.set([(3.62, 0, 3.1), (3.62, 0, mix(3.05, -.52, d))])
        return cam_path(t, segs), shake(t, [(.25, .03), (1.18, .05), (1.66, .07)]), (1.6, 0, 1.2), 2.8
    pts = lambda t: {"drop": (3.62, 0, 1.6), "top": (-3.2, 0, 3.15)}
    return up, pts


def floor():
    """A huge red candle falls, and lands on the glass floor: the loss stops there. Two more hit it and stop too."""
    bd = backdrop(-2)
    bd.set((.012, .006, .05))
    deep = grid_floor(-6.5, (.9, .03, .05), 1.6, .3)
    std_lights()
    area((-4, -7, 6), (0, 0, 1), 2.5, 950, (1, .9, .85), .04)
    area((6, 2, 3), (0, 0, 1), 3, 900, (.35, .5, 1), .0)
    glass = mat("Glass", (.10, .55, 1.0), .22, .08, alpha=.34)
    rim = mat("Rim", CYAN, 6.0)
    W, D = 5.4, 3.0
    slab = box("slab", 0, 0, -.2, 0, W, D, glass, .03)
    edge = []
    for z in (0, -.2):
        c = [(-W / 2, -D / 2, z), (W / 2, -D / 2, z), (W / 2, D / 2, z), (-W / 2, D / 2, z)]
        for p, q in zip(c, c[1:] + c[:1]):
            v = Vector(q) - Vector(p)
            n = (0, 0, 1)
            edge.append(Tube("rim", [p, tuple(Vector(p) + v * .5), q], .016, rim, n))
    tx = text("MAX LOSS", 1.0, mat("SlabText", (1, .72, .06), 1.3), (0, -D / 2 - .06, -.66), extrude=.05)
    mr = mat("CRed", (0.80, 0.012, 0.022), .50, .18, coat=.8)
    hits = [(7.80, 0.0, 0.0, 2.5, 1.05), (9.45, -1.65, .25, 1.7, .75), (10.02, 1.65, .15, 2.0, .75)]
    B, R, CH = [], [], []
    for i, (h, x, y, L, w) in enumerate(hits):
        B.append((box(f"b{i}", x, y, 0, L, w, w, mr, .06), box(f"k{i}", x, y, 0, L, .09, .09, mr, 0)))
        rm = mat(f"ripple{i}", (.3, .75, 1), 5.0, alpha=.9)
        R.append((ring(f"r{i}", 1, .012, rm, (x, y, .02)), rm, ring(f"rr{i}", 1, .008, rm, (x, y, .02))))
        CH.append(Chips(26, mr, (x, y, .05), h, 0, seed=11 + i, speed=3.4 if i == 0 else 2.6, spread=w * .6))
    du = dust(60, 9)
    segs = [[(4.9, (-2.6, -6.4, 3.3), (0, 0, 4.3), 42), (6.6, (-1.5, -7.0, 2.9), (0, 0, 3.2), 42), (7.8, (-.6, -8.3, 1.7), (0, 0, 1.15), 43),
             (9.0, (1.3, -8.8, 2.2), (0, 0, 1.05), 43), (11.26, (2.7, -8.6, 3.0), (0, 0, 1.0), 44)]]

    def up(t):
        for i, (h, x, y, L, w) in enumerate(hits):
            if i == 0:
                z = 3.35 - .45 * ez(t, 4.9, 6.9) + .06 * math.sin(t * 5)
                z = z if t < 7.05 else mix(z, 0, inn(t, 7.05, h))
            else:
                z = mix(8, 0, inn(t, h - .55, h))
            d = t - h
            if d >= 0:
                z = .20 * abs(math.sin(d * 9)) * math.exp(-d * 6)
            wick = .5 if d < 0 else .5
            setv(B[i][0], boxv(x, y, z, z + L, w, w))
            setv(B[i][1], boxv(x, y, z + .02, z + L + wick, .09, .09))
            rg, rm, rr = R[i]
            for q, lag in ((rg, 0), (rr, .16)):
                e = out(t, h + lag, h + lag + 1.1)
                q.hide_render = d < lag or e >= .999
                q.scale = (.3 + 1.15 * e, .3 + 1.15 * e, 1)
            setm(rm, 6 * (1 - out(t, h, h + 1.2)), alpha=cl(1 - d) if d > 0 else 1)
            CH[i].set(t)
        fl = sum(math.exp(-(t - h[0]) * 4) for h in hits if t >= h[0])
        lit = ez(t, 7.75, 8.0)
        setm(rim, 1.6 + 4.5 * lit + 9 * fl)
        setm(glass, .10 + .16 * lit + .5 * fl)
        tx.hide_render = t < 7.8
        s = out(t, 7.8, 8.15)
        tx.scale = (s, s, s)
        slab.location.z = -.05 * sum(math.exp(-(t - h[0]) * 6) * math.cos((t - h[0]) * 22) for h in hits if t >= h[0])
        du(t)
        return cam_path(t, segs), shake(t, [(7.8, .10), (9.45, .05), (10.02, .05)]), (0, 0, 1), 2.8
    return up, lambda t: {"slab": (0, -D / 2, -1.2), "cap": (2.7, -1.5, 0)}


def paths():
    """One price line reaches today and splits: up, or down. Nobody knows which."""
    grid_floor(-1.9)
    bd = backdrop()
    bd.set(CALM)
    std_lights()
    N = 150
    x = np.linspace(-4.4, 0, N)
    rnd = np.random.RandomState(4)
    z = np.interp(x, np.linspace(-4.4, 0, 27), np.r_[np.cumsum(rnd.normal(0, .20, 26)) * .8, 0])
    z = z - np.interp(x, [-4.4, 0], [z[0] + .25, z[-1] - 0])
    main = np.stack([x, 0 * x, z], 1)
    xb = np.linspace(0, 3.5, N)
    r2 = np.random.RandomState(8)
    wob = np.interp(xb, np.linspace(0, 3.5, 20), np.r_[0, r2.normal(0, .13, 19)])
    upb = np.stack([xb, 0 * xb, 2.35 * (xb / 3.5) ** 1.05 + wob], 1)
    dnb = np.stack([xb, 0 * xb, -1.65 * (xb / 3.5) ** 1.0 + wob[::-1] * .7 * np.minimum(xb, 1)], 1)
    mb, mg, mr = mat("Line", (.45, .75, 1), 5.0), mat("Up", GREEN, 5.5), mat("Down", RED, 6.0)
    fills, T = {}, {}
    for k, p, m, c in (("main", main, mb, (.10, .35, 1)), ("up", upb, mg, GREEN), ("dn", dnb, mr, RED)):
        T[k] = (Tube(k, p, .042, m), p)
        fm = mat("Fill" + k, c, .30, alpha=.16)
        fills[k] = mesh("f" + k, [(0, 0, 0)] * (2 * N), [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N - 1)], fm)
    gold = mat("Gold", GOLD, 5.0)
    bl = ball("today", .16, gold)
    halo = ring("halo", .34, .014, gold)
    halo.rotation_euler = (math.pi / 2, 0, 0)
    bu, bd2 = ball("bu", .13, mg), ball("bd", .13, mr)
    post = Tube("post", [(0, 0, -1.9), (0, 0, 2.6)], .008, mat("Post", (.8, .9, 1), 1.0))
    du = dust(80, 5)
    segs = [[(11.26, (-4.9, -5.8, 1.1), (-2.7, 0, .25), 40), (13.0, (-3.0, -7.0, 1.1), (-.9, 0, .45), 42), (14.6, (.4, -9.6, 1.2), (-.05, 0, .60), 42),
             (17.26, (2.4, -10.0, 1.7), (.10, 0, .60), 42)]]

    def grow(p, u):
        i = np.arange(N) / (N - 1)
        j = np.minimum(i, u) * (N - 1)
        return np.stack([np.interp(j, np.arange(N), p[:, q]) for q in range(3)], 1)

    def up(t):
        um, uu, ud = mix(.34, 1, ez(t, 11.0, 14.05)), ez(t, 14.35, 15.45), ez(t, 16.0, 17.05)
        for k, u in (("main", um), ("up", uu), ("dn", ud)):
            tb, p = T[k]
            g = grow(p, max(u, .002))
            tb.set(g)
            tb.o.hide_render = fills[k].hide_render = u <= 0
            base = np.where(True, -1.9, 0)
            f = np.zeros((N, 2, 3), np.float32)
            f[:, 0] = g
            f[:, 1] = g
            f[:, 1, 2] = base if k != "up" else np.interp(g[:, 0], dnb[:, 0], 0 * dnb[:, 2])
            if k == "dn":
                f[:, 1, 2] = 0
            setv(fills[k], f)
        hd = grow(main, max(um, .002))[-1]
        bl.location = hd
        pul = (t * 1.3) % 1
        halo.hide_render = t < 14.0
        halo.location = hd
        halo.scale = (1 + pul * .9,) * 3
        bu.location, bd2.location = grow(upb, max(uu, .002))[-1], grow(dnb, max(ud, .002))[-1]
        bu.hide_render, bd2.hide_render = uu <= 0, ud <= 0
        post.o.hide_render = t < 13.9
        du(t)
        return cam_path(t, segs), (0, 0), (0, 0, .4), 2.8
    return up, lambda t: {"start": (0, 0, 2.75), "up": tuple(upb[-1]), "dn": tuple(dnb[-1])}


def pit():
    """The unlimited kind: the line keeps falling. Then the glass floor slides under it."""
    bd = backdrop(-8)
    bd.set(DANGER)
    bd.o.scale = (1, 1.4, 1)
    area((-5, -6, 4), (0, 0, 0), 4, 500, (1, .6, .55), .6)
    area((5, -6, -8), (0, 0, -9), 4, 700, (.4, .6, 1), .6)
    N = 220
    s = np.linspace(0, 1, N)
    px = -5.5 + 8.3 * s ** .8
    pz = np.where(px < -.6, 1.2, 1.2 - 3.6 * (px + .6) ** 1.35)
    P = np.stack([px, 0 * px, pz], 1)
    line = Tube("loss", P, .05, mat("Loss", RED, 6.5))
    fm = mat("Fill", RED, .32, alpha=.20)
    fill = mesh("fill", np.stack([P, np.c_[px, 0 * px, np.full(N, 1.2)]], 1).reshape(-1, 3), [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(N - 1)], fm)
    rl = mat("Rules", (.55, .10, .14), .9)
    for k in range(20):
        mesh("rule", boxv(0, 2.2, 1.2 - k * 1.0, 1.214 - k * 1.0, 16, .012), BOXF, rl)
    gold = mat("Gold", GOLD, 5.0)
    b = ball("price", .17, gold)
    zf = -9.4
    rim = mat("Rim", CYAN, 7.0)
    glass = mat("Glass", (.10, .55, 1.0), .45, .08, alpha=.40)
    slab = box("slab", 0, 0, zf - .2, zf, 6.4, 2.6, glass, .03)
    rims = [Tube("rim", [(-3.2, y, z), (0, y, z), (3.2, y, z)], .022, rim) for y in (-1.3, 1.3) for z in (zf, zf - .2)]
    grp = [slab] + [r.o for r in rims]
    rg = ring("rip", 1, .014, rim)
    ch = Chips(24, gold, (2.0, 0, zf), 19.72, zf, seed=4, speed=2.6, size=(.02, .06), spread=.2)
    du = dust(60, 2, ((-5, 5), (-3, 3), (-12, 3)), (1, .3, .3))

    def pos(t):
        z = 1.2 if t < 18.1 else mix(1.2, zf, inn(t, 18.1, 19.72))
        if z >= 1.2 - 1e-4:
            return mix(-1.7, -.6, ez(t, 17.2, 18.1)), 1.2
        return float(np.interp(-z, -pz[px >= -.6], px[px >= -.6])), z

    def up(t):
        x, z = pos(t)
        d = t - 19.72
        zb = z + (.35 * abs(math.sin(d * 8)) * math.exp(-d * 5) if d > 0 else 0)
        b.location = (x, -.05, zb + .19)
        q = np.minimum(px, x)
        zz = np.interp(q, px, pz)
        g = np.stack([q, 0 * q, np.maximum(zz, zf + .03)], 1)
        line.set(g)
        setv(fill, np.stack([g, np.c_[q, 0 * q, np.full(N, 1.2)]], 1).reshape(-1, 3))
        sx = mix(13, 0, out(t, 19.2, 19.66))
        for o in grp:
            o.location.x = sx + 1.0
            o.hide_render = t < 19.15
        e = out(t, 19.72, 20.5)
        rg.hide_render = d < 0
        rg.location, rg.scale = (x, 0, zf + .02), (.2 + 1.6 * e, .2 + 1.6 * e, 1)
        fl = math.exp(-d * 5) if d > 0 else 0
        setm(rim, 7 + 12 * fl)
        bd.set(mix3(DANGER, CALM, ez(t, 19.6, 20.0)))
        du(t)
        cz = mix(1.0, z + 1.6, ez(t, 17.9, 18.7)) if d < 0 else mix(z + 1.6, z + 1.9, ez(t, 19.72, 20.1))
        cx = mix(-.4, x * .55, ez(t, 17.9, 18.8))
        c = np.array([cx - .6 + .5 * (t - 17.26), mix(-6.6, -9.2, ez(t, 18.0, 19.0)), cz + .9, cx, 0, cz - .35, 42])
        return c, shake(t, [(19.72, .10)]), (x, 0, z), 2.8
    return up, lambda t: {"price": (pos(t)[0], 0, pos(t)[1]), "slab": (1.0, -1.3, zf - .55)}


P1 = (.71, .665, 2.15, .35, .94, 1.31)


def payoff1():
    """His three zones: capped loss, middle, capped loss. The marker visits each one as he names it."""
    grid_floor()
    backdrop().set((.003, .018, .075))
    std_lights()
    G, M, du = Payoff(), Marker(), dust(70, 6)
    segs = [[(20.10, (4.6, -12.6, 1.4), (0, .8, .9), 46), (21.4, (-.5, -13.6, 3.6), (0, 1.0, .75), 46), (22.95, (-4.6, -12.2, 4.8), (0, 1.0, .65), 46)],
            [(22.95, (-7.4, -6.6, 1.5), (-2.35, .3, .35), 42), (27.40, (-5.6, -8.2, 2.3), (-2.2, .3, .45), 42)],
            [(27.40, (-3.4, -9.6, .5), (.1, .2, 1.25), 42), (31.90, (2.4, -10.2, 3.3), (.45, .3, 1.25), 42)],
            [(31.90, (7.6, -6.8, 1.6), (2.35, .3, .40), 42), (34.4, (5.8, -8.4, 2.4), (2.0, .4, .50), 42), (36.04, (.6, -13.6, 4.6), (0, 1.0, .75), 46)]]
    mk = [(22.3, .35), (23.3, -3.35), (27.35, -3.2), (28.9, .20), (31.85, .5), (33.0, 3.25), (36.1, 3.35)]
    G.set(P1)
    bl, br = G.bes()

    def up(t):
        rise = out(t, 20.12, 21.7)
        wl = mix(1, 2.1, ez(t, 23.0, 23.5)) * mix(1, .30, ez(t, 27.3, 27.8)) * mix(1, 1.55, ez(t, 34.9, 35.6))
        wm = mix(1, .32, ez(t, 22.9, 23.4)) * mix(1, 5.2, ez(t, 27.5, 28.2)) * mix(1, .22, ez(t, 31.8, 32.3)) * mix(1, 2.6, ez(t, 34.9, 35.6))
        wr = mix(1, .32, ez(t, 22.9, 23.4)) * mix(1, 6.2, ez(t, 31.9, 32.4))
        G.set(P1, max(rise, .003), zones(bl, br, (wl, wm, wr)))
        x = track(t, mk) + .10 * smooth_noise(t * 1.5) * ez(t, 23.3, 23.8)
        M.set(x, G.z(x), t > 21.4)
        du(t)
        return cam_path(t, segs), (0, 0), (x, 0, G.z(x)) if t > 22.9 else (0, 0, .6), 1.8
    return up, lambda t: {"left": (-3.35, 0, -.71), "mid": (.35, 0, 2.15), "right": (3.35, 0, -.665), "be": (-1.0, 0, 0)}


def reveal_mat(name, col, rough=.6):
    """Ink that appears from left to right: uniform `rev` is the object-space x reached so far."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*col, 1), rough
    tc, sep, lt = nd(nt, "ShaderNodeTexCoord"), nd(nt, "ShaderNodeSeparateXYZ"), nd(nt, "ShaderNodeMath", operation="LESS_THAN")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs[0], lt.inputs[0])
    nt.links.new(lt.outputs[0], p.inputs["Alpha"])
    return m, lt.inputs[1]


def notebook():
    """Practice first: a trade sketched on paper, then two boxes ticked."""
    wood = mat("Desk", (.05, .022, .012), 0, .42, coat=.25)
    nt = wood.node_tree
    nz, cr, tc, mp = nd(nt, "ShaderNodeTexNoise"), nd(nt, "ShaderNodeValToRGB"), nd(nt, "ShaderNodeTexCoord"), nd(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (.5, 7, 1)
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value, nz.inputs["Distortion"].default_value = 1.3, 8, 1.2
    e = cr.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .32, (.016, .007, .004, 1), .72, (.105, .045, .020, 1)
    for p, q in ((tc.outputs["Object"], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs["Fac"], cr.inputs[0]),
                 (cr.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])):
        nt.links.new(p, q)
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0))
    bpy.context.object.data.materials.append(wood)
    root = link(bpy.data.objects.new("book", None))
    root.rotation_euler = (0, 0, math.radians(-5))
    PW, PH, TOP = 4.5, 5.7, .22

    def par(o):
        o.parent = root
        return o
    cover, paper = mat("Cover", (.01, .02, .06), 0, .5), mat("Paper", (.80, .77, .69), 0, .85)
    nt = paper.node_tree
    tc, sep = nd(nt, "ShaderNodeTexCoord"), nd(nt, "ShaderNodeSeparateXYZ")
    mk = lines_mask(nt, (.3, .3), .0055)
    mxr = nd(nt, "ShaderNodeMix", data_type="RGBA")
    mxr.inputs[6].default_value, mxr.inputs[7].default_value = (.80, .77, .69, 1), (.50, .60, .70, 1)
    nt.links.new(mk, mxr.inputs[0])
    nt.links.new(mxr.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    par(box("cover", 0, 0, .0, .05, PW + .25, PH + .25, cover, .04))
    for k in range(5):
        par(box(f"pg{k}", .01 * (k % 2), .012 * k, .05 + k * .034, .05 + k * .034 + .030, PW, PH, paper, .008))
    steel = mat("Steel", (.75, .78, .82), 0, .18, 1.0)
    for k in range(17):
        r = ring(f"spi{k}", .15, .018, steel, (-PW / 2 + .28 + k * (PW - .56) / 16, PH / 2 - .06, .14))
        r.rotation_euler = (0, math.pi / 2, 0)
        par(r)
    ink, blue, red, green = (.012, .03, .16), (.015, .05, .35), (.55, .01, .02), (.01, .27, .08)
    flat = (0, 0, 0)
    ti, tir = reveal_mat("InkT", ink)
    tir.default_value = 99
    par(text("Practice trade", .74, ti, (0, 2.22, TOP), flat, .002, "caveat-700.ttf"))
    par(Tube("und", [(x, 1.80 + .03 * math.sin(x * 2.1), TOP) for x in np.linspace(-1.75, 1.75, 40)], .014, mat("U", (.75, .45, .0), 0, .6), (0, 0, 1)).o)
    ax = mat("Axis", (.10, .12, .18), 0, .7)
    for p, q in (((-1.8, .55), (1.8, .55)), ((-1.8, -.05), (-1.8, 1.6))):
        par(Tube("ax", [(mix(p[0], q[0], u), mix(p[1], q[1], u) + .008 * math.sin(u * 19), TOP) for u in np.linspace(0, 1, 30)], .012, ax, (0, 0, 1)).o)
    kn = [(-1.7, .25), (-1.05, .25), (.05, 1.52), (1.0, .27), (1.7, .27)]
    NP = 160
    sk = np.array([(np.interp(u, np.linspace(0, 1, 5), [k[0] for k in kn]), np.interp(u, np.linspace(0, 1, 5), [k[1] for k in kn]) + .010 * math.sin(u * 60), TOP + .002)
                   for u in np.linspace(0, 1, NP)])
    skt = Tube("sketch", sk, .026, mat("Sk", blue, 0, .5), (0, 0, 1))
    par(skt.o)
    rows = []
    for i, (word, y, t0, t1, tk) in enumerate((("Back test", -.72, 46.05, 47.60, 47.66), ("Paper trade", -1.78, 47.86, 48.86, 48.92))):
        bx = [(-1.75, y - .24), (-1.27, y - .24), (-1.27, y + .24), (-1.75, y + .24), (-1.75, y - .24)]
        par(Tube(f"bx{i}", [(p[0], p[1], TOP) for p, q in zip(bx, bx[1:]) for p in (p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))] + [(*bx[-1], TOP)], .014, ax, (0, 0, 1)).o)
        m, rv = reveal_mat(f"Ink{i}", ink)
        tx = par(text(word, .86, m, (-1.0, y, TOP), flat, .002, "caveat-700.ttf", "LEFT"))
        bpy.context.view_layer.update()
        wd = tx.dimensions.x
        tp = np.array([(-1.70, y + .02, TOP), (-1.55, y - .17, TOP), (-1.10, y + .42, TOP)])
        tkp = np.array([[np.interp(u, [0, .32, 1], tp[:, q]) for q in range(3)] for u in np.linspace(0, 1, 40)])
        tt = Tube(f"tick{i}", tkp, .034, mat(f"Tick{i}", green, 0, .5), (0, 0, 1))
        par(tt.o)
        rows.append((rv, wd, y, t0, t1, tk, tt, tkp))
    # the pen
    pen = link(bpy.data.objects.new("pen", None))
    body, tipm = mat("PenB", (.01, .035, .16), 0, .16, .3, coat=1), mat("PenG", (.95, .60, .16), 0, .2, 1.0)
    for nm, r1, r2, z0, z1, m in (("tip", .006, .075, 0, .32, tipm), ("grip", .085, .105, .32, 1.0, body), ("barrel", .105, .105, 1.0, 2.9, body),
                                  ("band", .112, .112, 1.72, 1.80, tipm), ("cap", .105, .075, 2.9, 3.05, tipm)):
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r1, radius2=r2, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2))
        o = bpy.context.object
        o.data.materials.append(m)
        bpy.ops.object.shade_auto_smooth(angle=.6)
        o.parent = pen
    pen.parent = root
    pen.rotation_mode = "XYZ"
    # a mug at the corner, out of focus
    mug = mat("Mug", (.02, .10, .30), 0, .25, coat=.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.95, depth=1.7, location=(3.3, 3.7, .85))
    bpy.context.object.data.materials.append(mug)
    bpy.ops.object.shade_auto_smooth(angle=.6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.84, depth=.02, location=(3.3, 3.7, 1.70))
    bpy.context.object.data.materials.append(mat("Coffee", (.012, .005, .002), 0, .08))
    h = ring("handle", .5, .11, mug, (4.35, 3.6, .85))
    h.rotation_euler = (math.pi / 2, 0, 0)
    key = area((-4.5, 4.0, 6.5), (0, 0, 0), 1.6, 680, (1, .80, .56), .0)
    key.data.use_shadow = True
    area((5, -3, 6), (0, 0, 0), 5, 190, (.45, .62, 1), .15)
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.010, .013, .022, 1)
    segs = [[(42.52, (1.5, -4.6, 5.6), (.05, 1.15, 0), 42), (45.6, (.4, -4.8, 6.8), (0, .85, 0), 42), (47.4, (-.5, -5.0, 6.9), (-.05, .50, 0), 42),
             (49.6, (-.9, -5.4, 7.3), (0, .65, 0), 42)]]

    def tip(t):
        k = [(42.4, -1.9, .4, .5), (42.95, *sk[0][:2], 0)]
        for u in np.linspace(0, 1, 9)[1:]:
            j = int(u * (NP - 1))
            k.append((43.0 + 2.35 * u, *sk[j][:2], 0))
        k.append((45.75, .4, .1, .55))
        for rv, wd, y, t0, t1, tk, tt, tkp in rows:
            k.append((t0, -1.0, y - .1, 0))
            k.append((t1, -1.0 + wd, y - .1, 0))
            k += [(tk, *tkp[0][:2], .03), (tk + .08, *tkp[13][:2], 0), (tk + .24, *tkp[-1][:2], 0)]
        k.append((49.42, 2.7, -1.9, .7))
        for p, q in zip(k, k[1:]):
            if t <= q[0]:
                u = cl((t - p[0]) / (q[0] - p[0]))
                u = u if p[3] == q[3] == 0 else u * u * (3 - 2 * u)
                return [mix(p[i], q[i], u) for i in (1, 2, 3)]
        return list(k[-1][1:])

    def up(t):
        u = cl((t - 43.0) / 2.35)
        j = np.minimum(np.arange(NP), u * (NP - 1))
        skt.set(np.stack([np.interp(j, np.arange(NP), sk[:, q]) for q in range(3)], 1))
        skt.o.hide_render = u <= 0
        wr = 0
        for rv, wd, y, t0, t1, tk, tt, tkp in rows:
            uu = cl((t - t0) / (t1 - t0))
            rv.default_value = -.5 if uu <= 0 else (99 if uu >= 1 else uu * wd)
            wr = max(wr, 1 if 0 < uu < 1 else 0)
            q = cl((t - tk) / .24)
            jj = np.minimum(np.arange(40), q * 39)
            tt.set(np.stack([np.interp(jj, np.arange(40), tkp[:, c]) for c in range(3)], 1))
            tt.o.hide_render = q <= 0
        x, y, z = tip(t)
        wig = (.09 * math.sin(t * 34), .11 * math.sin(t * 27 + 1)) if wr else (0, 0)
        pen.location = (x + wig[0] * .3, y + wig[1], TOP + .01 + z)
        pen.rotation_euler = (math.radians(-38), math.radians(33), 0)
        return cam_path(t, segs), (0, 0), (x * .3, y * .4, TOP), 3.2
    return up, lambda t: {"book": (0, 2.9, .2)}


# ------------------------------------------------------------------ REEL 2
def heavy(label, w, d, h, size, sub=None):
    """A heavy red block with its amount standing on the front; returns the parent empty."""
    root = link(bpy.data.objects.new("heavy", None))
    m = mat("Block", (.40, .006, .012), .06, .28, .35, coat=.6)
    b = box("body", 0, 0, 0, h, w, d, m, .07)
    rim = mat("BRim", (1, .10, .10), 1.5)
    c = [(-w / 2, -d / 2 - .004), (w / 2, -d / 2 - .004)]
    parts = [b]
    for z in (.09, h - .09):
        parts.append(Tube("br", [(c[0][0] + .09, c[0][1], z), (0, c[0][1], z), (c[1][0] - .09, c[1][1], z)], .014, rim).o)
    for x in (c[0][0] + .09, c[1][0] - .09):
        parts.append(Tube("br", [(x, c[0][1], .09), (x, c[0][1], h / 2), (x, c[0][1], h - .09)], .014, rim).o)
    tm = mat("BText", (1, .93, .90), .55, .35)
    parts.append(text(label, size, tm, (0, -d / 2 - .03, h * (.42 if sub else .5)), extrude=.05, bevel=.006))
    if sub:
        parts.append(text(sub, size * .36, mat("BSub", (1, .70, .06), 1.0), (0, -d / 2 - .03, h * .80), extrude=.03))
    for p in parts:
        p.parent = root
    return root, m, rim


def cracks(z, m, seed=2, n=17, r0=1.1, r1=5.0):
    """Jagged, straight-edged fractures that run out from the block and fork once."""
    rnd = random.Random(seed)
    res = []

    def run(x, y, an, L, w, name):
        k = 6
        c = [(x, y)]
        for q in range(k):
            s = L / k * rnd.uniform(.6, 1.4)
            a2 = an + rnd.choice((-1, 1)) * rnd.uniform(.15, .75)
            x, y = x + math.cos(a2) * s, y + math.sin(a2) * s
            c.append((x, y))
        c = np.array(c)
        u = np.linspace(0, k, 31)
        pts = np.stack([np.interp(u, np.arange(k + 1), c[:, 0]), np.interp(u, np.arange(k + 1), c[:, 1]), np.full(31, z)], 1)
        res.append((Tube(name, pts, w, m, (0, 0, 1)), pts))
        return c
    for i in range(n):
        an = 6.283 * i / n + rnd.uniform(-.12, .12)
        c = run(math.cos(an) * r0 * 1.9, math.sin(an) * r0, an, rnd.uniform(.35, 1) * r1, rnd.uniform(.010, .020), f"ck{i}")
        if i % 2 == 0:
            run(*c[2], an + rnd.choice((-1, 1)) * .7, r1 * .35, .009, f"cf{i}")
    return res


def block():
    fl = grid_floor(0)
    bd = backdrop(3)
    bd.set(DANGER)
    std_lights()
    area((-4, -8, 7), (0, 0, 1), 3, 1700, (1, .86, .80), .0)
    rl = area((0, -4, 5.5), (0, 0, 0), 3, 120, (1, .2, .2), .0)
    root, m, rim = heavy("\u20b983,000", 4.5, 1.9, 2.5, 1.42, "MAX LOSS")
    cm = mat("Crack", (1, .10, .06), 9)
    ck = cracks(.012, cm)
    H = .27
    ch = Chips(90, mat("Rock", (.03, .04, .07), 0, .6), (0, 0, .05), H, 0, 7, 5.6, (.05, .22), 2.2)
    sp = Chips(60, mat("Sparks", (1, .25, .08), 7), (0, 0, .05), H, 0, 8, 6.4, (.018, .05), 2.2)
    sh = mat("Shock", (1, .35, .25), 5, alpha=.8)
    rg = ring("shock", 1, .02, sh, (0, 0, .03))
    plate = box("plate", 0, 0, -.1, 0, 5.0, 2.3, mat("PGlass", (.10, .5, 1), .8, .1, alpha=.55), .03)
    prim = mat("PRim", CYAN, 9)
    prs = [Tube("pr", [(-2.5, y, 0), (0, y, 0), (2.5, y, 0)], .03, prim).o for y in (-1.15, 1.15)]
    du = dust(70, 12, col=(1, .45, .35))
    segs = [[(0, (-2.4, -7.9, 1.5), (0, 0, 2.0), 38), (.8, (-2.0, -7.7, 1.3), (0, 0, 1.75), 38), (4.4, (2.0, -7.5, 1.0), (0, 0, 1.80), 39),
             (6.6, (.6, -7.0, .7), (0, 0, 1.95), 39), (7.8, (0, -8.2, 1.2), (0, 0, 2.6), 39)]]

    def up(t):
        d = t - H
        z = 2.3 * (1 - inn(t, -.25, H)) if d < 0 else .10 * abs(math.sin(d * 11)) * math.exp(-d * 7)
        lift = 7.5 * inn(t, 7.12, 7.95) + .10 * ez(t, 6.9, 7.12)
        root.location.z = z + lift
        root.rotation_euler = (0, math.radians(3.0) * (1 - inn(t, -.25, H)) if d < 0 else math.radians(1.2) * math.sin(d * 24) * math.exp(-d * 8), math.radians(-7))
        g = out(t, H, H + .5)
        for tb, p in ck:
            j = np.minimum(np.arange(31), max(g, .01) * 30)
            tb.set(np.stack([np.interp(j, np.arange(31), p[:, q]) for q in range(3)], 1))
            tb.o.hide_render = d < 0
        setm(cm, 1.6 + 11 * math.exp(-max(d, 0) * 1.8) + .6 * math.sin(t * 5))
        ch.set(t)
        sp.set(t)
        e = out(t, H, H + .9)
        rg.hide_render = d < 0 or e > .995
        rg.scale = (1.5 + 6 * e, 1.5 + 6 * e, 1)
        setm(sh, 6 * (1 - e), alpha=1 - e)
        setm(rim, 1.3 + .6 * math.sin(t * 4) ** 2 + 1.4 * ez(t, 4.6, 6.0))
        rl.data.energy = 120 + 700 * math.exp(-max(d, 0) * 5) * (d > 0)
        ps = ez(t, 6.7, 7.0) > 0
        for o in [plate] + prs:
            o.hide_render = not ps
            o.location.z = root.location.z - .02
            o.rotation_euler = (0, 0, math.radians(-7))
        bd.set(mix3(DANGER, CALM, ez(t, 7.0, 7.6)))
        du(t)
        return cam_path(t, segs), shake(t, [(H, .30), (7.12, .05)]), (0, -.95, 1.2), 3.2
    return up, lambda t: {"top": (0, -.95, 2.5)}


def small():
    """What is left of it: the same block at 46/83 of the size, next to the outline of the first one."""
    grid_floor(0)
    backdrop(3).set(CALM)
    std_lights()
    area((-4, -8, 7), (0, 0, 1), 3, 1500, (1, .9, .86), .0)
    k = 46332 / 83720
    root, m, rim = heavy("\u20b946,000", 4.5 * k ** .5, 1.9 * k ** .5, 2.5 * k ** .5 * k ** .5, 1.02)
    gm = mat("Ghost", (1, .20, .22), 1.5)
    w, d, h = 4.5, 1.9, 2.5
    c = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    gh = []
    for p, q in zip(c, c[1:] + c[:1]):
        for z in (.01, h):
            n = 18
            for i in range(n):
                s = (i + .2) / n, (i + .75) / n
                P = [(mix(p[0], q[0], u), mix(p[1], q[1], u), z) for u in (s[0], sum(s) / 2, s[1])]
                gh.append(Tube("g", P, .013, gm, (0, 0, 1)).o)
        for i in range(10):
            s = (i + .2) / 10, (i + .75) / 10
            gh.append(Tube("g", [(p[0], p[1], h * u) for u in (s[0], sum(s) / 2, s[1])], .013, gm).o)
    g0 = link(bpy.data.objects.new("ghost", None))
    for o in gh:
        o.parent = g0
    g0.rotation_euler = root.rotation_euler = (0, 0, math.radians(-7))
    H = 45.30
    ch = Chips(26, mat("Rock", (.05, .10, .2), 0, .5), (0, 0, .05), H, 0, 7, 2.4, (.03, .09), 1.5)
    rgm = mat("Shock", CYAN, 5, alpha=.8)
    rg = ring("shock", 1, .016, rgm, (0, 0, .03))
    du = dust(70, 12)
    segs = [[(44.82, (2.4, -8.6, 2.2), (0, 0, 1.60), 41), (47.04, (-1.1, -8.2, 1.5), (0, 0, 1.55), 41)]]

    def up(t):
        dd = t - H
        root.location.z = 3.4 * (1 - inn(t, 44.75, H)) if dd < 0 else .07 * abs(math.sin(dd * 11)) * math.exp(-dd * 7)
        ch.set(t)
        e = out(t, H, H + .9)
        rg.hide_render = dd < 0 or e > .99
        rg.scale = (1 + 4 * e, 1 + 4 * e, 1)
        setm(rgm, 5 * (1 - e), alpha=1 - e)
        du(t)
        return cam_path(t, segs), shake(t, [(H, .10)]), (0, -.7, .8), 3.2
    return up, lambda t: {"ghost": (1.7, -.95, 2.5), "small": (0, -.7, 1.4)}


# points on the index -> scene units: 200 points = 1, centre 22650
SC = 1 / 200
PA = (160.96 * SC, 160.96 * SC, 389 * SC, 0, 1, 1)                 # start: 83.7k on both sides
PB = (160.96 * SC, 73.1 * SC, 377 * SC, 0, 1, 1)                   # upside cut to 38k
PC = (174.6 * SC, 73.1 * SC, 377 * SC, 0, 1, 1)                    # downside now 90.8k
PD = (89.1 * SC, 89.1 * SC, 361 * SC, 0, 1, 1)                     # end: 46.3k on both sides


def payoff2():
    grid_floor()
    bd = backdrop()
    bd.set((.003, .018, .075))
    std_lights()
    G, M, du = Payoff(), Marker(), dust(70, 6)
    pm = mat("Post", (.9, .95, 1), 1.8)
    posts = [Tube("po", [(x, -.05, -.62), (x, -.05, 0), (x, -.05, .55)], .012, pm) for x in (-389 * SC, 389 * SC)]
    # hydraulic plates that push a loss zone up
    prim, pgl, rod = mat("PRim", CYAN, 9), mat("PGl", (.10, .5, 1), .9, .1, alpha=.55), mat("Rod", (.5, .56, .64), 0, .2, 1.0)
    PL = []
    for x in (3.35, -3.35):
        PL.append((box("pl", x, .55, -.07, 0, 1.25, 1.5, pgl, .02), Tube("pr", [(x - .62, -.2, 0), (x, -.2, 0), (x + .62, -.2, 0)], .024, prim),
                   Tube("rd", [(x, .5, -1.25), (x, .5, -1.0)], .09, rod), x))
    gm = mat("Ghost", (1, .30, .32), 2.2)
    ghosts = []
    for x, z in ((3.35, -PA[1]), (-3.35, -PA[0])):
        ghosts.append([mesh("gd", boxv(x - .62 + i * .16, -.06, z - .010, z + .010, .09, .02), BOXF, gm) for i in range(9)])
    segs = [[(7.80, (4.8, -12.8, 1.2), (0, .8, .8), 46), (9.2, (.2, -13.8, 3.4), (0, 1.0, .65), 46), (11.45, (-3.6, -12.6, 4.6), (0, 1.0, .55), 46)],
            [(11.45, (-7.6, -6.8, 1.3), (-2.5, .3, .30), 42), (16.90, (-5.4, -8.4, 2.3), (-2.3, .3, .35), 42)],
            [(16.90, (7.6, -6.8, 1.3), (2.5, .3, .30), 42), (21.20, (5.4, -8.4, 2.3), (2.3, .3, .35), 42)],
            [(21.20, (-3.6, -10.8, .5), (0, .2, 1.0), 42), (25.75, (1.6, -11.2, 1.9), (0, .3, 1.0), 42)],
            [(25.75, (3.4, -8.6, 7.6), (0, 1.0, .45), 42), (29.72, (-2.2, -9.4, 7.0), (0, 1.0, .5), 42)],
            [(29.72, (3.4, -12.4, 2.0), (0, .5, .8), 44), (33.60, (-2.6, -12.8, 3.2), (0, .6, .7), 44)],
            [(33.60, (7.9, -6.4, .75), (2.65, .3, .25), 42), (36.0, (6.6, -7.8, 1.3), (2.5, .3, .30), 42), (39.10, (4.4, -9.6, 2.4), (1.9, .3, .45), 42)],
            [(39.10, (-7.2, -7.0, 1.0), (-2.5, .3, .25), 42), (41.70, (-5.6, -8.2, 1.7), (-2.3, .3, .30), 42)],
            [(41.70, (-5.2, -11.6, 1.4), (-.3, .5, .65), 43), (44.82, (-1.6, -13.2, 3.0), (0, .7, .6), 45)]]
    mk = [(12.7, 0), (14.5, -2.75), (17.2, -2.7), (18.6, 2.75), (21.45, 2.7), (22.9, .55), (25.0, -.5), (27.4, .45), (29.6, .15), (30.3, .15), (31.6, -1.38),
          (41.7, -1.30), (43.1, 1.25), (45, 1.2)]
    bl, br = -389 * SC, 389 * SC

    def lerp(p, q, u):
        return tuple(mix(x, y, u) for x, y in zip(p, q))

    def up(t):
        rise = out(t, 7.8, 9.3)
        p = lerp(lerp(lerp(PA, PB, ez(t, 34.1, 35.75)), PC, ez(t, 40.45, 41.35)), PD, ez(t, 43.25, 44.45))
        wl = 1 + 1.3 * ez(t, 10.4, 10.9) * (1 - ez(t, 17.2, 17.7)) - .55 * ez(t, 17.2, 17.7) * (1 - ez(t, 29.6, 30)) + 1.2 * ez(t, 39.1, 39.5)
        wr = 1 + 1.3 * ez(t, 10.4, 10.9) * (1 - ez(t, 11.4, 11.9)) - .55 * ez(t, 11.4, 11.9) * (1 - ez(t, 17.2, 17.7)) \
            + 1.4 * ez(t, 17.2, 17.7) * (1 - ez(t, 21.2, 21.7)) - .55 * ez(t, 21.2, 21.7) * (1 - ez(t, 29.6, 30)) + 1.3 * ez(t, 33.4, 34) * (1 - ez(t, 39, 39.4))
        wm = 1 - .68 * ez(t, 10.4, 10.9) * (1 - ez(t, 21.3, 22.0)) + .75 * ez(t, 21.3, 22.0) * (1 - ez(t, 29.6, 30.2)) - .5 * ez(t, 33.2, 33.8)
        G.set(p, max(rise, .003), zones(bl, br, (wl, wm, wr)))
        x = track(t, mk) + .10 * smooth_noise(t * 1.5) * ez(t, 13, 14)
        M.set(x, G.z(x), t > 9.0)
        for q in posts:
            q.o.hide_render = not (13.7 < t < 29.72)
        for i, (pl, rm, rd, px) in enumerate(PL):
            s, e, off = ((33.75, 34.15, 39.1) if i == 0 else (42.9, 43.3, 99))
            v = s <= t < off
            zt = mix(-1.2, G.z(px) - .06, ez(t, s, e))
            pl.location.z = zt
            rm.set([(px - .62, -.2, zt), (px, -.2, zt), (px + .62, -.2, zt)])
            rd.set([(px, .5, -1.25), (px, .5, max(zt - .06, -1.24))])
            for o in (pl, rm.o, rd.o):
                o.hide_render = not v
        for o in ghosts[0]:
            o.hide_render = not (34.2 < t < 39.1)
        for o in ghosts[1]:
            o.hide_render = not (40.4 < t < 41.7 or t > 43.3)
        du(t)
        fz = (3.2, 0, 0) if 33.6 <= t < 39.1 else ((-3.2, 0, 0) if 39.1 <= t < 41.7 else (x, 0, G.z(x)))
        return cam_path(t, segs), (0, 0), fz if t > 11.4 else (0, 0, .6), 2.0
    return up, lambda t: {"left": (-3.35, 0, -PA[0]), "right": (3.35, 0, -PA[1]), "bl": (bl, 0, .62), "br": (br, 0, .62), "mid": (0, 0, 389 * SC),
                          "rtop": (3.35, 0, .28), "ltop": (-3.35, 0, .28)}


def knob():
    """The adjustment knob, turned again and again: every extra turn pushes it further into the red."""
    pan = mat("Panel", (.010, .016, .034), 0, .38, .6)
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0))
    bpy.context.object.data.materials.append(pan)
    R = 1.45
    n = 200
    prof = [(R * 1.02, 0), (R * 1.02, .12), (R, .16), (R * .955, .86), (R * .92, .95), (R * .80, .98), (R * .74, .93), (0.0, .93)]
    v, f = [], []
    for j, (r, z) in enumerate(prof):
        for i in range(n):
            k = 1.0 - (.022 if (i // 4) % 2 and 2 <= j <= 3 else 0)
            an = 6.28318 * i / n
            v.append((r * k * math.cos(an), r * k * math.sin(an), z))
    for j in range(len(prof) - 1):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    kb = mesh("knob", v, f, mat("Knob", (.16, .18, .22), 0, .24, .95))
    bpy.context.view_layer.objects.active = kb
    kb.select_set(True)
    bpy.ops.object.shade_auto_smooth(angle=.5)
    ptr = box("ptr", 0, R * .56, .935, .975, .10, R * .42, mat("Ptr", GOLD, 6), .015)
    ptr.parent = kb
    NT, A0, A1 = 41, math.radians(215), math.radians(-35)
    ticks = []
    for i in range(NT):
        u = i / (NT - 1)
        an = mix(A0, A1, u)
        m = mat(f"t{i}", GREEN, .2)
        o = box(f"tick{i}", 0, 0, .01, .06, .055, .30 if i % 5 == 0 else .20, m, 0)
        o.location, o.rotation_euler = (math.cos(an) * 1.98, math.sin(an) * 1.98, 0), (0, 0, an - math.pi / 2)
        ticks.append((m, u, mix3(GREEN, GOLD, cl(u / .5)) if u < .5 else mix3(GOLD, RED, cl((u - .5) / .25))))
    text("ADJUST", .46, mat("Lab", (.85, .92, 1), 1.1), (0, -1.95, .02), (0, 0, 0), .01)
    glow = area((0, 0, 3.2), (0, 0, 0), 3, 0, (1, .1, .1), .3)
    area((-4, 3, 6), (0, 0, 0), 2.5, 620, (.75, .86, 1), .45)
    area((4, 4, 3.5), (0, 0, 0), 2.0, 330, (.35, .55, 1), .35)
    area((0, -6, 5), (0, 0, 0), 4, 120, (1, .9, .8), .6)
    # value 0..1 around the ring; one turn per emphasis, each a bit further
    kv = [(46.9, .16), (47.35, .16), (47.75, .34), (48.1, .34), (48.5, .50), (49.05, .50), (49.45, .64), (50.5, .64), (50.9, .72), (51.3, .72), (51.6, .80),
          (52.2, .80), (52.55, .90), (52.85, .90), (53.1, .96), (53.55, .96), (54.45, .20), (55.2, .20)]
    segs = [[(47.04, (1.8, -5.6, 5.0), (0, .15, .3), 42), (49.6, (.4, -5.0, 6.2), (0, .10, .3), 42), (53.4, (-1.4, -4.6, 4.6), (0, .20, .3), 42),
             (55.0, (-.4, -5.6, 6.2), (0, .10, .3), 42)]]

    def up(t):
        val = track(t, kv)
        jit = .010 * math.sin(t * 47) * ez(val, .6, .95)
        an = mix(A0, A1, val + jit)
        kb.rotation_euler = (0, 0, an - math.pi / 2)
        for m, u, c in ticks:
            on = cl((val - u) * 40 + .5)
            setm(m, .10 + 6 * on, col=mix3((.05, .08, .14), c, max(on, .15)))
        hot = ez(val, .55, .95)
        glow.data.energy = 420 * hot
        return cam_path(t, segs), shake(t, [(49.4, .012), (51.55, .018), (52.5, .025), (53.05, .03)]), (0, -.6, .8), 3.2
    return up, lambda t: {"knob": (0, -1.95, 0)}


# ------------------------------------------------------------------ render
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.0025, 0.006, 0.02, 1)
    cd = bpy.data.cameras.new("cam")
    cam = link(bpy.data.objects.new("cam", cd))
    cd.sensor_fit, cd.dof.use_dof = "HORIZONTAL", True
    sc.camera = cam
    r = sc.render
    r.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = a.samples
    sc.eevee.use_raytracing = True
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, a.pct, FPS
    r.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl, gl, co = (nt.nodes.new(k) for k in ("CompositorNodeRLayers", "CompositorNodeGlare", "CompositorNodeComposite"))
    gl.glare_type, gl.quality = "BLOOM", "HIGH"
    for k, v in (("Threshold", 0.9), ("Strength", 0.55), ("Size", 0.55)):
        if k in gl.inputs:
            gl.inputs[k].default_value = v
    nt.links.new(rl.outputs[0], gl.inputs[0])
    nt.links.new(gl.outputs[0], co.inputs[0])
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 96
    return sc, cam


def aim(cam, c, sh, focus, fstop):
    loc = Vector((c[0] + sh[0], c[1], c[2] + sh[1]))
    cam.location = loc
    cam.rotation_euler = (Vector((c[3] + sh[0] * .5, c[4], c[5] + sh[1] * .5)) - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = c[6]
    cam.data.dof.focus_distance = (Vector(focus) - loc).length
    cam.data.dof.aperture_fstop = fstop


def main():
    want = [s for s in a.shots.split(",") if s]
    times = [float(x) for x in a.times.split(",")] if a.mode == "stills" else []
    tracks = {}
    part, parts = map(int, a.part.split("/"))
    if a.mode != "tracks":
        os.makedirs(a.out, exist_ok=True)
    for name, t0, t1 in SHOTS[a.reel]:
        if want and name not in want:
            continue
        if a.mode == "stills":
            fr = [round(x * FPS) for x in times if t0 <= x < t1]
        else:
            fr = [f for f in range(math.ceil(t0 * FPS - 1e-6), math.ceil(t1 * FPS - 1e-6))]
        if a.mode == "render":
            fr = [f for f in fr if f % parts == part and not (os.path.exists(os.path.join(a.out, f"f_{f:05d}.jpg")) and os.path.getsize(os.path.join(a.out, f"f_{f:05d}.jpg")) > 0)]
        if not fr:
            continue
        tb = time.time()
        sc, cam = reset()
        up, pts = globals()[name]()
        print(f"shot {name}: {len(fr)} frames, built in {time.time() - tb:.1f}s", flush=True)
        for f in fr:
            t = f / FPS
            ts = time.time()
            aim(cam, *up(t))
            if a.mode == "tracks":
                bpy.context.view_layer.update()
                tracks[f] = {k: [round(q, 1) for q in (lambda c: (c.x * 1080, (1 - c.y) * 1920))(w2c(sc, cam, Vector(v)))] for k, v in pts(t).items()}
                continue
            sc.render.filepath = os.path.abspath(os.path.join(a.out, f"f_{f:05d}.jpg"))
            bpy.ops.render.render(write_still=True)
            print(f"done {name} {f} {time.time() - ts:.2f}s", flush=True)
    if a.mode == "tracks":
        json.dump({"fps": FPS, "frames": tracks}, open(a.out, "w"), separators=(",", ":"))
    print("ALL DONE", flush=True)


main()
