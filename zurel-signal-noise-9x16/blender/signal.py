"""ZUREL reel 4 "Signal in noise": a photoreal miniature world on a black void, built procedurally in Blender (4.5 / 5.x).

A floating slab of landscape (hills, trees, turf, a coast and sea seen in cross-section, a rain cloud, a flock of gulls
and a generic airliner) with a generic rotating surveillance radar on a hill. Each radar pulse is a glowing shell that
sweeps the world; everything it touches lights up, and echoes stream back to the antenna. Then whole layers are
"thrown away" and go dark (ground, then rain and birds, then sea clutter) until only the aircraft is left.

  blender -b --factory-startup -P blender/signal.py -- --mode render --shot all --quality final --out plates/final
  blender -b --factory-startup -P blender/signal.py -- --mode still --frames 30,400 --quality preview --out stills
  blender -b --factory-startup -P blender/signal.py -- --mode tracks --out build/tracks.json

Frame f is film time f/FPS s. Educational and generic: no real radar, aircraft or product is modelled.
"""
import json
import math
import os
import sys
import time

import bpy  # noqa: I001
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = int(os.environ.get("SN_FPS", "35"))
END_T = 34.05  # the 3D film ends here; the end card follows in HyperFrames

# shot name, start s, end s (cut on the voice's phrases)
SHOTS = [("A", 0.00, 1.75), ("B", 1.75, 4.30), ("C", 4.30, 5.75), ("D", 5.75, 7.95), ("E", 7.95, 8.65),
         ("F", 8.65, 9.42), ("G1", 9.42, 10.10), ("G2", 10.10, 10.85), ("H", 10.85, 13.35), ("I", 13.35, 15.30),
         ("J", 15.30, 17.35), ("K1", 17.35, 18.95), ("K2", 18.95, 21.45), ("L1", 21.45, 23.00), ("L2", 23.00, 24.50),
         ("M1", 24.50, 26.20), ("M2", 26.20, 27.05), ("M3", 27.05, 28.55), ("N", 28.55, 30.15), ("O", 30.15, END_T)]
PULSES = [5.10, 5.95, 6.75, 7.55, 8.08, 8.85, 9.58, 10.18, 10.95, 11.30, 11.65, 12.00, 12.35, 12.70, 13.05, 13.40,
          13.85, 14.30, 14.75, 15.20, 15.55, 16.05, 16.55, 17.05, 17.50, 18.10, 18.70, 19.30, 19.90, 20.50, 21.10,
          21.60, 22.20, 22.80, 23.40, 24.00, 24.60, 25.40, 26.20, 26.75, 27.30, 27.90, 28.80, 29.55, 30.40, 31.30,
          32.20, 33.10]
V_PULSE = 2.5   # m/s: the shell's speed (illustrative)
V_ECHO = 1.25   # m/s: echoes stream back slower so the eye can follow them
R_MAX = 1.75
KILL = {"kg": 16.62, "kw": 20.71, "kb": 20.71, "ks": 23.73}  # ground, weather, birds, sea: "Gone."
LOCK_T = 28.95
GLOW = (0.22, 0.72, 1.0)
EXPOSURE = {}
BASE_EXPOSURE = float(os.environ.get("SN_EXPOSURE", "0.0"))
QUALITY = {  # samples, adaptive threshold, resolution %
    "draft": (8, 0.1, 25),
    "preview": (24, 0.05, 50),
    "final": (int(os.environ.get("SN_SAMPLES", "48")), 0.02, 100),
}
GRASS_N = int(os.environ.get("SN_GRASS", "60000"))
LIGHT = float(os.environ.get("SN_LIGHT", "1.0"))


def get_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {"mode": "still", "quality": "preview", "shot": None, "frames": None, "out": os.path.join(HERE, "out"),
         "res": None, "device": "auto"}
    i = 0
    while i < len(argv):
        a[argv[i].lstrip("-")] = argv[i + 1]
        i += 2
    return a


# ----------------------------------------------------------------------------------------------- noise and terrain
def _hash(ix, iy, seed):
    ix = np.asarray(ix).astype(np.int64)
    iy = np.asarray(iy).astype(np.int64)
    h = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    h = h ^ (h >> 16)
    return (h & 0xFFFF) / 65535.0


def vnoise(x, y, seed=0):
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = x - x0, y - y0
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b = _hash(x0, y0, seed), _hash(x0 + 1, y0, seed)
    c, d = _hash(x0, y0 + 1, seed), _hash(x0 + 1, y0 + 1, seed)
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + d) * sx * sy


def fbm(x, y, octaves=5, seed=0):
    s, amp, tot = 0.0, 0.5, 0.0
    for i in range(octaves):
        f = 2.0 ** i
        s = s + amp * vnoise(x * f + i * 17.3, y * f - i * 9.1, seed + i)
        tot += amp
        amp *= 0.5
    return s / tot


def sstep(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


XW, Y0, Y1 = 0.60, -0.80, 0.80   # slab: x in [-XW, XW], y in [Y0, Y1]
BOTTOM = -0.24
SEA_Z = -0.002
RXY = (-0.18, 0.10)               # radar hill


def coast_y(x):
    return -0.30 + 0.06 * np.sin(np.asarray(x) * 5.0 + 0.7) + 0.03 * np.sin(np.asarray(x) * 13.0)


def land_h(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    h = 0.010 + 0.030 * fbm(x * 3.0 + 4.0, y * 3.0 + 1.0, 5, 3)
    h = h + 0.115 * sstep(0.02, 0.62, y) * (0.45 + 0.9 * fbm(x * 2.2 + 9.0, y * 2.2, 4, 7))
    h = h + 0.075 * np.exp(-((x - RXY[0]) ** 2 + (y - RXY[1]) ** 2) / 0.018)
    h = h + 0.004 * (fbm(x * 40.0, y * 40.0, 3, 11) - 0.5)
    return h


def ground(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    d = y - coast_y(x)
    floor = -0.075 + 0.02 * fbm(x * 6.0, y * 6.0, 3, 19) + 0.03 * sstep(-0.5, 0.0, d)
    land = land_h(x, y) * sstep(-0.01, 0.12, d) + 0.004
    return floor + (land - floor) * sstep(-0.07, 0.03, d)


# ----------------------------------------------------------------------------------------------- key places
RZ = float(ground(*RXY))
PAD_Z = RZ + 0.004
TOWER_H = 0.060
R = Vector((RXY[0], RXY[1], PAD_Z + TOWER_H + 0.018))   # antenna centre: the pulse origin
P_RAIN = Vector((0.34, 0.27, 0.30))
CLOUD_C = Vector((0.35, 0.29, 0.60))
BIRD_C = Vector((0.13, -0.30, 0.24))
P_HILL = Vector((0.06, 0.42, float(ground(0.06, 0.42))))
P_WAVE = Vector((-0.06, -0.66, SEA_Z))
PLANE_C, PLANE_R, PLANE_Z = Vector((0.0, 0.05, 0.0)), 0.55, 0.42
PLANE_W = 2 * math.pi / 16.0
PLANE_A0 = 1.9
N_BIRDS = 9
BIRD_R, BIRD_W = 0.075, 2 * math.pi / 5.5


def plane_pos(t):
    a = PLANE_A0 + PLANE_W * t
    return Vector((PLANE_C.x + PLANE_R * math.cos(a), PLANE_C.y + PLANE_R * math.sin(a),
                   PLANE_Z + 0.012 * math.sin(0.7 * t)))


def plane_dir(t):
    a = PLANE_A0 + PLANE_W * t
    return Vector((-math.sin(a), math.cos(a), 0.0))


def bird_par(i):
    ph = i * 2 * math.pi / N_BIRDS + 0.37 * math.sin(i * 7.1)
    rr = BIRD_R * (0.75 + 0.5 * ((i * 0.618) % 1.0))
    zz = 0.025 * math.sin(i * 2.3)
    return ph, rr, zz


def bird_pos(i, t):
    ph, rr, zz = bird_par(i)
    a = BIRD_W * t + ph
    return Vector((BIRD_C.x + rr * math.cos(a), BIRD_C.y + rr * math.sin(a), BIRD_C.z + zz + 0.006 * math.sin(3 * t + i)))


# ----------------------------------------------------------------------------------------------- helpers
def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.lights, bpy.data.cameras,
                 bpy.data.images, bpy.data.node_groups, bpy.data.collections):
        for b in list(coll):
            coll.remove(b)


def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def smooth(me):
    try:
        me.shade_smooth()
    except AttributeError:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))


def mesh_obj(name, V, F, mat=None, sm=True, coll=None, mats=None, mat_idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(V, dtype=float).tolist(), [], [list(map(int, f)) for f in F])
    me.update()
    if sm:
        smooth(me)
    for m in (mats or ([mat] if mat else [])):
        me.materials.append(m)
    if mat_idx is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_idx, dtype=np.int32))
    return link(bpy.data.objects.new(name, me), coll)


def bm_arrays(bm):
    V = np.array([v.co[:] for v in bm.verts], dtype=float)
    bm.verts.index_update()
    F = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return V, F


def bm_obj(name, bm, mat=None, sm=True, parent=None, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if sm:
        smooth(me)
    o = link(bpy.data.objects.new(name, me), coll)
    if mat:
        me.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def box(bm, size, at=(0, 0, 0), rot=None):
    m = Matrix.Translation(Vector(at))
    if rot is not None:
        m = m @ rot
    m = m @ Matrix.Diagonal(Vector((size[0], size[1], size[2], 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def cyl(bm, r, h, at=(0, 0, 0), rot=None, seg=24, r2=None):
    m = Matrix.Translation(Vector(at))
    if rot is not None:
        m = m @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h,
                          matrix=m)


def sphere(bm, r, at=(0, 0, 0), scale=(1, 1, 1), seg=24):
    m = Matrix.Translation(Vector(at)) @ Matrix.Diagonal(Vector((scale[0], scale[1], scale[2], 1.0)))
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r, matrix=m)


def beam(bm, a, b, r, seg=6):
    a, b = Vector(a), Vector(b)
    d = b - a
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    cyl(bm, r, d.length, (a + b) / 2, rot, seg)


def loft(sections, cap=True):
    """sections: list of (K,3) rings with the same K; returns V, F (quads, plus end fans)."""
    S = len(sections)
    K = len(sections[0])
    V = np.concatenate(sections)
    F = []
    for s in range(S - 1):
        for k in range(K):
            a, b = s * K + k, s * K + (k + 1) % K
            F.append((a, b, b + K, a + K))
    if cap:
        c0 = len(V)
        c1 = c0 + 1
        V = np.vstack([V, sections[0].mean(0), sections[-1].mean(0)])
        for k in range(K):
            F.append((c0, (k + 1) % K, k))
            F.append((c1, (S - 1) * K + k, (S - 1) * K + (k + 1) % K))
    return V, F


# ----------------------------------------------------------------------------------------------- material helpers
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree


def N(nt, kind, **vals):
    n = nt.nodes.new(kind)
    for k, v in vals.items():
        try:
            n.inputs[k].default_value = v
        except (KeyError, TypeError):
            setattr(n, k, v)
    return n


def L(nt, a, b):
    nt.links.new(a, b)


def sock(nt, v):
    return v


def mathn(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, bpy.types.NodeSocket):
            L(nt, v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    return n.outputs[0]


def mixc(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    ins = [s for s in n.inputs if s.enabled or True]
    fs = [s for s in n.inputs if s.name == "Factor" and s.type == "VALUE"][0]
    sa = [s for s in n.inputs if s.name == "A" and s.type == "RGBA"][0]
    sb = [s for s in n.inputs if s.name == "B" and s.type == "RGBA"][0]
    del ins
    for s, v in ((fs, fac), (sa, a), (sb, b)):
        if isinstance(v, bpy.types.NodeSocket):
            L(nt, v, s)
        else:
            s.default_value = v if s.type == "VALUE" else (*v[:3], 1.0)
    return [o for o in n.outputs if o.type == "RGBA"][0]


def ramp(nt, fac, stops):
    n = nt.nodes.new("ShaderNodeValToRGB")
    els = n.color_ramp.elements
    for i, (p, c) in enumerate(stops):
        e = els[i] if i < 2 else els.new(p)
        e.position = p
        e.color = (*c, 1.0)
    L(nt, fac, n.inputs[0])
    return n.outputs[0]


def noise(nt, scale, detail=6.0, rough=0.55, vec=None, w=None):
    n = N(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    if vec is not None:
        L(nt, vec, n.inputs["Vector"])
    return n


def bump(nt, height, strength, dist, normal=None):
    b = N(nt, "ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    L(nt, height, b.inputs["Height"])
    if normal is not None:
        L(nt, normal, b.inputs["Normal"])
    return b.outputs["Normal"]


def bsdf(nt):
    p = nt.nodes.get("Principled BSDF")
    return p


def setp(p, base=None, rough=None, metal=None, coat=None, spec=None, trans=None, ior=None, sss=None):
    if base is not None:
        if isinstance(base, bpy.types.NodeSocket):
            bpy.context.scene  # noqa
            p.id_data.links.new(base, p.inputs["Base Color"])
        else:
            p.inputs["Base Color"].default_value = (*base, 1.0)
    for k, v in (("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Transmission Weight", trans),
                 ("IOR", ior), ("Subsurface Weight", sss)):
        if v is None:
            continue
        if isinstance(v, bpy.types.NodeSocket):
            p.id_data.links.new(v, p.inputs[k])
        else:
            p.inputs[k].default_value = v
    if spec is not None:
        for k in ("Specular IOR Level", "Specular"):
            if k in p.inputs:
                p.inputs[k].default_value = spec
                break


# ----------------------------------------------------------------------------------------------- the pulse FX group
FX = {}


def fx_group():
    """Shader group with the animated state: three pulse radii, the antenna flash, layer kills and the lock.
    Outputs: band (glow where a pulse shell touches this surface), and each control value."""
    ng = bpy.data.node_groups.new("PulseFX", "ShaderNodeTree")
    for name in ("band", "flash", "kg", "kw", "kb", "ks", "lock"):
        ng.interface.new_socket(name, in_out="OUTPUT", socket_type="NodeSocketFloat")
    out = ng.nodes.new("NodeGroupOutput")
    geo = ng.nodes.new("ShaderNodeNewGeometry")
    vm = ng.nodes.new("ShaderNodeVectorMath")
    vm.operation = "DISTANCE"
    L(ng, geo.outputs["Position"], vm.inputs[0])
    vm.inputs[1].default_value = R
    d = vm.outputs["Value"]
    vals = {}
    for name in ("p1", "p2", "p3", "flash", "kg", "kw", "kb", "ks", "lock"):
        v = ng.nodes.new("ShaderNodeValue")
        v.name = v.label = name
        v.outputs[0].default_value = -10.0 if name[0] == "p" else 0.0
        vals[name] = v
    total = None
    for k in ("p1", "p2", "p3"):
        r = vals[k].outputs[0]
        x = mathn(ng, "SUBTRACT", d, r)
        x = mathn(ng, "DIVIDE", x, 0.010)
        x = mathn(ng, "MULTIPLY", x, x)
        g = mathn(ng, "EXPONENT", mathn(ng, "MULTIPLY", x, -1.0))
        # a softer trailing glow just inside the front
        y = mathn(ng, "SUBTRACT", r, d)
        inside = mathn(ng, "GREATER_THAN", y, 0.0)
        tail = mathn(ng, "EXPONENT", mathn(ng, "MULTIPLY", y, -28.0))
        tail = mathn(ng, "MULTIPLY", mathn(ng, "MULTIPLY", tail, inside), 0.18)
        g = mathn(ng, "ADD", g, tail)
        fade = mathn(ng, "SUBTRACT", 1.0, mathn(ng, "DIVIDE", r, R_MAX), clamp=True)
        g = mathn(ng, "MULTIPLY", g, fade)
        total = g if total is None else mathn(ng, "ADD", total, g)
    L(ng, total, out.inputs["band"])
    for name in ("flash", "kg", "kw", "kb", "ks", "lock"):
        L(ng, vals[name].outputs[0], out.inputs[name])
    FX["ng"] = ng
    FX["vals"] = vals
    return ng


def add_fx(m, layer, gain=6.0, dark=0.05):
    """Wire the pulse glow and the layer kill into material m (its Principled BSDF)."""
    nt = m.node_tree
    p = bsdf(nt)
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = FX["ng"]
    band = g.outputs["band"]
    if layer:
        alive = mathn(nt, "SUBTRACT", 1.0, g.outputs[layer], clamp=True)
        band = mathn(nt, "MULTIPLY", band, alive)
        # the base colour sinks toward black as the layer is thrown away
        src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].is_linked else None
        base = src if src is not None else tuple(p.inputs["Base Color"].default_value)[:3]
        darkf = mathn(nt, "MULTIPLY", g.outputs[layer], 1.0 - dark)
        L(nt, mixc(nt, darkf, base, (0.0, 0.0, 0.0)), p.inputs["Base Color"])
    p.inputs["Emission Color"].default_value = (*GLOW, 1.0)
    L(nt, mathn(nt, "MULTIPLY", band, gain), p.inputs["Emission Strength"])
    return g


# ----------------------------------------------------------------------------------------------- materials
def terrain_mat():
    m, nt = new_mat("Terrain")
    p = bsdf(nt)
    tc = N(nt, "ShaderNodeTexCoord")
    col = N(nt, "ShaderNodeAttribute", attribute_name="Col")
    n1 = noise(nt, 160.0, 8.0, 0.6, tc.outputs["Object"])
    n2 = noise(nt, 900.0, 4.0, 0.5, tc.outputs["Object"])
    v = mathn(nt, "ADD", mathn(nt, "MULTIPLY", n1.outputs["Fac"], 0.55), 0.72)
    base = mixc(nt, 0.0, col.outputs["Color"], col.outputs["Color"])
    mul = N(nt, "ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    [s for s in mul.inputs if s.name == "Factor" and s.type == "VALUE"][0].default_value = 1.0
    L(nt, base, [s for s in mul.inputs if s.name == "A" and s.type == "RGBA"][0])
    L(nt, ramp(nt, v, [(0.0, (0.55, 0.55, 0.55)), (1.0, (1.25, 1.2, 1.1))]),
      [s for s in mul.inputs if s.name == "B" and s.type == "RGBA"][0])
    setp(p, base=[o for o in mul.outputs if o.type == "RGBA"][0], rough=0.85, spec=0.35)
    h = mathn(nt, "ADD", n1.outputs["Fac"], mathn(nt, "MULTIPLY", n2.outputs["Fac"], 0.5))
    L(nt, bump(nt, h, 0.55, 0.0015), p.inputs["Normal"])
    add_fx(m, "kg", gain=7.0)
    return m


def strata_mat():
    """The slab's cut faces: dark topsoil laced with roots, then layered clay, sand and rock."""
    m, nt = new_mat("Strata")
    p = bsdf(nt)
    tc = N(nt, "ShaderNodeTexCoord")
    sep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, tc.outputs["Object"], sep.inputs[0])
    top = N(nt, "ShaderNodeAttribute", attribute_name="top")
    depth = mathn(nt, "SUBTRACT", top.outputs["Fac"], sep.outputs["Z"])        # metres below the surface
    wob = noise(nt, 28.0, 6.0, 0.6, tc.outputs["Object"])
    dz = mathn(nt, "ADD", depth, mathn(nt, "MULTIPLY", wob.outputs["Fac"], 0.018))
    bands = ramp(nt, mathn(nt, "DIVIDE", dz, 0.26), [
        (0.00, (0.035, 0.026, 0.018)), (0.07, (0.055, 0.038, 0.024)), (0.11, (0.16, 0.11, 0.065)),
        (0.30, (0.22, 0.16, 0.10)), (0.42, (0.30, 0.24, 0.16)), (0.47, (0.18, 0.13, 0.085)),
        (0.62, (0.34, 0.31, 0.27)), (0.80, (0.24, 0.22, 0.20)), (1.00, (0.15, 0.14, 0.13))])
    grit = noise(nt, 420.0, 6.0, 0.7, tc.outputs["Object"])
    bands = mixc(nt, mathn(nt, "MULTIPLY", grit.outputs["Fac"], 0.35), bands, (0.0, 0.0, 0.0))
    # roots: thin stretched noise lines near the top
    sc = N(nt, "ShaderNodeMapping")
    sc.inputs["Scale"].default_value = (1.0, 1.0, 0.22)
    L(nt, tc.outputs["Object"], sc.inputs["Vector"])
    rn = noise(nt, 190.0, 3.0, 0.5, sc.outputs["Vector"])
    root = mathn(nt, "MULTIPLY", mathn(nt, "GREATER_THAN", rn.outputs["Fac"], 0.66),
                 mathn(nt, "LESS_THAN", depth, 0.035))
    base = mixc(nt, mathn(nt, "MULTIPLY", root, 0.75), bands, (0.42, 0.36, 0.27))
    setp(p, base=base, rough=0.92, spec=0.3)
    rock = noise(nt, 70.0, 8.0, 0.65, tc.outputs["Object"])
    L(nt, bump(nt, mathn(nt, "ADD", rock.outputs["Fac"], grit.outputs["Fac"]), 0.7, 0.002), p.inputs["Normal"])
    add_fx(m, "kg", gain=3.0)
    return m


def grass_mat():
    m, nt = new_mat("Grass")
    p = bsdf(nt)
    oi = N(nt, "ShaderNodeObjectInfo")
    tc = N(nt, "ShaderNodeTexCoord")
    sep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, tc.outputs["Object"], sep.inputs[0])
    rnd = ramp(nt, oi.outputs["Random"], [(0.0, (0.050, 0.095, 0.020)), (0.45, (0.085, 0.140, 0.030)),
                                          (0.8, (0.12, 0.15, 0.04)), (1.0, (0.17, 0.16, 0.07))])
    up = mathn(nt, "DIVIDE", sep.outputs["Z"], 0.006, clamp=False)
    base = mixc(nt, mathn(nt, "SUBTRACT", 1.0, mathn(nt, "MINIMUM", up, 1.0)), rnd, (0.02, 0.03, 0.01))
    setp(p, base=base, rough=0.55, spec=0.45)
    p.inputs["Subsurface Weight"].default_value = 0.0
    tr = N(nt, "ShaderNodeBsdfTranslucent")
    L(nt, base, tr.inputs["Color"])
    mix = N(nt, "ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.22
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    L(nt, p.outputs[0], mix.inputs[1])
    L(nt, tr.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs["Surface"])
    add_fx(m, "kg", gain=5.0)
    return m


def foliage_mat():
    m, nt = new_mat("Foliage")
    p = bsdf(nt)
    oi = N(nt, "ShaderNodeObjectInfo")
    tc = N(nt, "ShaderNodeTexCoord")
    v = noise(nt, 900.0, 4.0, 0.6, tc.outputs["Object"])
    vor = N(nt, "ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 1400.0
    L(nt, tc.outputs["Object"], vor.inputs["Vector"])
    rnd = ramp(nt, oi.outputs["Random"], [(0.0, (0.030, 0.060, 0.016)), (0.5, (0.055, 0.090, 0.022)),
                                          (0.85, (0.080, 0.095, 0.030)), (1.0, (0.12, 0.10, 0.04))])
    shade = mathn(nt, "ADD", mathn(nt, "MULTIPLY", vor.outputs["Distance"], 0.9), 0.45)
    base = mixc(nt, mathn(nt, "SUBTRACT", 1.0, mathn(nt, "MINIMUM", shade, 1.0)), rnd, (0.01, 0.015, 0.006))
    setp(p, base=base, rough=0.6, spec=0.4)
    L(nt, bump(nt, mathn(nt, "ADD", vor.outputs["Distance"], v.outputs["Fac"]), 0.9, 0.0012), p.inputs["Normal"])
    tr = N(nt, "ShaderNodeBsdfTranslucent")
    L(nt, base, tr.inputs["Color"])
    mix = N(nt, "ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.15
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    L(nt, p.outputs[0], mix.inputs[1])
    L(nt, tr.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs["Surface"])
    add_fx(m, "kg", gain=5.0)
    return m


def simple(name, base, rough=0.5, metal=0.0, coat=0.0, layer=None, gain=5.0, nscale=0.0, nbump=0.0):
    m, nt = new_mat(name)
    p = bsdf(nt)
    if nscale:
        tc = N(nt, "ShaderNodeTexCoord")
        n = noise(nt, nscale, 6.0, 0.6, tc.outputs["Object"])
        c = ramp(nt, n.outputs["Fac"], [(0.3, tuple(x * 0.75 for x in base)), (0.7, tuple(min(1, x * 1.15) for x in base))])
        setp(p, base=c, rough=rough, metal=metal, coat=coat)
        if nbump:
            L(nt, bump(nt, n.outputs["Fac"], nbump, 0.0006), p.inputs["Normal"])
    else:
        setp(p, base=base, rough=rough, metal=metal, coat=coat)
    if layer is not False:
        add_fx(m, layer, gain=gain)
    return m


def water_mat():
    m, nt = new_mat("Water")
    p = bsdf(nt)
    setp(p, base=(0.55, 0.80, 0.78), rough=0.03, trans=1.0, ior=1.333, spec=0.5)
    tc = N(nt, "ShaderNodeTexCoord")
    ph = nt.nodes.new("ShaderNodeValue")
    ph.name = "phase"
    FX["water_phase"] = ph
    comb = N(nt, "ShaderNodeVectorMath")
    comb.operation = "ADD"
    L(nt, tc.outputs["Object"], comb.inputs[0])
    cx = N(nt, "ShaderNodeCombineXYZ")
    L(nt, ph.outputs[0], cx.inputs["X"])
    L(nt, mathn(nt, "MULTIPLY", ph.outputs[0], 0.6), cx.inputs["Y"])
    L(nt, cx.outputs[0], comb.inputs[1])
    n = noise(nt, 140.0, 5.0, 0.55, comb.outputs["Vector"])
    L(nt, bump(nt, n.outputs["Fac"], 0.35, 0.0008), p.inputs["Normal"])
    add_fx(m, "ks", gain=9.0, dark=0.6)
    return m


def drop_mat():
    m, nt = new_mat("Drop")
    p = bsdf(nt)
    setp(p, base=(0.9, 0.95, 1.0), rough=0.02, trans=1.0, ior=1.333)
    add_fx(m, "kw", gain=14.0, dark=0.0)
    # thrown away: the drops fade to nothing (transparent)
    g = [n for n in nt.nodes if n.type == "GROUP"][0]
    tr = N(nt, "ShaderNodeBsdfTransparent")
    mix = N(nt, "ShaderNodeMixShader")
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    L(nt, mathn(nt, "MULTIPLY", g.outputs["kw"], 0.85), mix.inputs[0])
    L(nt, p.outputs[0], mix.inputs[1])
    L(nt, tr.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs["Surface"])
    return m


def cloud_mat():
    m, nt = new_mat("Cloud")
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    nt.nodes.remove(bsdf(nt))
    vol = N(nt, "ShaderNodeVolumePrincipled")
    tc = N(nt, "ShaderNodeTexCoord")
    n = noise(nt, 3.2, 7.0, 0.62, tc.outputs["Generated"])
    vm = N(nt, "ShaderNodeVectorMath")
    vm.operation = "DISTANCE"
    L(nt, tc.outputs["Generated"], vm.inputs[0])
    vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    fall = mathn(nt, "SUBTRACT", 0.5, vm.outputs["Value"], clamp=True)
    dens = mathn(nt, "MULTIPLY", mathn(nt, "SUBTRACT", mathn(nt, "MULTIPLY", n.outputs["Fac"], fall), 0.12, clamp=True), 900.0)
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = FX["ng"]
    alive = mathn(nt, "SUBTRACT", 1.0, mathn(nt, "MULTIPLY", g.outputs["kw"], 0.7))
    L(nt, mathn(nt, "MULTIPLY", dens, alive), vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.75, 0.77, 0.80, 1.0)
    L(nt, mixc(nt, g.outputs["kw"], (0.75, 0.77, 0.80), (0.05, 0.05, 0.06)), vol.inputs["Color"])
    vol.inputs["Anisotropy"].default_value = 0.3
    L(nt, mathn(nt, "MULTIPLY", mathn(nt, "MULTIPLY", g.outputs["band"], dens), 0.02), vol.inputs["Emission Strength"])
    vol.inputs["Emission Color"].default_value = (*GLOW, 1.0)
    L(nt, vol.outputs[0], out.inputs["Volume"])
    return m


def paint_mat(name, base, rough=0.32, coat=0.5, layer=None, panel=0.0):
    m, nt = new_mat(name)
    p = bsdf(nt)
    tc = N(nt, "ShaderNodeTexCoord")
    g = noise(nt, 2200.0, 5.0, 0.6, tc.outputs["Object"])
    c = ramp(nt, g.outputs["Fac"], [(0.35, tuple(x * 0.93 for x in base)), (0.75, base)])
    setp(p, base=c, rough=rough, coat=coat, spec=0.5)
    h = mathn(nt, "MULTIPLY", g.outputs["Fac"], 0.3)
    if panel:
        br = N(nt, "ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = panel
        br.inputs["Mortar Size"].default_value = 0.012
        L(nt, tc.outputs["Object"], br.inputs["Vector"])
        h = mathn(nt, "ADD", h, mathn(nt, "MULTIPLY", br.outputs["Fac"], 0.6))
    L(nt, bump(nt, h, 0.25, 0.0002), p.inputs["Normal"])
    if layer is not False:
        add_fx(m, layer, gain=5.0)
    return m, nt


def plane_paint():
    m, nt = paint_mat("PlanePaint", (0.86, 0.87, 0.88), 0.28, 0.7, layer=False, panel=55.0)
    p = bsdf(nt)
    tc = N(nt, "ShaderNodeTexCoord")
    sep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, tc.outputs["Object"], sep.inputs[0])
    belly = mathn(nt, "LESS_THAN", sep.outputs["Z"], -0.0028)
    src = p.inputs["Base Color"].links[0].from_socket
    col = mixc(nt, belly, src, (0.50, 0.52, 0.55))
    # cabin windows: a row of small dark rectangles on the fuselage sides
    win = mathn(nt, "MULTIPLY", mathn(nt, "LESS_THAN", mathn(nt, "ABSOLUTE", mathn(nt, "SUBTRACT", sep.outputs["Z"], 0.0022)), 0.00055),
                mathn(nt, "LESS_THAN", mathn(nt, "FRACT", mathn(nt, "DIVIDE", sep.outputs["X"], 0.0021)), 0.5))
    win = mathn(nt, "MULTIPLY", win, mathn(nt, "MULTIPLY", mathn(nt, "LESS_THAN", sep.outputs["X"], 0.050),
                                          mathn(nt, "GREATER_THAN", sep.outputs["X"], -0.050)))
    win = mathn(nt, "MULTIPLY", win, mathn(nt, "GREATER_THAN", mathn(nt, "ABSOLUTE", sep.outputs["Y"]), 0.004))
    # cockpit windows
    ck = mathn(nt, "MULTIPLY", mathn(nt, "GREATER_THAN", sep.outputs["X"], 0.060), mathn(nt, "LESS_THAN", sep.outputs["X"], 0.066))
    ck = mathn(nt, "MULTIPLY", ck, mathn(nt, "GREATER_THAN", sep.outputs["Z"], 0.0018))
    win = mathn(nt, "MAXIMUM", win, ck)
    col = mixc(nt, win, col, (0.015, 0.018, 0.025))
    L(nt, col, p.inputs["Base Color"])
    g = nt.nodes.new("ShaderNodeGroup")
    g.node_tree = FX["ng"]
    lw = N(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rim = mathn(nt, "MULTIPLY", lw.outputs["Facing"], g.outputs["lock"])
    em = mathn(nt, "ADD", mathn(nt, "MULTIPLY", g.outputs["band"], 9.0), mathn(nt, "MULTIPLY", rim, 3.5))
    p.inputs["Emission Color"].default_value = (*GLOW, 1.0)
    L(nt, em, p.inputs["Emission Strength"])
    return m


def emit_mat(name, color, strength):
    m, nt = new_mat(name)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    nt.nodes.remove(bsdf(nt))
    e = N(nt, "ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1.0)
    e.inputs["Strength"].default_value = strength
    L(nt, e.outputs[0], out.inputs["Surface"])
    return m, nt, e


def shell_mat():
    """The pulse: a thin bright rim seen edge-on, nearly invisible face-on."""
    m, nt = new_mat("Shell")
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    nt.nodes.remove(bsdf(nt))
    lw = N(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.08
    e = N(nt, "ShaderNodeEmission")
    e.inputs["Color"].default_value = (*GLOW, 1.0)
    st = nt.nodes.new("ShaderNodeValue")
    st.name = "str"
    rim = mathn(nt, "POWER", lw.outputs["Facing"], 3.0)
    L(nt, mathn(nt, "MULTIPLY", rim, st.outputs[0]), e.inputs["Strength"])
    tr = N(nt, "ShaderNodeBsdfTransparent")
    add = N(nt, "ShaderNodeAddShader")
    L(nt, tr.outputs[0], add.inputs[0])
    L(nt, e.outputs[0], add.inputs[1])
    L(nt, add.outputs[0], out.inputs["Surface"])
    try:
        m.blend_method = "BLEND"
    except Exception:
        pass
    return m, st


# ----------------------------------------------------------------------------------------------- geometry nodes
def gn_tree(name):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    return ng, gi, go


def named(ng, name, dtype="FLOAT"):
    n = ng.nodes.new("GeometryNodeInputNamedAttribute")
    n.data_type = dtype
    n.inputs["Name"].default_value = name
    return n.outputs["Attribute"]


def gmath(ng, op, a, b=None, clamp=False):
    return mathn(ng, op, a, b, clamp)


def vmath(ng, op, a, b=None, scale=None):
    n = ng.nodes.new("ShaderNodeVectorMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, bpy.types.NodeSocket):
            L(ng, v, n.inputs[i])
        else:
            n.inputs[i].default_value = v
    if scale is not None:
        if isinstance(scale, bpy.types.NodeSocket):
            L(ng, scale, n.inputs["Scale"])
        else:
            n.inputs["Scale"].default_value = scale
    return n.outputs["Vector"] if op not in ("LENGTH", "DISTANCE", "DOT_PRODUCT") else n.outputs["Value"]


def point_mesh(name, P, attrs):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(P, dtype=float).tolist(), [], [])
    for k, v in attrs.items():
        v = np.asarray(v, dtype=np.float32)
        if v.ndim == 2:
            at = me.attributes.new(k, "FLOAT_VECTOR", "POINT")
            at.data.foreach_set("vector", v.ravel())
        else:
            at = me.attributes.new(k, "FLOAT", "POINT")
            at.data.foreach_set("value", v)
    me.update()
    return link(bpy.data.objects.new(name, me))


def hidden_collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    c.hide_render = True
    c.hide_viewport = True
    return c


def scatter(name, P, rot, scl, idx, templates):
    """Instances templates[idx] at points P with euler rot (N,3) and scale (N,3)."""
    o = point_mesh(name, P, {"rot": rot, "scl": scl, "idx": idx})
    ng, gi, go = gn_tree(name + "GN")
    ci = ng.nodes.new("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = templates
    ci.inputs["Separate Children"].default_value = True
    ci.inputs["Reset Children"].default_value = True
    ip = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L(ng, gi.outputs[0], ip.inputs["Points"])
    L(ng, ci.outputs[0], ip.inputs["Instance"])
    ip.inputs["Pick Instance"].default_value = True
    L(ng, named(ng, "idx", "INT"), ip.inputs["Instance Index"])
    L(ng, named(ng, "rot", "FLOAT_VECTOR"), ip.inputs["Rotation"])
    L(ng, named(ng, "scl", "FLOAT_VECTOR"), ip.inputs["Scale"])
    L(ng, ip.outputs[0], go.inputs[0])
    mod = o.modifiers.new("GN", "NODES")
    mod.node_group = ng
    return o


# ----------------------------------------------------------------------------------------------- the slab
def build_terrain(top_m, side_m):
    nx, ny = 360, 480
    xs = np.linspace(-XW, XW, nx)
    ys = np.linspace(Y0, Y1, ny)
    X, Y = np.meshgrid(xs, ys)
    Z = ground(X, Y)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = []
    idx = np.arange(nx * ny).reshape(ny, nx)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    F = np.stack([a, b, c, d], 1).tolist()
    mi = [0] * len(F)
    # colour: turf, sand near the waterline, wet sand, rock on the steep bits
    dco = Y - coast_y(X)
    gx, gy = np.gradient(Z, xs, ys, axis=(1, 0))
    slope = np.hypot(gx, gy)
    fb = fbm(X * 9.0, Y * 9.0, 4, 5)
    turf = np.stack([0.050 + 0.04 * fb, 0.085 + 0.05 * fb, 0.022 + 0.01 * fb], -1)
    dry = np.array([0.42, 0.36, 0.25])
    wet = np.array([0.20, 0.17, 0.12])
    rock = np.array([0.20, 0.19, 0.17])
    seab = np.array([0.16, 0.15, 0.12])
    s1 = sstep(0.025, 0.06, dco)[..., None]
    col = dry * (1 - s1) + turf * s1
    s2 = sstep(-0.01, 0.012, dco)[..., None]
    col = wet * (1 - s2) + col * s2
    s3 = sstep(-0.05, -0.015, dco)[..., None]
    col = seab * (1 - s3) + col * s3
    s4 = sstep(0.55, 0.95, slope)[..., None]
    col = col * (1 - s4) + rock * s4
    cols = col.reshape(-1, 3)
    # skirt: walls down to the bottom on all four sides, plus the bottom face
    n0 = len(V)
    ring = list(idx[0, :]) + list(idx[:, -1][1:]) + list(idx[-1, ::-1][1:]) + list(idx[::-1, 0][1:-1])
    ring_xyz = V[ring]
    bot = ring_xyz.copy()
    bot[:, 2] = BOTTOM
    V = np.vstack([V, bot])
    K = len(ring)
    for k in range(K):
        a, b = ring[k], ring[(k + 1) % K]
        F.append([b, a, n0 + k, n0 + (k + 1) % K])
        mi.append(1)
    F.append(list(range(n0 + K - 1, n0 - 1, -1)))
    mi.append(1)
    cols = np.vstack([cols, np.tile(rock, (K, 1))])
    tops = np.concatenate([V[:n0, 2], ring_xyz[:, 2]])
    o = mesh_obj("Terrain", V, F, mats=[top_m, side_m], mat_idx=mi)
    me = o.data
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    c4 = np.ones((len(V), 4), dtype=np.float32)
    c4[:, :3] = cols
    at.data.foreach_set("color", c4.ravel())
    tp = me.attributes.new("top", "FLOAT", "POINT")
    tp.data.foreach_set("value", tops.astype(np.float32))
    # flat-shade the skirt (it is a cut), smooth the top
    sm = np.ones(len(F), dtype=bool)
    sm[-(K + 1):] = False
    me.polygons.foreach_set("use_smooth", sm)
    return o


def build_water(m):
    """A glass block for the sea: its top is a subdivided grid with moving waves; the cut faces show the depth."""
    ytop = float(np.max(coast_y(np.linspace(-XW, XW, 200)))) + 0.04
    nx, ny = 300, 120
    bm = bmesh.new()
    xs = np.linspace(-XW - 0.0005, XW + 0.0005, nx)
    ys = np.linspace(Y0 - 0.0005, ytop, ny)
    top = [[bm.verts.new((x, y, SEA_Z)) for x in xs] for y in ys]
    botz = -0.085
    for j in range(ny - 1):
        for i in range(nx - 1):
            bm.faces.new((top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]))
    # side walls: front (y=Y0), left and right
    def wall(vs):
        bv = [bm.verts.new((v.co.x, v.co.y, botz)) for v in vs]
        for k in range(len(vs) - 1):
            bm.faces.new((vs[k + 1], vs[k], bv[k], bv[k + 1]))
        return bv
    b0 = wall(top[0][::-1])
    b1 = wall([top[j][0] for j in range(ny)])
    b2 = wall([top[j][-1] for j in range(ny)][::-1])
    b3 = wall(top[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = bm_obj("Water", bm, m, sm=True)
    vg = o.vertex_groups.new(name="top")
    vg.add([v.index for v in o.data.vertices if abs(v.co.z - SEA_Z) < 1e-6], 1.0, "REPLACE")
    for k, (sz, st, sp) in enumerate(((0.06, 0.0022, (1, 0.3)), (0.018, 0.0009, (-0.4, 1)))):
        tex = bpy.data.textures.new(f"Wave{k}", "CLOUDS")
        tex.noise_scale = sz
        tex.noise_depth = 2
        em = link(bpy.data.objects.new(f"WaveCtl{k}", None))
        em.location = (0, 0, 0)
        for f, t in ((0, 0.0), (int(END_T * FPS) + 2, END_T + 2 / FPS)):
            em.location = (sp[0] * 0.012 * t, sp[1] * 0.012 * t, 0.004 * t)
            em.keyframe_insert("location", frame=f)
        dm = o.modifiers.new(f"Wave{k}", "DISPLACE")
        dm.texture = tex
        dm.texture_coords = "OBJECT"
        dm.texture_coords_object = em
        dm.direction = "Z"
        dm.strength = st
        dm.mid_level = 0.5
        dm.vertex_group = "top"
    for fc in (bpy.data.objects["WaveCtl0"].animation_data.action, bpy.data.objects["WaveCtl1"].animation_data.action):
        set_linear(fc)
    return o


def set_linear(action):
    try:
        curves = action.fcurves
    except AttributeError:
        curves = [c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def tuft_templates(mat, coll):
    rng = np.random.default_rng(3)
    objs = []
    for t in range(4):
        V, F = [], []
        nb = 9
        for b in range(nb):
            ang = rng.uniform(0, 2 * math.pi)
            lean = rng.uniform(0.15, 0.55)
            hgt = rng.uniform(0.0035, 0.0068)
            w0 = rng.uniform(0.00028, 0.0004)
            ox, oy = rng.normal(0, 0.0005, 2)
            d = np.array([math.cos(ang), math.sin(ang)])
            pd = np.array([-d[1], d[0]])
            base = len(V)
            seg = 4
            for s in range(seg + 1):
                u = s / seg
                w = w0 * (1 - u) ** 0.8 + 0.00002
                cx = ox + d[0] * lean * hgt * u * u
                cy = oy + d[1] * lean * hgt * u * u
                cz = hgt * u * (1 - 0.25 * lean * u)
                V.append((cx - pd[0] * w, cy - pd[1] * w, cz))
                V.append((cx + pd[0] * w, cy + pd[1] * w, cz))
            for s in range(seg):
                a = base + 2 * s
                F.append((a, a + 1, a + 3, a + 2))
        o = mesh_obj(f"Tuft{t}", V, F, mat, coll=coll)
        objs.append(o)
    return objs


def tree_templates(fol, bark, coll):
    rng = np.random.default_rng(5)
    out = []
    for t in range(6):
        h = rng.uniform(0.016, 0.026)
        conifer = t >= 4
        bm = bmesh.new()
        cyl(bm, 0.0007, h * 0.55, (0, 0, h * 0.27), seg=8, r2=0.0004)
        V1, F1 = bm_arrays(bm)
        bm = bmesh.new()
        if conifer:
            for k in range(4):
                z = h * (0.35 + 0.17 * k)
                cyl(bm, h * 0.23 * (1 - 0.2 * k), h * 0.3, (0, 0, z), seg=14, r2=0.0003)
        else:
            for k in range(3):
                c = (rng.normal(0, h * 0.08), rng.normal(0, h * 0.08), h * (0.62 + 0.12 * k))
                bmesh.ops.create_icosphere(bm, subdivisions=3, radius=h * (0.30 - 0.05 * k),
                                           matrix=Matrix.Translation(Vector(c)))
        bm.normal_update()
        for v in bm.verts:
            n = vnoise(v.co.x * 900.0 + t * 3, v.co.y * 900.0 + v.co.z * 700.0, 13 + t)
            v.co = v.co + v.normal * (float(n) - 0.5) * h * 0.22
        V2, F2 = bm_arrays(bm)
        V = np.vstack([V1, V2])
        F = [list(f) for f in F1] + [[i + len(V1) for i in f] for f in F2]
        out.append(mesh_obj(f"Tree{t}", V, F, mats=[bark, fol], mat_idx=[0] * len(F1) + [1] * len(F2), coll=coll))
    return out


def rock_templates(mat, coll):
    out = []
    for t in range(4):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts:
            n = vnoise(v.co.x * 2.3 + t * 5, v.co.y * 2.3 + v.co.z * 1.7, 31 + t)
            v.co = v.co * (0.75 + 0.5 * float(n))
            v.co.z *= 0.6
        out.append(bm_obj(f"Rock{t}", bm, mat, coll=coll))
    return out


def scatter_world(rng):
    coll = hidden_collection("Templates")
    tcoll = hidden_collection("TreeT")
    rcoll = hidden_collection("RockT")
    tuft_templates(grass_mat(), coll)
    tree_templates(foliage_mat(), simple("Bark", (0.07, 0.05, 0.035), 0.8, layer="kg"), tcoll)
    rock_templates(simple("Rock", (0.24, 0.23, 0.21), 0.85, layer="kg", nscale=700.0, nbump=0.6), rcoll)

    def land_pts(n, seed, cond):
        r = np.random.default_rng(seed)
        P = []
        while len(P) < n:
            x = r.uniform(-XW + 0.003, XW - 0.003, n * 2)
            y = r.uniform(Y0 + 0.003, Y1 - 0.003, n * 2)
            z = ground(x, y)
            ok = cond(x, y, z)
            P += list(zip(x[ok], y[ok], z[ok]))
        return np.array(P[:n])

    def not_pad(x, y):
        return np.hypot(x - RXY[0], y - RXY[1]) > 0.028

    G = land_pts(GRASS_N, 1, lambda x, y, z: (y - coast_y(x) > 0.05) & not_pad(x, y))
    n = len(G)
    rot = np.stack([rng.normal(0, 0.12, n), rng.normal(0, 0.12, n), rng.uniform(0, 6.28, n)], 1)
    s = rng.uniform(0.7, 1.35, n)
    scatter("Grass", G, rot, np.stack([s, s, s * rng.uniform(0.8, 1.3, n)], 1), rng.integers(0, 4, n), coll)

    T = land_pts(260, 2, lambda x, y, z: (z > 0.05) & (y > -0.05) & not_pad(x, y) &
                 (fbm(x * 5, y * 5, 3, 41) > 0.45))
    n = len(T)
    s = rng.uniform(0.75, 1.3, n)
    scatter("Trees", T - [0, 0, 0.001], np.stack([np.zeros(n), np.zeros(n), rng.uniform(0, 6.28, n)], 1),
            np.stack([s, s, s], 1), rng.integers(0, 6, n), tcoll)

    Rk = land_pts(70, 3, lambda x, y, z: (np.abs(y - coast_y(x) - 0.02) < 0.04) | ((z > 0.09) & (fbm(x * 9, y * 9, 2, 5) > 0.62)))
    n = len(Rk)
    s = rng.uniform(0.002, 0.007, n)
    scatter("Rocks", Rk, rng.uniform(0, 6.28, (n, 3)) * [0.2, 0.2, 1], np.stack([s, s * 0.9, s], 1),
            rng.integers(0, 4, n), rcoll)
    return G, T


# ----------------------------------------------------------------------------------------------- the radar station
def build_radar():
    white, _ = paint_mat("RadarWhite", (0.78, 0.79, 0.77), 0.38, 0.35, layer=False)
    steel = simple("Galv", (0.46, 0.48, 0.49), 0.42, metal=0.85, layer=False, nscale=900.0, nbump=0.2)
    dark = simple("RadarDark", (0.04, 0.045, 0.05), 0.5, metal=0.3, layer=False)
    conc = simple("Concrete", (0.46, 0.45, 0.42), 0.9, layer=False, nscale=600.0, nbump=0.5)
    bm = bmesh.new()
    box(bm, (0.040, 0.040, 0.008), (RXY[0], RXY[1], PAD_Z - 0.002))
    box(bm, (0.014, 0.010, 0.009), (RXY[0] + 0.022, RXY[1] - 0.006, PAD_Z + 0.0065))  # equipment hut
    bm_obj("Pad", bm, conc, sm=False)
    # lattice tower
    bm = bmesh.new()
    zb, zt = PAD_Z + 0.002, PAD_Z + TOWER_H
    wb, wt = 0.010, 0.0045
    legs = []
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        a = Vector((RXY[0] + sx * wb, RXY[1] + sy * wb, zb))
        b = Vector((RXY[0] + sx * wt, RXY[1] + sy * wt, zt))
        beam(bm, a, b, 0.00045, 6)
        legs.append((a, b))
    lv = 6
    for k in range(lv + 1):
        u0 = k / lv
        pts = [a.lerp(b, u0) for a, b in legs]
        for i in range(4):
            beam(bm, pts[i], pts[(i + 1) % 4], 0.00022, 5)
        if k < lv:
            u1 = (k + 1) / lv
            q = [a.lerp(b, u1) for a, b in legs]
            for i in range(4):
                beam(bm, pts[i], q[(i + 1) % 4], 0.00018, 5)
    box(bm, (0.0115, 0.0115, 0.0012), (RXY[0], RXY[1], zt + 0.0006))
    # ladder rails
    bm_obj("Tower", bm, steel)
    bm = bmesh.new()
    cyl(bm, 0.0042, 0.0055, (RXY[0], RXY[1], zt + 0.004), seg=40)
    bm_obj("Turntable", bm, white)
    bm = bmesh.new()
    for k in range(16):
        a = k / 16 * 2 * math.pi
        cyl(bm, 0.00025, 0.0007, (RXY[0] + 0.0039 * math.cos(a), RXY[1] + 0.0039 * math.sin(a), zt + 0.0068), seg=6)
    bm_obj("Bolts", bm, steel)
    # rotating antenna (pivot at the top of the turntable), reflector faces +x
    piv = link(bpy.data.objects.new("AntennaPivot", None))
    piv.location = (RXY[0], RXY[1], zt + 0.0068)
    bm = bmesh.new()
    cyl(bm, 0.0026, 0.007, (0, 0, 0.0035), seg=24)
    box(bm, (0.006, 0.004, 0.0016), (-0.002, 0, 0.0075))
    bm_obj("Pedestal", bm, white, parent=piv)
    # reflector: a parabolic cylinder, 0.072 wide, 0.024 tall, focal length 0.011
    fz = 0.011
    W, Hh = 0.072, 0.024
    cz = R.z - piv.location.z
    nu, nv = 64, 18
    V, F = [], []
    for j in range(nv + 1):
        v = -Hh / 2 + Hh * j / nv
        for i in range(nu + 1):
            u = -W / 2 + W * i / nu
            V.append((v * v / (4 * fz) - 0.004, u, cz + v))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            F.append((a, a + 1, a + nu + 2, a + nu + 1))
    refl = mesh_obj("Reflector", V, F, white)
    refl.parent = piv
    so = refl.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = 0.0007
    so.offset = -1
    bv = refl.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.00015
    bv.segments = 2
    bm = bmesh.new()
    # back ribs and a spine
    for i in range(-4, 5):
        u = i * W / 9
        box(bm, (0.0012, 0.0005, Hh * 0.92), (-0.0052 - 0.0004, u, cz))
    box(bm, (0.0016, W * 0.96, 0.0022), (-0.0058, 0, cz))
    for s in (-1, 1):
        beam(bm, (0.0, s * 0.002, 0.007), (-0.0058, s * 0.022, cz), 0.0004, 6)
        beam(bm, (0.0, s * 0.002, 0.007), (-0.0058, s * 0.010, cz - 0.009), 0.0004, 6)
    # feed arm and horn at the focus
    beam(bm, (-0.0045, 0, cz - Hh / 2 + 0.001), (fz - 0.004, 0, cz - 0.0018), 0.00045, 8)
    box(bm, (0.0024, 0.010, 0.0030), (fz - 0.0044, 0, cz))
    bm_obj("AntennaFrame", bm, steel, parent=piv)
    bm = bmesh.new()
    box(bm, (0.0004, 0.0092, 0.0022), (fz - 0.0031, 0, cz))
    horn_m, horn_nt, horn_e = emit_mat("HornGlow", GLOW, 0.0)
    g = horn_nt.nodes.new("ShaderNodeGroup")
    g.node_tree = FX["ng"]
    L(horn_nt, mathn(horn_nt, "ADD", mathn(horn_nt, "MULTIPLY", g.outputs["flash"], 60.0), 0.4), horn_e.inputs["Strength"])
    bm_obj("HornMouth", bm, horn_m, parent=piv)
    # rotation: half a turn per second
    fc = piv.driver_add("rotation_euler", 2)
    fc.driver.type = "SCRIPTED"
    fc.driver.expression = f"frame / {FPS} * {math.pi:.6f} + 0.6"
    # red obstruction light on the hut roof
    bm = bmesh.new()
    sphere(bm, 0.0008, (RXY[0] + 0.022, RXY[1] - 0.006, PAD_Z + 0.0114), seg=12)
    bm_obj("ObsLight", bm, emit_mat("RedLight", (1.0, 0.08, 0.03), 25.0)[0])
    # cable from the hut to the tower
    bm = bmesh.new()
    beam(bm, (RXY[0] + 0.016, RXY[1] - 0.006, PAD_Z + 0.004), (RXY[0] + 0.004, RXY[1] - 0.003, PAD_Z + 0.008), 0.0003)
    beam(bm, (RXY[0] + 0.004, RXY[1] - 0.003, PAD_Z + 0.008), (RXY[0] + 0.0025, RXY[1] - 0.0025, zt), 0.0003)
    bm_obj("Cable", bm, dark)
    return piv


# ----------------------------------------------------------------------------------------------- aircraft
NACA = None


def airfoil(n=24):
    xs = 0.5 * (1 - np.cos(np.linspace(0, math.pi, n)))
    yt = 5 * 0.12 * (0.2969 * np.sqrt(xs) - 0.1260 * xs - 0.3516 * xs ** 2 + 0.2843 * xs ** 3 - 0.1036 * xs ** 4)
    up = np.stack([xs, yt], 1)
    lo = np.stack([xs[::-1], -yt[::-1]], 1)[1:-1]
    return np.vstack([up, lo])


def wing_loft(root, tip, chord_r, chord_t, span_axis="y", thick=1.0):
    """root/tip: leading-edge points (x,y,z); the chord runs toward -x. Returns V, F for one wing panel."""
    af = airfoil()
    secs = []
    for le, ch in ((root, chord_r), (tip, chord_t)):
        sec = []
        for u, w in af:
            if span_axis == "y":
                sec.append((le[0] - u * ch, le[1], le[2] + w * ch * thick))
            else:   # vertical fin: thickness along y, span along z
                sec.append((le[0] - u * ch, le[1] + w * ch * thick, le[2]))
        secs.append(np.array(sec))
    return loft(secs, cap=True)


def build_plane():
    paint = plane_paint()
    metal = simple("PlaneMetal", (0.55, 0.56, 0.58), 0.3, metal=0.9, layer=False)
    dark = simple("PlaneDark", (0.02, 0.02, 0.025), 0.4, metal=0.5, layer=False)
    root = link(bpy.data.objects.new("Plane", None))
    # fuselage: 0.15 long, nose +x
    secs = []
    K = 36
    xs = np.linspace(-0.075, 0.075, 70)
    for x in xs:
        if x > 0.048:
            u = (x - 0.048) / 0.027
            r = 0.0075 * math.sqrt(max(0.0, 1 - u ** 2.2)) + 0.0002
            zc = -0.0012 * u
        elif x < -0.035:
            u = (-0.035 - x) / 0.040
            r = 0.0075 * (1 - u) ** 1.25 + 0.0007
            zc = 0.0040 * u ** 1.3
        else:
            r, zc = 0.0075, 0.0
        a = np.linspace(0, 2 * math.pi, K, endpoint=False)
        secs.append(np.stack([np.full(K, x), r * np.cos(a), zc + r * 1.04 * np.sin(a)], 1))
    V, F = loft(secs, cap=True)
    fus = mesh_obj("Fuselage", V, F, paint)
    fus.parent = root
    for side in (1, -1):
        # main wing, low, swept 27 deg, dihedral 5 deg
        le_r = (0.018, side * 0.006, -0.0045)
        span = 0.068
        sw = math.tan(math.radians(27))
        le_t = (0.018 - span * sw, side * (0.006 + span), -0.0045 + span * math.tan(math.radians(5)))
        V, F = wing_loft(le_r, le_t, 0.036, 0.0095, thick=0.9)
        o = mesh_obj("Wing", V, F, paint)
        o.parent = root
        if side == -1:
            o.data.flip_normals() if hasattr(o.data, "flip_normals") else None
        # winglet
        bm = bmesh.new()
        box(bm, (0.006, 0.0005, 0.006), (le_t[0] - 0.006, le_t[1], le_t[2] + 0.003))
        o = bm_obj("Winglet", bm, paint, parent=root)
        # tailplane
        V, F = wing_loft((-0.052, side * 0.003, 0.0035), (-0.052 - 0.024 * math.tan(math.radians(32)), side * 0.027,
                                                          0.0045), 0.016, 0.0065, thick=0.8)
        o = mesh_obj("Tail", V, F, paint)
        o.parent = root
        # engine nacelle under the wing
        ey = side * 0.026
        bm = bmesh.new()
        rot = Matrix.Rotation(math.pi / 2, 4, "Y")
        cyl(bm, 0.0046, 0.022, (0.006, ey, -0.0095), rot, seg=36, r2=0.0040)
        bm_obj("Nacelle", bm, paint, parent=root)
        bm = bmesh.new()
        cyl(bm, 0.0039, 0.0006, (0.0172, ey, -0.0095), rot, seg=36)
        bm_obj("Fan", bm, dark, parent=root)
        bm = bmesh.new()
        cyl(bm, 0.0012, 0.003, (0.0185, ey, -0.0095), rot, seg=18, r2=0.0001)
        bm_obj("Spinner", bm, metal, parent=root)
        bm = bmesh.new()
        cyl(bm, 0.0028, 0.004, (-0.007, ey, -0.0095), rot, seg=24, r2=0.0018)
        bm_obj("Exhaust", bm, metal, parent=root)
        bm = bmesh.new()
        box(bm, (0.016, 0.0012, 0.0045), (0.002, ey, -0.0055))
        bm_obj("Pylon", bm, paint, parent=root)
        # nav light: red left (+y), green right
        bm = bmesh.new()
        sphere(bm, 0.0006, (le_t[0] - 0.003, le_t[1] + side * 0.0004, le_t[2] + 0.0005), seg=10)
        col = (1.0, 0.05, 0.03) if side > 0 else (0.05, 1.0, 0.2)
        bm_obj("NavLight", bm, emit_mat(f"Nav{side}", col, 40.0)[0], parent=root)
    V, F = wing_loft((-0.040, 0.0, 0.006), (-0.040 - 0.026 * math.tan(math.radians(38)), 0.0, 0.032), 0.024, 0.009,
                     span_axis="z", thick=0.8)
    o = mesh_obj("Fin", V, F, paint)
    o.parent = root
    bm = bmesh.new()
    sphere(bm, 0.0006, (-0.075, 0.0, 0.0047), seg=10)
    bm_obj("TailLight", bm, emit_mat("Strobe", (1.0, 1.0, 1.0), 30.0)[0], parent=root)
    # flight: drivers so the plane is where plane_pos says on every frame
    for i, comp in enumerate(("x", "y")):
        fc = root.driver_add("location", i)
        c = PLANE_C.x if i == 0 else PLANE_C.y
        fn = "cos" if i == 0 else "sin"
        fc.driver.expression = f"{c} + {PLANE_R} * {fn}({PLANE_A0} + {PLANE_W:.6f} * frame / {FPS})"
    fc = root.driver_add("location", 2)
    fc.driver.expression = f"{PLANE_Z} + 0.012 * sin(0.7 * frame / {FPS})"
    fc = root.driver_add("rotation_euler", 2)
    fc.driver.expression = f"{PLANE_A0} + {PLANE_W:.6f} * frame / {FPS} + {math.pi / 2:.6f}"
    root.rotation_euler.x = -0.22   # banked into the turn (left wing down)
    for o in root.children:
        o.data.materials  # noqa
    return root


# ----------------------------------------------------------------------------------------------- birds
def build_birds():
    m, nt = new_mat("Gull")
    p = bsdf(nt)
    tc = N(nt, "ShaderNodeTexCoord")
    sep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, tc.outputs["Object"], sep.inputs[0])
    span = mathn(nt, "ABSOLUTE", sep.outputs["Y"])
    tip = mathn(nt, "GREATER_THAN", span, 0.0085)
    wingc = mixc(nt, tip, (0.42, 0.45, 0.48), (0.02, 0.02, 0.02))
    body = N(nt, "ShaderNodeAttribute", attribute_name="part")
    col = mixc(nt, body.outputs["Fac"], (0.88, 0.88, 0.86), wingc)
    setp(p, base=col, rough=0.6, spec=0.4)
    p.inputs["Subsurface Weight"].default_value = 0.0
    add_fx(m, "kb", gain=10.0)
    beak_m = simple("Beak", (0.85, 0.62, 0.10), 0.5, layer="kb")
    eye_m = simple("GullEye", (0.01, 0.01, 0.01), 0.15)
    birds = []
    for i in range(N_BIRDS):
        par = link(bpy.data.objects.new(f"Bird{i}", None))
        bm = bmesh.new()
        sphere(bm, 1.0, (0, 0, 0), (0.0062, 0.0021, 0.0021), seg=20)
        sphere(bm, 0.0017, (0.0052, 0, 0.0009), seg=14)
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.0009, radius2=0.0, depth=0.0022,
                              matrix=Matrix.Translation((0.0076, 0, 0.0004)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @
                              Matrix.Rotation(0.0, 4, "X"))
        box(bm, (0.004, 0.0034, 0.0004), (-0.0075, 0, 0.0002))
        o = bm_obj(f"GullBody{i}", bm, m, parent=par)
        o.data.materials.append(beak_m)
        sub = o.modifiers.new("S", "SUBSURF")
        sub.levels = sub.render_levels = 2
        eb = bmesh.new()
        for ey in (0.00105, -0.00105):
            sphere(eb, 0.00030, (0.0060, ey * 1.24, 0.0013), seg=8)
        bm_obj(f"GullEye{i}", eb, eye_m, parent=par)
        pa = o.data.attributes.new("part", "FLOAT", "POINT")
        pa.data.foreach_set("value", np.zeros(len(o.data.vertices), dtype=np.float32))
        for s in (1, -1):
            V, F = [], []
            nu = 10
            for j in range(nu + 1):
                u = j / nu
                y = s * (0.0012 + 0.0115 * u)
                ch = 0.0052 * (1 - u) + 0.0018 * u
                xle = 0.0015 - 0.0016 * u * u
                z = 0.0010 * math.sin(u * math.pi) - 0.0006 * u
                V.append((xle, y, z))
                V.append((xle - ch, y, z + 0.0002))
            for j in range(nu):
                a = 2 * j
                F.append((a, a + 2, a + 3, a + 1) if s > 0 else (a, a + 1, a + 3, a + 2))
            w = mesh_obj(f"Wing{i}{s}", V, F, m)
            w.parent = par
            w.location = (0.0, s * 0.0006, 0.0012)
            sm = w.modifiers.new("T", "SOLIDIFY")
            sm.thickness = 0.00025
            pa = w.data.attributes.new("part", "FLOAT", "POINT")
            pa.data.foreach_set("value", np.ones(len(w.data.vertices), dtype=np.float32))
            fc = w.driver_add("rotation_euler", 0)
            fc.driver.expression = f"{-s} * (0.15 + 0.55 * sin(frame * {2 * math.pi * 3.2 / FPS:.5f} + {i * 1.7:.3f}))"
        ph, rr, zz = bird_par(i)
        ex = [f"{BIRD_C.x} + {rr:.5f} * cos({BIRD_W:.5f} * frame / {FPS} + {ph:.5f})",
              f"{BIRD_C.y} + {rr:.5f} * sin({BIRD_W:.5f} * frame / {FPS} + {ph:.5f})",
              f"{BIRD_C.z + zz:.5f} + 0.006 * sin(3 * frame / {FPS} + {i})"]
        for k in range(3):
            fc = par.driver_add("location", k)
            fc.driver.expression = ex[k]
        fc = par.driver_add("rotation_euler", 2)
        fc.driver.expression = f"{BIRD_W:.5f} * frame / {FPS} + {ph:.5f} + {math.pi / 2:.5f}"
        par.rotation_euler.x = -0.35
        birds.append(par)
    return birds


# ----------------------------------------------------------------------------------------------- rain and cloud
RAIN_TOP = 0.56


def rain_points(rng):
    n1, n2 = 1500, 500
    x = np.concatenate([rng.uniform(0.18, 0.52, n1), rng.normal(P_RAIN.x, 0.025, n2)])
    y = np.concatenate([rng.uniform(0.10, 0.48, n1), rng.normal(P_RAIN.y, 0.03, n2)])
    g = ground(x, y)
    H = RAIN_TOP - g
    ph = rng.uniform(0, 1, len(x)) * H
    return x, y, g, H, ph


V_RAIN = 0.55


def drop_z(x, y, g, H, ph, t):
    return RAIN_TOP - np.mod(t * V_RAIN + ph, H)


def build_rain(rng, cloud=True):
    x, y, g, H, ph = rain_points(rng)
    o = point_mesh("Rain", np.stack([x, y, np.full_like(x, RAIN_TOP)], 1), {"H": H, "ph": ph})
    ng, gi, go = gn_tree("RainGN")
    st = ng.nodes.new("GeometryNodeInputSceneTime")
    fall = gmath(ng, "ADD", gmath(ng, "MULTIPLY", st.outputs["Seconds"], V_RAIN), named(ng, "ph"))
    fall = gmath(ng, "MODULO", fall, named(ng, "H"))
    off = ng.nodes.new("ShaderNodeCombineXYZ")
    L(ng, gmath(ng, "MULTIPLY", fall, -1.0), off.inputs["Z"])
    sp = ng.nodes.new("GeometryNodeSetPosition")
    L(ng, gi.outputs[0], sp.inputs["Geometry"])
    L(ng, off.outputs[0], sp.inputs["Offset"])
    bm = bmesh.new()
    sphere(bm, 1.0, (0, 0, 0), (0.00030, 0.00030, 0.0019), seg=10)
    drop = bm_obj("DropT", bm, drop_mat())
    drop.hide_render = True
    drop.hide_viewport = True
    oi = ng.nodes.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = drop
    ip = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L(ng, sp.outputs[0], ip.inputs["Points"])
    L(ng, oi.outputs["Geometry"], ip.inputs["Instance"])
    L(ng, ip.outputs[0], go.inputs[0])
    o.modifiers.new("GN", "NODES").node_group = ng
    if cloud:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        c = bm_obj("Cloud", bm, cloud_mat())
        c.location = CLOUD_C
        c.scale = (0.24, 0.27, 0.085)
    return (x, y, g, H, ph)


# ----------------------------------------------------------------------------------------------- pulses and echoes
def pulse_r(t, tp):
    return V_PULSE * (t - tp)


def active_pulses(t):
    return [tp for tp in PULSES if 0 <= t - tp and V_PULSE * (t - tp) <= R_MAX + 0.05]


def hit_time(tp, posfn, t_guess=None):
    """Time the shell from tp reaches a (possibly moving) point."""
    th = tp + (posfn(tp) - R).length / V_PULSE
    for _ in range(4):
        th = tp + (posfn(th) - R).length / V_PULSE
    return th


def build_echoes(G, T, rain, rng):
    """Every echo is a point that leaves where the shell hit and streams back to the antenna."""
    P, TH, TA = [], [], []
    land = np.vstack([G[rng.choice(len(G), 900, replace=False)], T])
    rx, ry, rg, rH, rph = rain
    sea_r = np.random.default_rng(77)

    def add(p, th):
        d = (Vector(p) - R).length
        P.append(p)
        TH.append(th)
        TA.append(th + d / V_ECHO)

    for tp in PULSES:
        # ground: a fixed set of reflectors (hills do not move)
        sel = land[rng.choice(len(land), 130, replace=False)]
        for p in sel:
            d = (Vector(p) - R).length
            if d > R_MAX:
                continue
            th = tp + d / V_PULSE
            if th < KILL["kg"]:
                add(p + [0, 0, 0.004], th)
        # sea clutter: random glints, different on every sweep
        for _ in range(55):
            x = sea_r.uniform(-XW, XW)
            y = sea_r.uniform(Y0, float(coast_y(x)) - 0.02)
            p = np.array([x, y, SEA_Z + 0.001])
            d = (Vector(p) - R).length
            th = tp + d / V_PULSE
            if d <= R_MAX and th < KILL["ks"]:
                add(p, th)
        # rain: drops where they are when the shell passes
        k = rng.choice(len(rx), 45, replace=False)
        for j in k:
            p0 = np.array([rx[j], ry[j], 0.0])
            th = tp + (Vector((rx[j], ry[j], 0.3)) - R).length / V_PULSE
            p0[2] = drop_z(rx[j], ry[j], rg[j], rH[j], rph[j], th)
            th = tp + (Vector(p0) - R).length / V_PULSE
            if th < KILL["kw"]:
                add(p0, th)
        for i in range(N_BIRDS):
            th = hit_time(tp, lambda t, i=i: bird_pos(i, t))
            if th < KILL["kb"]:
                for _ in range(2):
                    add(np.array(bird_pos(i, th)) + rng.normal(0, 0.002, 3), th)
        th = hit_time(tp, plane_pos)
        for _ in range(7):
            add(np.array(plane_pos(th)) + rng.normal(0, 0.006, 3) * [1, 1, 0.4], th)
    P = np.array(P)
    o = point_mesh("Echoes", P, {"th": TH, "ta": TA})
    ng, gi, go = gn_tree("EchoGN")
    st = ng.nodes.new("GeometryNodeInputSceneTime")
    th, ta = named(ng, "th"), named(ng, "ta")
    prog = gmath(ng, "DIVIDE", gmath(ng, "SUBTRACT", st.outputs["Seconds"], th), gmath(ng, "SUBTRACT", ta, th))
    dead = gmath(ng, "ADD", gmath(ng, "LESS_THAN", prog, 0.0), gmath(ng, "GREATER_THAN", prog, 1.0))
    dl = ng.nodes.new("GeometryNodeDeleteGeometry")
    L(ng, gi.outputs[0], dl.inputs["Geometry"])
    L(ng, dead, dl.inputs["Selection"])
    pos = ng.nodes.new("GeometryNodeInputPosition")
    to = vmath(ng, "SUBTRACT", tuple(R), pos.outputs["Position"])
    # ease in: echoes leave slowly and accelerate toward the dish
    e = gmath(ng, "MULTIPLY", prog, prog)
    sp = ng.nodes.new("GeometryNodeSetPosition")
    L(ng, dl.outputs[0], sp.inputs["Geometry"])
    L(ng, vmath(ng, "SCALE", to, None, e), sp.inputs["Offset"])
    bm = bmesh.new()
    sphere(bm, 1.0, (0, 0, 0), (0.0008, 0.0008, 0.0008), seg=8)
    em_m = emit_mat("EchoGlow", GLOW, 40.0)[0]
    spark = bm_obj("EchoT", bm, em_m)
    spark.hide_render = spark.hide_viewport = True
    oi = ng.nodes.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = spark
    ip = ng.nodes.new("GeometryNodeInstanceOnPoints")
    L(ng, sp.outputs[0], ip.inputs["Points"])
    L(ng, oi.outputs["Geometry"], ip.inputs["Instance"])
    # streak along the travel direction, brightest mid-flight
    al = None
    for kind in ("FunctionNodeAlignRotationToVector", "FunctionNodeAlignEulerToVector"):
        try:
            al = ng.nodes.new(kind)
            break
        except Exception:
            pass
    if al is not None:
        al.axis = "Z"
        L(ng, to, al.inputs["Vector"])
        L(ng, al.outputs[0], ip.inputs["Rotation"])
    sz = gmath(ng, "MINIMUM", gmath(ng, "MULTIPLY", gmath(ng, "SUBTRACT", 1.0, prog), 6.0), 1.0)
    sz = gmath(ng, "MULTIPLY", sz, gmath(ng, "ADD", 0.55, gmath(ng, "MULTIPLY", gmath(ng, "SUBTRACT", 1.0, prog), 0.9)))
    sc = ng.nodes.new("ShaderNodeCombineXYZ")
    L(ng, sz, sc.inputs["X"])
    L(ng, sz, sc.inputs["Y"])
    L(ng, gmath(ng, "MULTIPLY", sz, gmath(ng, "ADD", 1.2, gmath(ng, "MULTIPLY", prog, 3.0))), sc.inputs["Z"])
    L(ng, sc.outputs[0], ip.inputs["Scale"])
    L(ng, ip.outputs[0], go.inputs[0])
    o.modifiers.new("GN", "NODES").node_group = ng
    # sparks appear and vanish, so their instance order changes between sub-frames: no motion blur, or
    # Cycles joins unrelated sparks into long stray lines
    for holder in (o, getattr(o, "cycles", None)):
        if holder is not None and hasattr(holder, "use_motion_blur"):
            holder.use_motion_blur = False
    print("echoes:", len(P))
    return o


def build_shells():
    shells = []
    for k in range(3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
        m, st = shell_mat()
        o = bm_obj(f"Shell{k}", bm, m)
        o.location = R
        shells.append((o, st))
    return shells


def animate_fx(shells):
    vals = FX["vals"]
    total = int(round(END_T * FPS)) + 2
    slot_of = {tp: i % 3 for i, tp in enumerate(PULSES)}
    for f in range(total):
        t = f / FPS
        rs = [-10.0, -10.0, -10.0]
        for tp in active_pulses(t):
            rs[slot_of[tp]] = pulse_r(t, tp)
        for k in range(3):
            vals[f"p{k + 1}"].outputs[0].default_value = rs[k]
            vals[f"p{k + 1}"].outputs[0].keyframe_insert("default_value", frame=f)
            o, st = shells[k]
            r = rs[k]
            if r > 0.002:
                o.scale = (r, r, r)
                st.outputs[0].default_value = 2.2 * max(0.0, 1 - r / R_MAX) ** 1.5
            else:
                o.scale = (0.001, 0.001, 0.001)
                st.outputs[0].default_value = 0.0
            o.keyframe_insert("scale", frame=f)
            st.outputs[0].keyframe_insert("default_value", frame=f)
        fl = 0.0
        for tp in PULSES:
            if 0 <= t - tp < 0.25:
                fl = max(fl, math.exp(-(t - tp) / 0.06))
        vals["flash"].outputs[0].default_value = fl
        vals["flash"].outputs[0].keyframe_insert("default_value", frame=f)
        for k, tk in KILL.items():
            v = float(sstep(tk - 0.02, tk + 0.10, t))
            vals[k].outputs[0].default_value = v
            vals[k].outputs[0].keyframe_insert("default_value", frame=f)
        vals["lock"].outputs[0].default_value = float(sstep(LOCK_T, LOCK_T + 0.25, t))
        vals["lock"].outputs[0].keyframe_insert("default_value", frame=f)
        if "water_phase" in FX:
            FX["water_phase"].outputs[0].default_value = 0.02 * t
            FX["water_phase"].outputs[0].keyframe_insert("default_value", frame=f)


# ----------------------------------------------------------------------------------------------- lights and world
def build_lights():
    w = bpy.data.worlds.new("Void")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.0015, 0.0018, 0.0024, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    def area(name, loc, target, size, power, color):
        lt = bpy.data.lights.new(name, "AREA")
        lt.shape = "DISK"
        lt.size = size
        lt.energy = power
        lt.color = color
        o = link(bpy.data.objects.new(name, lt))
        o.location = loc
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return o

    _area = area

    def area(*a):
        o = _area(*a)
        if a[0] in ("Under", "Fill"):
            o.visible_glossy = False
        return o

    area("Key", (-1.3, -1.1, 1.7), (0.0, 0.0, 0.0), 1.6, 220.0 * LIGHT, (1.0, 0.93, 0.84))
    area("Rim", (0.7, 1.6, 0.9), (0.0, 0.0, 0.1), 1.2, 150.0 * LIGHT, (0.62, 0.78, 1.0))
    area("Fill", (1.6, -1.2, 0.5), (0.0, 0.0, 0.05), 2.0, 25.0 * LIGHT, (0.8, 0.86, 1.0))
    area("Under", (0.0, -1.4, -0.6), (0.0, 0.0, -0.1), 1.5, 15.0 * LIGHT, (0.7, 0.8, 1.0))


# ----------------------------------------------------------------------------------------------- shots
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3   # fast start, soft landing: each cut hits hard


def lerpv(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def frame_of(t):
    return round(t * FPS)


def shot_state(name, T, lt, dur):
    u = ease(lt / dur)
    v = lt / dur
    if name == "A":
        cp = R + lerpv((0.165, -0.150, 0.030), (0.125, -0.112, 0.018), u)
        return cp, R + Vector((0, 0, 0.002)), 70, 6.3, None
    if name == "B":
        cp = lerpv((0.50, -1.25, 0.50), (0.80, -1.95, 0.92), u)
        return cp, lerpv((0.0, 0.0, 0.17), (0.0, 0.03, 0.19), u), 32, 11.0, None
    if name == "C":
        cp = R + lerpv((-0.072, -0.104, -0.052), (-0.056, -0.082, -0.040), u)
        return cp, R + Vector((0, 0, 0.006)), 40, 16.0, (R - cp).length
    if name == "D":
        cp = R + lerpv((0.58, -0.78, 0.56), (0.46, -0.84, 0.46), u)
        return cp, lerpv((0.08, -0.12, 0.03), (0.10, -0.16, 0.03), u), 28, 8.0, None
    if name == "E":
        cp = P_RAIN + lerpv((-0.040, -0.210, 0.030), (-0.030, -0.180, 0.036), u)
        return cp, P_RAIN + Vector((0, 0, 0.02)), 60, 22.0, None
    if name == "F":
        b = bird_pos(0, T)
        d = bird_pos(0, T + 0.02) - bird_pos(0, T - 0.02)
        d.z = 0
        d.normalize()
        side = Vector((-d.y, d.x, 0))
        cp = b + side * (0.075 - 0.012 * u) + Vector((0, 0, -0.012)) + d * 0.01
        return cp, b + d * 0.003, 85, 32.0, None
    if name == "G1":
        cp = P_HILL + lerpv((-0.055, -0.125, 0.014), (-0.035, -0.112, 0.012), u)
        return cp, P_HILL + Vector((0, 0, 0.010)), 50, 4.0, None
    if name == "G2":
        cp = P_WAVE + lerpv((0.055, -0.125, 0.012), (0.042, -0.104, 0.007), u)
        return cp, P_WAVE + Vector((0, 0.01, -0.006)), 60, 22.0, None
    if name == "H":
        c = Vector((R.x + 0.10, R.y - 0.14, 0.0))
        cp = c + lerpv((0.02, -0.06, 1.65), (0.015, -0.045, 1.25), u)
        return cp, c, 28, 11.0, None
    if name == "I":
        a = math.radians(-70 + 45 * u)
        cp = R + Vector((0.12 * math.cos(a), 0.12 * math.sin(a), 0.032 - 0.01 * u))
        return cp, R, 50, 3.5, None
    if name == "J":
        cp = lerpv((-0.47, -0.37, 0.072), (-0.41, -0.31, 0.066), u)
        return cp, lerpv((0.05, 0.35, 0.08), (0.06, 0.36, 0.08), u), 28, 8.0, None
    if name == "K1":
        cp = lerpv((0.16, -0.07, 0.19), (0.19, -0.03, 0.215), u)
        return cp, P_RAIN + Vector((0, 0, 0.05)), 35, 5.6, None
    if name == "K2":
        cp = BIRD_C + lerpv((-0.19, -0.17, 0.025), (-0.165, -0.15, 0.02), u)
        return cp, BIRD_C + Vector((0, 0, 0.004)), 50, 64.0, None
    if name == "L1":
        cp = lerpv((0.27, -0.86, 0.052), (0.15, -0.86, 0.048), v)
        return cp, Vector((-0.05, -0.45, 0.0)), 35, 14.0, None
    if name == "L2":
        cp = lerpv((-0.88, -1.38, 0.88), (-0.96, -1.50, 0.95), u)
        return cp, Vector((0.0, 0.0, 0.10)), 32, 11.0, None
    pp, pd = plane_pos(T), plane_dir(T)
    side = Vector((-pd.y, pd.x, 0.0))
    up = Vector((0, 0, 1))
    if name == "M1":
        cp = pp + side * (0.24 - 0.04 * u) + up * 0.015 - pd * 0.06
        return cp, pp + pd * 0.025, 50, 22.0, None
    if name == "M2":
        cp = pp + pd * 0.10 + side * (-0.085 + 0.010 * u) + up * (-0.026)
        return cp, pp + pd * 0.022 - side * 0.024 + up * (-0.010), 85, 32.0, None
    if name == "M3":
        cp = pp - pd * (0.36 - 0.06 * u) + up * 0.12 + side * 0.04
        return cp, pp, 50, 16.0, None
    if name == "N":
        cp = pp + pd * (0.30 - 0.05 * u) + side * 0.11 + up * 0.028
        return cp, pp + pd * 0.01, 50, 22.0, None
    if name == "O":
        a = pp - pd * 0.30 + up * 0.13
        cp = lerpv(a, (0.25, -2.7, 1.45), ease(v * 1.05) ** 1.4)
        ct = lerpv(pp, (0.0, 0.0, 0.16), ease(v) ** 1.6)
        lens = 45 - 12 * ease(v)
        return cp, ct, lens, 11.0, (pp - cp).length
    raise KeyError(name)


def shot_frames():
    return [(n, frame_of(a), frame_of(b) - 1) for n, a, b in SHOTS]


def shot_of(f):
    for n, f0, f1 in shot_frames():
        if f0 <= f <= f1:
            return n, f0, f1
    raise KeyError(f)


def animate_camera(cam):
    cam.rotation_mode = "QUATERNION"
    prevq = None
    for (name, a, b), (_, f0, f1) in zip(SHOTS, shot_frames()):
        dur = b - a
        for f in list(range(f0, f1 + 1)) + [f1 + 0.46]:
            T = f / FPS
            cp, ct, lens, fstop, fd = shot_state(name, T, T - a, dur)
            q = (ct - cp).normalized().to_track_quat("-Z", "Y")
            if prevq is not None and f != f0 and q.dot(prevq) < 0:
                q.negate()
            prevq = q
            cam.location = cp
            cam.rotation_quaternion = q
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cam.data.lens = lens
            cam.data.keyframe_insert("lens", frame=f)
            cam.data.dof.focus_distance = fd if fd else (ct - cp).length
            cam.data.dof.aperture_fstop = fstop
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


# ----------------------------------------------------------------------------------------------- build + render
def build():
    t0 = time.time()
    clear_scene()
    sc = bpy.context.scene
    sc.render.fps = FPS
    rng = np.random.default_rng(11)
    fx_group()
    build_lights()
    build_terrain(terrain_mat(), strata_mat())
    build_water(water_mat())
    G, T = scatter_world(rng)
    build_radar()
    build_plane()
    build_birds()
    rain = build_rain(rng, cloud=os.environ.get("SN_CLOUD", "1") != "0")
    build_echoes(G, T, rain, rng)
    shells = build_shells()
    animate_fx(shells)
    cam = link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
    cam.data.sensor_fit = "AUTO"
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.004
    cam.data.clip_end = 50.0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_blades = 7
    sc.camera = cam
    animate_camera(cam)
    print(f"built in {time.time() - t0:.1f}s")
    return {"cam": cam}


def setup_render(q, res=None, device="auto"):
    sc = bpy.context.scene
    samples, thr, pct = QUALITY[q]
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(res) if res else pct
    sc.render.fps = FPS
    cy = sc.cycles
    picked = None
    if device != "cpu":
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == backend]
                if devs:
                    for d in prefs.devices:
                        d.use = d.type == backend
                    picked = backend
                    break
            except Exception:
                pass
    cy.device = "GPU" if picked else "CPU"
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = thr
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 8, 2, 3
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 6, 8, 1
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.blur_glossy = 0.5
    try:
        cy.volume_step_rate = 4.0
        cy.volume_max_steps = 256
    except Exception:
        pass
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    try:
        sc.render.motion_blur_position = "START"
    except Exception:
        pass
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = os.environ.get("SN_LOOK", "AgX - Medium High Contrast")
    sc.view_settings.exposure = BASE_EXPOSURE
    if os.environ.get("SN_COMP", "1") != "0":
        setup_compositor(sc)
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 94
    print("device:", cy.device, picked, "samples", samples, "res", sc.render.resolution_percentage)


def _set(node, **kw):
    for k, v in kw.items():
        for name in (k, k.replace("_", " ").title()):
            if name in node.inputs:
                try:
                    node.inputs[name].default_value = v
                    break
                except Exception:
                    pass
            if hasattr(node, name):
                try:
                    setattr(node, name, v)
                    break
                except Exception:
                    pass


def setup_compositor(sc):
    """Bloom on the glows, a touch of chromatic dispersion at the edges."""
    try:
        sc.use_nodes = True
        nt = sc.node_tree
    except AttributeError:
        nt = None
    if nt is None:
        try:
            nt = bpy.data.node_groups.new("Comp", "CompositorNodeTree")
            sc.compositing_node_group = nt
            nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            out = nt.nodes.new("NodeGroupOutput")
        except Exception as e:
            print("compositor skipped:", e)
            return
    else:
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("CompositorNodeComposite")
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    _set(gl, glare_type="FOG_GLOW", quality="HIGH")
    _set(gl, threshold=0.9, size=8, mix=-0.6, strength=0.45, saturation=1.0)
    ld = nt.nodes.new("CompositorNodeLensdist")
    _set(ld, use_fit=False, use_jitter=False)
    _set(ld, distort=0.0, dispersion=0.008)
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], ld.inputs["Image"])
    nt.links.new(ld.outputs["Image"], out.inputs[0])


def render_frames(frames, out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    for f in frames:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"f_{f:04d}.jpg")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} shot {shot_of(f)[0]} {time.time() - t:.1f}s", flush=True)


def render_shot(name, out, lim=None):
    _, f0, f1 = [s for s in shot_frames() if s[0] == name][0]
    if lim:
        f0, f1 = max(f0, lim[0]), min(f1, lim[1])
        if f0 > f1:
            return
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    os.makedirs(out, exist_ok=True)
    sc.render.filepath = os.path.join(out, "f_####")
    sc.render.use_file_extension = True
    t = time.time()
    bpy.ops.render.render(animation=True)
    print(f"shot {name} frames {f0}-{f1} in {time.time() - t:.0f}s", flush=True)


def tracks(W, out):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    total = shot_frames()[-1][2] + 1
    pts = {"plane": [], "ant": []}
    psz = []
    for f in range(total):
        sc.frame_set(f)
        for k, v in (("plane", plane_pos(f / FPS)), ("ant", R)):
            c = world_to_camera_view(sc, W["cam"], v)
            pts[k].append([round(c.x, 4), round(1.0 - c.y, 4), 1 if c.z > 0 else 0])
        # the aircraft's on-screen size in px (nose to tail and wingtip to wingtip), for the lock brackets
        pp, pd = plane_pos(f / FPS), plane_dir(f / FPS)
        sd = Vector((-pd.y, pd.x, 0.0))
        q = [world_to_camera_view(sc, W["cam"], pp + v) for v in (pd * 0.045, -pd * 0.045, sd * 0.04, -sd * 0.04)]
        psz.append(round(max(math.hypot((q[0].x - q[1].x) * 1080, (q[0].y - q[1].y) * 1920),
                             math.hypot((q[2].x - q[3].x) * 1080, (q[2].y - q[3].y) * 1920)), 1))
    pts["psz"] = psz
    data = {"fps": FPS, "frames": total, "shots": {n: [a, b] for n, a, b in shot_frames()}, "pts": pts,
            "pulses": PULSES, "kill": KILL, "lock": LOCK_T}
    with open(out, "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("tracks:", out, total)


def main():
    a = get_args()
    a["out"] = os.path.abspath(a["out"])
    W = build()
    if a["mode"] == "tracks":
        tracks(W, a["out"])
        return
    if a["mode"] == "save":
        bpy.ops.wm.save_as_mainfile(filepath=a["out"])
        return
    setup_render(a["quality"], a["res"], a["device"])
    if a["mode"] == "render":
        names = [s[0] for s in SHOTS] if a["shot"] in (None, "all") else a["shot"].split(",")
        sc = bpy.context.scene
        sc.render.use_overwrite = False
        sc.render.use_placeholder = True
        lim = tuple(int(v) for v in a["frames"].split("-")) if a["frames"] else None
        for n in names:
            render_shot(n, a["out"], lim)
    else:
        frames = []
        for part in (a["frames"] or "30").split(","):
            if "-" in part:
                x, y = part.split("-")
                frames += list(range(int(x), int(y) + 1))
            else:
                frames.append(int(part))
        render_frames(frames, a["out"])


if __name__ == "__main__":
    main()
