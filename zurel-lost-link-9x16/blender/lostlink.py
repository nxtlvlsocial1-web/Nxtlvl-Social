"""ZUREL reel 3 "Lost link": the whole 3D world and every shot, built procedurally in Blender (4.5 LTS or 5.x).

Run with Blender in the background:

  blender -b --factory-startup -P blender/lostlink.py -- --mode render --shot E --quality final --out plates
  blender -b --factory-startup -P blender/lostlink.py -- --mode still --frames 30,400 --quality preview --out stills
  blender -b --factory-startup -P blender/lostlink.py -- --mode tracks --out build/tracks.json
  blender -b --factory-startup -P blender/lostlink.py -- --mode save --out scene.blend

or with the bpy module (python3 blender/lostlink.py -- ...). Frame f is film time f/FPS s (35 fps). Shots are cut in SHOTS; the
drone, its props and the camera are keyed on every frame from the shot functions, with an extra key just after each
shot's last frame so motion blur never smears across a cut. `tracks` writes where the drone's antenna, the home pad and
the controller's antenna sit on screen on every frame, for the HyperFrames overlays (link line, HOME pin, rings).
Educational and generic: no real aircraft, controller or product is modelled.
"""
import json
import math
import os
import random
import sys
import time

import bpy  # noqa: I001  (bpy first: the pip module provides bmesh and mathutils)
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FPS = int(os.environ.get("LL_FPS", "35"))
END_T = 45.70  # the 3D film ends here; the end card follows in HyperFrames

# shot name, start s, end s
SHOTS = [("A", 0.00, 2.00), ("B", 2.00, 4.30), ("C", 4.30, 6.55), ("D", 6.55, 10.60), ("E", 10.60, 17.05),
         ("F", 17.05, 23.85), ("G", 23.85, 26.45), ("H", 26.45, 30.05), ("I", 30.05, 35.00),
         ("J", 35.00, 38.55), ("K", 38.55, END_T)]
SUN_EL = {"D": 16.0, "K": 12.0}  # degrees; the rest 9
SUN_AZ = Vector((0.50, 0.866, 0.0)).normalized()  # toward the sun: low in the north-east, just right of home
EXPOSURE = {"A": 0.15, "F": 0.25, "H": 0.2, "K": 0.35}
BG_STRENGTH = float(os.environ.get("LL_SKY", "0.16"))
BASE_EXPOSURE = float(os.environ.get("LL_EXPOSURE", "0.7"))
LOOK = os.environ.get("LL_LOOK", "AgX - Medium High Contrast")
QUALITY = {  # samples, adaptive threshold, resolution %
    "draft": (8, 0.1, 25),
    "preview": (20, 0.05, 50),
    "final": (int(os.environ.get("LL_SAMPLES", "14")), 0.03, 100),
}


# ----------------------------------------------------------------------------------------------- arguments
def get_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {"mode": "still", "quality": "preview", "shot": None, "frames": None, "out": os.path.join(HERE, "out"),
         "res": None, "device": "auto"}
    i = 0
    while i < len(argv):
        k = argv[i].lstrip("-")
        a[k] = argv[i + 1]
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


def river_y(x):
    return 25.0 * np.sin(x / 180.0) + 8.0 * np.sin(x / 67.0 + 1.3)


HXY = (40.0, 300.0)  # the launch pad (home), up on the north side of the valley


def ground(x, y, flatten=True):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    d = np.abs(y - river_y(x))
    bank = sstep(10.0, 26.0, d)
    h = -1.6 * (1 - bank) + bank * (1.2 + 0.012 * np.maximum(d - 26.0, 0.0))
    h = h + 125.0 * sstep(170.0, 760.0, d) * (0.6 + 0.8 * fbm(x / 620.0, y / 620.0, 4, 11))
    h = h + (16.0 * fbm(x / 190.0, y / 190.0, 5, 23) - 8.0) * sstep(110.0, 360.0, d)
    h = h + 0.7 * (fbm(x / 26.0, y / 26.0, 3, 31) - 0.5) * bank
    if flatten:
        hp = float(ground(HXY[0], HXY[1], False))
        w = sstep(30.0, 110.0, np.hypot(x - HXY[0], y - HXY[1]))
        h = hp + (h - hp) * w
    return h


# ----------------------------------------------------------------------------------------------- key places
HZ = float(ground(*HXY))
H = Vector((HXY[0], HXY[1], HZ))
PAD_TOP = HZ + 0.026
P0 = Vector((-60.0, 50.0, 18.0))  # where the link drops: hovering 18 m over the river bank
LINE_Y = 63.0  # the power line runs along the valley here
HEDGE = (69.0, 79.0)  # a hedgerow of tall trees just beyond it
_dh = Vector((H.x - P0.x, H.y - P0.y, 0.0))
DIST_HOME = _dh.length
DIRH = _dh.normalized()
PERP = Vector((-DIRH.y, DIRH.x, 0.0))
PSI0 = math.pi  # survey heading (down the valley)
PSIH = math.atan2(DIRH.y, DIRH.x)
CASE = H + PERP * 2.6 - DIRH * 0.4
CASE.z = float(ground(CASE.x, CASE.y))
SAFE_Z = 50.0
F_CAM = P0 - DIRH * 5.5 + PERP * 1.8 + Vector((0, 0, -4.2))  # shot F: from behind and below, toward the wires
ON_PAD = PAD_TOP + 0.088


# ----------------------------------------------------------------------------------------------- scene helpers
def clear_scene():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.lights, bpy.data.cameras,
                 bpy.data.images):
        for b in list(coll):
            coll.remove(b)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh_obj(name, V, F, col=None, smooth=True, mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(V, dtype=float).tolist(), [], np.asarray(F, dtype=int).tolist())
    me.update()
    if col is not None:
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        c = np.ones((len(V), 4), dtype=np.float32)
        c[:, :3] = col
        at.data.foreach_set("color", c.ravel())
    if smooth:
        try:
            me.shade_smooth()
        except AttributeError:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    if mat:
        me.materials.append(mat)
    return link(o)


def bm_to_arrays(bm):
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    V = np.array([v.co[:] for v in bm.verts], dtype=float)
    F = np.array([[v.index for v in f.verts] for f in bm.faces], dtype=int)
    return V, F


def bm_obj(name, bm, mat=None, smooth=True, parent=None, mods=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        try:
            me.shade_smooth()
        except AttributeError:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    if parent:
        o.parent = parent
    for kind, kw in (mods or []):
        m = o.modifiers.new(kind, kind)
        for k, v in kw.items():
            setattr(m, k, v)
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


def beam_rot(a, b):
    d = Vector(b) - Vector(a)
    return d.length, (Vector(a) + Vector(b)) / 2, d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()


def beam(bm, a, b, r, seg=6):
    L, mid, rot = beam_rot(a, b)
    cyl(bm, r, L, mid, rot, seg)


# ----------------------------------------------------------------------------------------------- materials
def inp(node, name, kind=None):
    for s in node.inputs:
        if s.name == name and (kind is None or s.type == kind):
            return s
    raise KeyError(name)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree


def N(nt, kind, loc=(0, 0), **vals):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in vals.items():
        try:
            n.inputs[k].default_value = v
        except (KeyError, TypeError):
            setattr(n, k, v)
    return n


def L(nt, a, b):
    nt.links.new(a, b)


def mixc(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    for s, v in ((inp(n, "Factor", "VALUE"), fac), (inp(n, "A", "RGBA"), a), (inp(n, "B", "RGBA"), b)):
        if isinstance(v, bpy.types.NodeSocket):
            L(nt, v, s)
        else:
            s.default_value = v
    return [o for o in n.outputs if o.type == "RGBA"][0]


def math_node(nt, op, a, b=None, clamp=False):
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


def ramp(nt, fac, stops):
    n = nt.nodes.new("ShaderNodeValToRGB")
    els = n.color_ramp.elements
    while len(els) > 2:
        els.remove(els[-1])
    for i, (p, c) in enumerate(stops):
        e = els[i] if i < 2 else els.new(p)
        e.position = p
        e.color = (*c, 1.0)
    L(nt, fac, n.inputs[0])
    return n.outputs[0]


def principled(nt, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, coat=0.0, emit=None, es=0.0):
    p = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    if isinstance(base, bpy.types.NodeSocket):
        L(nt, base, p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (*base, 1.0)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    if emit is not None:
        if isinstance(emit, bpy.types.NodeSocket):
            L(nt, emit, p.inputs["Emission Color"])
        else:
            p.inputs["Emission Color"].default_value = (*emit, 1.0)
        p.inputs["Emission Strength"].default_value = es
    return p


def simple_mat(name, base, rough=0.5, metal=0.0, coat=0.0, emit=None, es=0.0):
    m, nt = new_mat(name)
    principled(nt, base, rough, metal, coat, emit, es)
    return m


HAZE = {}


def add_haze(m, k=1 / 2600.0, maxf=0.8):
    """Aerial perspective: blend toward a haze colour with distance, warmer toward the sun."""
    nt = m.node_tree
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    src = out.inputs["Surface"].links[0].from_socket
    cam = N(nt, "ShaderNodeCameraData", (-200, -400))
    geo = N(nt, "ShaderNodeNewGeometry", (-200, -600))
    x = math_node(nt, "MULTIPLY", cam.outputs["View Distance"], k)
    x = math_node(nt, "MULTIPLY", x, -1.0)
    x = math_node(nt, "EXPONENT", x)
    fac = math_node(nt, "SUBTRACT", 1.0, x)
    fac = math_node(nt, "MULTIPLY", fac, maxf, clamp=True)
    # the haze takes the colour of the sky just above the horizon in the direction we look, so far hills melt into it
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(nt, geo.outputs["Incoming"], sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    L(nt, math_node(nt, "MULTIPLY", sep.outputs["X"], -1.0), comb.inputs[0])
    L(nt, math_node(nt, "MULTIPLY", sep.outputs["Y"], -1.0), comb.inputs[1])
    comb.inputs[2].default_value = 0.05
    sky = nt.nodes.new("ShaderNodeTexSky")
    HAZE.setdefault("sky", []).append(sky)
    L(nt, comb.outputs[0], sky.inputs[0])
    em = N(nt, "ShaderNodeEmission")
    L(nt, sky.outputs[0], em.inputs["Color"])
    strength = N(nt, "ShaderNodeValue")
    HAZE.setdefault("strength", []).append(strength)
    L(nt, strength.outputs[0], em.inputs["Strength"])
    mix = N(nt, "ShaderNodeMixShader")
    L(nt, fac, mix.inputs[0])
    L(nt, src, mix.inputs[1])
    L(nt, em.outputs[0], mix.inputs[2])
    L(nt, mix.outputs[0], out.inputs["Surface"])


def set_haze(world_sky, strength):
    for n in HAZE.get("sky", []):
        for k in ("sky_type", "sun_disc", "sun_elevation", "sun_rotation", "altitude", "air_density",
                  "dust_density", "aerosol_density", "ozone_density"):
            if hasattr(world_sky, k):
                try:
                    setattr(n, k, getattr(world_sky, k))
                except (AttributeError, TypeError):
                    pass
    for n in HAZE.get("strength", []):
        n.outputs[0].default_value = strength


def terrain_mat():
    m, nt = new_mat("Terrain")
    geo = N(nt, "ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    n1 = N(nt, "ShaderNodeTexNoise", Scale=0.018, Detail=6.0, Roughness=0.6)
    L(nt, pos, n1.inputs["Vector"])
    n2 = N(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=4.0, Roughness=0.55)
    L(nt, pos, n2.inputs["Vector"])
    n3 = N(nt, "ShaderNodeTexNoise", Scale=2.6, Detail=3.0)
    L(nt, pos, n3.inputs["Vector"])
    g = ramp(nt, n1.outputs["Fac"], [(0.32, (0.045, 0.085, 0.020)), (0.5, (0.080, 0.120, 0.030)),
                                      (0.66, (0.150, 0.140, 0.045))])
    g = mixc(nt, math_node(nt, "MULTIPLY", n2.outputs["Fac"], 0.55), g, (0.13, 0.12, 0.05, 1))
    g = mixc(nt, math_node(nt, "MULTIPLY", n3.outputs["Fac"], 0.35), g, (0.025, 0.05, 0.015, 1))
    sep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, geo.outputs["Normal"], sep.inputs[0])
    rock = math_node(nt, "SUBTRACT", 1.0, sep.outputs["Z"])
    rock = math_node(nt, "MULTIPLY", rock, 7.0, clamp=True)
    g = mixc(nt, rock, g, (0.13, 0.115, 0.095, 1))
    sp = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, pos, sp.inputs[0])
    mud = math_node(nt, "SUBTRACT", 1.3, sp.outputs["Z"])
    mud = math_node(nt, "MULTIPLY", mud, 0.8, clamp=True)
    g = mixc(nt, mud, g, (0.07, 0.06, 0.045, 1))
    # realism: field-sized patches of dry and lush grass, mown stripes of tone, clumps and bare soil specks
    patch = N(nt, "ShaderNodeTexNoise", Scale=0.0045, Detail=3.0, Roughness=0.5)
    L(nt, pos, patch.inputs["Vector"])
    pf = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", patch.outputs["Fac"], 0.42), 3.2, clamp=True)
    g = mixc(nt, math_node(nt, "MULTIPLY", pf, 0.6), g, (0.12, 0.115, 0.045, 1))
    meadow = N(nt, "ShaderNodeTexNoise", Scale=0.011, Detail=2.0)
    L(nt, pos, meadow.inputs["Vector"])
    mf = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", meadow.outputs["Fac"], 0.55), 4.0, clamp=True)
    g = mixc(nt, math_node(nt, "MULTIPLY", mf, 0.7), g, (0.035, 0.07, 0.018, 1))
    clump = N(nt, "ShaderNodeTexVoronoi", Scale=1.3)
    L(nt, pos, clump.inputs["Vector"])
    cf = math_node(nt, "MULTIPLY", clump.outputs["Distance"], 0.9, clamp=True)
    g = mixc(nt, math_node(nt, "MULTIPLY", cf, 0.45), g, (0.03, 0.05, 0.012, 1))
    blade = N(nt, "ShaderNodeTexNoise", Scale=22.0, Detail=8.0, Roughness=0.75)
    L(nt, pos, blade.inputs["Vector"])
    bf = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", blade.outputs["Fac"], 0.35), 1.6, clamp=True)
    g = mixc(nt, math_node(nt, "MULTIPLY", bf, 0.45), g, (0.10, 0.115, 0.04, 1))
    soil = N(nt, "ShaderNodeTexNoise", Scale=5.0, Detail=4.0)
    L(nt, pos, soil.inputs["Vector"])
    sf = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", soil.outputs["Fac"], 0.66), 8.0, clamp=True)
    g = mixc(nt, sf, g, (0.075, 0.06, 0.045, 1))
    b1 = N(nt, "ShaderNodeBump", Strength=0.35, Distance=0.2)
    L(nt, n3.outputs["Fac"], b1.inputs["Height"])
    nb = N(nt, "ShaderNodeTexNoise", Scale=38.0, Detail=2.0)
    L(nt, pos, nb.inputs["Vector"])
    b2 = N(nt, "ShaderNodeBump", Strength=0.25, Distance=0.03)
    L(nt, nb.outputs["Fac"], b2.inputs["Height"])
    L(nt, b1.outputs["Normal"], b2.inputs["Normal"])
    b3 = N(nt, "ShaderNodeBump", Strength=0.45, Distance=0.02)
    L(nt, blade.outputs["Fac"], b3.inputs["Height"])
    L(nt, b2.outputs["Normal"], b3.inputs["Normal"])
    b4 = N(nt, "ShaderNodeBump", Strength=0.3, Distance=0.12)
    L(nt, clump.outputs["Distance"], b4.inputs["Height"])
    L(nt, b3.outputs["Normal"], b4.inputs["Normal"])
    b2 = b4
    p = principled(nt, g, 0.85)
    L(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", blade.outputs["Fac"], 0.25), 0.72), p.inputs["Roughness"])
    p.inputs["Specular IOR Level"].default_value = 0.22  # no sheen off the grass when looking into the sun
    L(nt, b2.outputs["Normal"], p.inputs["Normal"])
    add_haze(m)
    return m


def water_mat():
    m, nt = new_mat("Water")
    geo = N(nt, "ShaderNodeNewGeometry")
    n = N(nt, "ShaderNodeTexNoise", Scale=0.45, Detail=5.0, Roughness=0.55)
    mp = N(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.25, 1.0, 1.0)
    L(nt, geo.outputs["Position"], mp.inputs["Vector"])
    L(nt, mp.outputs[0], n.inputs["Vector"])
    b = N(nt, "ShaderNodeBump", Strength=0.12, Distance=0.05)
    L(nt, n.outputs["Fac"], b.inputs["Height"])
    p = principled(nt, (0.012, 0.026, 0.024), 0.035)
    p.inputs["IOR"].default_value = 1.33
    L(nt, b.outputs["Normal"], p.inputs["Normal"])
    add_haze(m)
    return m


def foliage_mat(name="Foliage", haze=True):
    m, nt = new_mat(name)
    at = N(nt, "ShaderNodeAttribute")
    at.attribute_name = "Col"
    geo = N(nt, "ShaderNodeNewGeometry")
    n = N(nt, "ShaderNodeTexNoise", Scale=1.6, Detail=4.0)
    L(nt, geo.outputs["Position"], n.inputs["Vector"])
    c = mixc(nt, math_node(nt, "MULTIPLY", n.outputs["Fac"], 0.5), at.outputs["Color"], (0.02, 0.03, 0.01, 1))
    # leafy breakup: cell-shaped clusters, darker in the gaps between them, so far crowns read as foliage, not clay
    vo = N(nt, "ShaderNodeTexVoronoi", Scale=2.4)
    L(nt, geo.outputs["Position"], vo.inputs["Vector"])
    vf = vo.outputs["Distance"]
    gap = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", vf, 0.35), 1.8, clamp=True)
    c = mixc(nt, math_node(nt, "MULTIPLY", gap, 0.7), c, (0.006, 0.01, 0.004, 1))
    fine = N(nt, "ShaderNodeTexNoise", Scale=9.0, Detail=6.0, Roughness=0.7)
    L(nt, geo.outputs["Position"], fine.inputs["Vector"])
    p = principled(nt, c, 0.62)
    b = N(nt, "ShaderNodeBump", Strength=0.6, Distance=0.3)
    L(nt, n.outputs["Fac"], b.inputs["Height"])
    b2 = N(nt, "ShaderNodeBump", Strength=0.9, Distance=0.25)
    L(nt, math_node(nt, "MULTIPLY", vf, -1.0), b2.inputs["Height"])
    L(nt, b.outputs["Normal"], b2.inputs["Normal"])
    b3 = N(nt, "ShaderNodeBump", Strength=0.6, Distance=0.05)
    L(nt, fine.outputs["Fac"], b3.inputs["Height"])
    L(nt, b2.outputs["Normal"], b3.inputs["Normal"])
    L(nt, b3.outputs["Normal"], p.inputs["Normal"])
    tr = N(nt, "ShaderNodeBsdfTranslucent")
    bright = nt.nodes.new("ShaderNodeMix")
    bright.data_type = "RGBA"
    bright.blend_type = "MULTIPLY"
    inp(bright, "Factor", "VALUE").default_value = 1.0
    L(nt, at.outputs["Color"], inp(bright, "A", "RGBA"))
    inp(bright, "B", "RGBA").default_value = (0.9, 1.05, 0.45, 1)
    L(nt, [o for o in bright.outputs if o.type == "RGBA"][0], tr.inputs["Color"])
    mx = N(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.2
    out = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]
    L(nt, p.outputs[0], mx.inputs[1])
    L(nt, tr.outputs[0], mx.inputs[2])
    L(nt, mx.outputs[0], out.inputs["Surface"])
    if haze:
        add_haze(m)
    return m


def image_mat(name, path, rough=0.4, emit=0.0, coat=0.0):
    m, nt = new_mat(name)
    tex = N(nt, "ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    p = principled(nt, (0.01, 0.01, 0.01), rough, coat=coat)
    if emit:
        L(nt, tex.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    else:
        L(nt, tex.outputs["Color"], p.inputs["Base Color"])
    return m, tex


# ----------------------------------------------------------------------------------------------- world
def build_world():
    w = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    sky = N(nt, "ShaderNodeTexSky")
    for t in ("NISHITA", "SINGLE_SCATTERING"):
        try:
            sky.sky_type = t
            break
        except TypeError:
            pass
    sky.sun_disc = False
    sky.altitude = 60.0
    sky.air_density = float(os.environ.get("LL_AIR", "2.6"))
    try:
        sky.dust_density = float(os.environ.get("LL_DUST", "5.0"))
    except AttributeError:
        pass
    try:
        sky.aerosol_density = float(os.environ.get("LL_DUST", "5.0"))
    except AttributeError:
        pass
    bg = N(nt, "ShaderNodeBackground")
    bg.inputs["Strength"].default_value = BG_STRENGTH
    out = N(nt, "ShaderNodeOutputWorld")
    L(nt, sky.outputs[0], bg.inputs[0])
    L(nt, bg.outputs[0], out.inputs[0])
    return sky, bg


def set_sun(sun, sky, el_deg):
    el = math.radians(el_deg)
    v = Vector((SUN_AZ.x * math.cos(el), SUN_AZ.y * math.cos(el), math.sin(el)))
    sun.rotation_mode = "QUATERNION"
    sun.rotation_quaternion = (-v).to_track_quat("-Z", "Y")
    sky.sun_elevation = math.radians(max(1.5, el_deg - 4.0))  # the sky a touch lower: a deeper glow
    # Blender's sky: rotation 0 puts the sun toward +Y and positive turns it clockwise seen from above (measured)
    sky.sun_rotation = math.pi / 2 - math.atan2(v.y, v.x)
    warm = max(0.0, min(1.0, (el_deg - 2.0) / 16.0))
    sun.data.color = (1.0, 0.44 + 0.22 * warm, 0.15 + 0.25 * warm)
    sun.data.energy = float(os.environ.get("LL_SUN", "8.0")) + 1.5 * warm
    set_haze(sky, BG_STRENGTH * 1.05)
    return v


def build_terrain(mat):
    xs = np.arange(-1400.0, 2400.0 + 0.1, 5.0)
    ys = np.arange(-1500.0, 1500.0 + 0.1, 5.0)
    X, Y = np.meshgrid(xs, ys)
    Z = ground(X, Y)
    nx, ny = len(xs), len(ys)
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    F = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
    o = mesh_obj("Terrain", V, F, mat=mat)
    if LEAVES:
        Xr, Yr = X.ravel(), Y.ravel()
        a, b = np.array((P0.x, P0.y)), np.array((H.x, H.y))
        ab = b - a
        t = np.clip(((Xr - a[0]) * ab[0] + (Yr - a[1]) * ab[1]) / ab.dot(ab), 0, 1)
        dl = np.hypot(Xr - (a[0] + t * ab[0]), Yr - (a[1] + t * ab[1]))
        dr = np.abs(Yr - river_y(Xr))
        patchy = fbm(Xr / 60.0, Yr / 60.0, 3, 91)
        w = (1.0 - sstep(250.0, 900.0, dl)) * sstep(30.0, 45.0, dr) * sstep(0.45, 0.62, patchy)
        w *= sstep(55.0, 75.0, np.hypot(Xr - H.x, Yr - H.y))  # the field round the pad stays open
        rel_x, rel_y = Xr - H.x, Yr - H.y  # and so do the K pull-back corridor and the look toward the drone in J
        aa = rel_x * DIRH.x + rel_y * DIRH.y
        bb = rel_x * PERP.x + rel_y * PERP.y
        w *= 1.0 - ((aa > -40) & (aa < 160) & (np.abs(bb + 0.33 * np.maximum(aa, 0)) < 45)).astype(float)
        at = o.data.attributes.new("shrubd", "FLOAT", "POINT")
        at.data.foreach_set("value", w.astype(np.float32))
        col = np.stack([0.045 + 0.05 * patchy, 0.075 + 0.03 * patchy, 0.02 + 0.0 * patchy], 1)
        ca = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        c4 = np.ones((len(V), 4), np.float32)
        c4[:, :3] = col
        ca.data.foreach_set("color", c4.ravel())
        shrubs(o)
    return o


SHRUB_DENSITY = float(os.environ.get("LL_SHRUBS", "0.05"))  # shrubs per m2 where shrubd is 1


def shrubs(terrain):
    """Low scrub and bushes on the slopes: big leaf clumps scattered as instances, so the hills read as vegetation."""
    clump = bpy.data.objects.get("LeafClump") or leaf_clump_mesh()
    ng = bpy.data.node_groups.new("Shrubs", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd, lk = ng.nodes, ng.links
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    att = nd.new("GeometryNodeInputNamedAttribute")
    att.data_type = "FLOAT"
    att.inputs["Name"].default_value = "shrubd"
    mul = nd.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = SHRUB_DENSITY
    lk.new(_sock(att, "Attribute", "VALUE", True), mul.inputs[0])
    dist = nd.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "RANDOM"
    dist.inputs["Seed"].default_value = 21
    lk.new(gi.outputs[0], dist.inputs["Mesh"])
    lk.new(mul.outputs[0], dist.inputs["Density"])
    oi = nd.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = clump
    rv = nd.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    _sock(rv, "Min", "VECTOR").default_value = (-0.3, -0.3, 0.0)
    _sock(rv, "Max", "VECTOR").default_value = (0.3, 0.3, 6.283)
    rs = nd.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT_VECTOR"
    _sock(rs, "Min", "VECTOR").default_value = (3.5, 3.5, 2.2)
    _sock(rs, "Max", "VECTOR").default_value = (8.0, 8.0, 4.5)
    _sock(rs, "Seed", "INT").default_value = 5
    iop = nd.new("GeometryNodeInstanceOnPoints")
    lk.new(dist.outputs["Points"], iop.inputs["Points"])
    lk.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    lk.new(_sock(rv, "Value", "VECTOR", True), iop.inputs["Rotation"])
    lk.new(_sock(rs, "Value", "VECTOR", True), iop.inputs["Scale"])
    join = nd.new("GeometryNodeJoinGeometry")
    lk.new(iop.outputs["Instances"], join.inputs[0])
    lk.new(gi.outputs[0], join.inputs[0])
    lk.new(join.outputs[0], go.inputs[0])
    mod = terrain.modifiers.new("Shrubs", "NODES")
    mod.node_group = ng


def build_water(mat):
    xs = np.arange(-1400.0, 2400.0 + 0.1, 3.0)
    ry = river_y(xs)
    ws = np.linspace(-24.0, 24.0, 9)
    V = np.array([[x, r + w, 0.0] for x, r in zip(xs, ry) for w in ws])
    n = len(ws)
    F = [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(len(xs) - 1)
         for j in range(n - 1)]
    return mesh_obj("Water", V, F, mat=mat)


def tree_templates():
    rnd = random.Random(5)
    out = []
    # conifer: trunk and three cones, height 13.5
    bm = bmesh.new()
    cyl(bm, 0.28, 3.0, (0, 0, 1.5), seg=7)
    ntr = len(bm.verts)
    for r, z0, z1 in ((2.3, 1.8, 8.2), (1.75, 4.8, 11.0), (1.15, 7.8, 13.5)):
        cyl(bm, r, z1 - z0, (0, 0, (z0 + z1) / 2), seg=9, r2=0.0)
    V, F = bm_to_arrays(bm)
    bm.free()
    trunk = np.zeros(len(V), bool)
    trunk[:ntr] = True
    out.append((V, F, trunk, 13.5))
    # broadleaf: trunk and lumpy crown, height ~11
    for variant in range(2):
        bm = bmesh.new()
        cyl(bm, 0.32, 5.6, (0, 0, 2.8), seg=7)
        ntr = len(bm.verts)
        lumps = 6 if variant == 0 else 4
        for i in range(lumps):
            a = rnd.uniform(0, 6.28)
            rr = rnd.uniform(0.6, 1.8) if variant == 0 else rnd.uniform(0.2, 0.7)
            z = rnd.uniform(6.2, 9.0) if variant == 0 else rnd.uniform(6.0, 13.0)
            s = rnd.uniform(2.0, 3.0) if variant == 0 else rnd.uniform(1.3, 1.8)
            m = Matrix.Translation((rr * math.cos(a), rr * math.sin(a), z))
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=s, matrix=m)
        for v in bm.verts[ntr:]:
            n = math.sin(v.co.x * 2.1 + v.co.z * 1.3) * math.cos(v.co.y * 1.9 - v.co.z * 0.7)
            v.co.x *= 1.0 + 0.10 * n
            v.co.y *= 1.0 + 0.10 * n
            v.co.z += 0.35 * n
            x, y, z = v.co  # small leafy knobs so the outline is ragged, not a smooth ball
            k = 0.5 * math.sin(x * 4.7 + y * 3.1) * math.sin(y * 5.3 - z * 4.1) + 0.3 * math.sin(x * 9.1 - z * 7.7 + y * 2.3)
            c = Vector((x, y, z - 7.5))
            if c.length > 0:
                v.co += c.normalized() * 0.32 * k
        V, F = bm_to_arrays(bm)
        bm.free()
        trunk = np.zeros(len(V), bool)
        trunk[:ntr] = True
        out.append((V, F, trunk, 11.5 if variant == 0 else 15.5))
    # close-up versions for the hedgerow (kinds 3 and 4): more, finer lumps, branches, a rougher silhouette
    for variant in range(2):
        bm = bmesh.new()
        cyl(bm, 0.34, 6.0, (0, 0, 3.0), seg=10, r2=0.22)
        for i in range(4):
            a = i * 1.57 + rnd.uniform(-0.3, 0.3)
            beam(bm, (0, 0, 4.2 + i * 0.6), (2.2 * math.cos(a), 2.2 * math.sin(a), 7.4 + i * 0.5), 0.12, 7)
        ntr = len(bm.verts)
        lumps = 14 if variant == 0 else 10
        for i in range(lumps):
            a = rnd.uniform(0, 6.28)
            if variant == 0:
                rr, z, s = rnd.uniform(0.5, 3.0), rnd.uniform(6.0, 10.5), rnd.uniform(1.4, 2.4)
            else:
                rr, z, s = rnd.uniform(0.1, 0.9), rnd.uniform(5.5, 15.0), rnd.uniform(1.0, 1.6)
            m = Matrix.Translation((rr * math.cos(a), rr * math.sin(a), z))
            bmesh.ops.create_icosphere(bm, subdivisions=3, radius=s, matrix=m)
        for v in bm.verts[ntr:]:
            x, y, z = v.co
            n = (0.55 * math.sin(x * 2.3 + z * 1.7) * math.cos(y * 2.1 - z * 0.9)
                 + 0.30 * math.sin(x * 5.9 - y * 4.7 + z * 3.1) + 0.15 * math.sin(x * 11.3 + y * 9.7 - z * 8.3))
            c = Vector((x, y, z - (8.0 if variant == 0 else 10.0)))
            c.z *= 0.5
            v.co += c.normalized() * 0.42 * n if c.length > 0 else Vector()
        V, F = bm_to_arrays(bm)
        bm.free()
        trunk = np.zeros(len(V), bool)
        trunk[:ntr] = True
        out.append((V, F, trunk, 12.5 if variant == 0 else 16.5))
    return out


CANOPY = np.array([(0.040, 0.085, 0.020), (0.062, 0.100, 0.024), (0.085, 0.110, 0.028), (0.045, 0.070, 0.022),
                   (0.120, 0.105, 0.030), (0.030, 0.060, 0.020)])
TRUNK = np.array((0.055, 0.042, 0.032))


def place_trees(rng):
    pts = []  # (x, y, kind, height, color index)
    xs = rng.uniform(-1400, 2400, 26000)
    ys = rng.uniform(-1500, 1500, 26000)
    d = np.abs(ys - river_y(xs))
    mask = fbm(xs / 240.0, ys / 240.0, 4, 77)
    keep = ((d > 150) & (mask > 0.44 - 0.06 * sstep(250, 700, d))) | ((d > 26) & (d < 90) & (mask > 0.56))
    keep &= rng.uniform(0, 1, len(xs)) < float(os.environ.get("LL_TREES", "0.8"))
    for x, y in zip(xs[keep], ys[keep]):
        kind = 0 if rng.uniform() < 0.45 + 0.3 * sstep(300, 800, abs(y - river_y(x))) else (1 if rng.uniform() < 0.8 else 2)
        pts.append((x, y, kind, rng.uniform(10, 20), rng.integers(0, len(CANOPY))))
    x = -260.0
    while x < 160.0:  # the hedgerow beyond the power line: in the way
        x += rng.uniform(5.0, 9.5)
        if rng.uniform() < 0.12:
            x += rng.uniform(6, 14)
            continue
        pts.append((x, rng.uniform(*HEDGE), 3 if rng.uniform() < 0.6 else 4, rng.uniform(15.5, 23.0),
                    rng.integers(0, 4)))
    out = []
    cam_f = F_CAM
    for x, y, kind, hgt, ci in pts:
        v = Vector((x, y, 0))
        if (v - Vector((H.x, H.y, 0))).length < 52:
            continue
        if (v - Vector((P0.x, P0.y, 0))).length < 16 or (v - Vector((cam_f.x, cam_f.y, 0))).length < 7:
            continue
        if kind < 3 and abs(y - LINE_Y) < 22 and -330 < x < 220:  # only the hedgerow near the line
            continue
        rel = v - Vector((H.x, H.y, 0))  # keep the pull-back corridor (shot K) and the look toward the drone (J) clear
        a, b = rel.dot(DIRH), rel.dot(PERP)
        if 0 < a < 150 and abs(b + 0.33 * a) < 30:
            continue
        if -70 < a < 0 and abs(b) < 18:
            continue
        if abs(y - river_y(x)) < 16:
            continue
        out.append((x, y, kind, hgt, ci))
    return out


def build_trees(mat, rng):
    temps = tree_templates()
    pts = place_trees(rng)
    Vs, Fs, Cs, Ds = [], [], [], []
    off = 0
    for x, y, kind, hgt, ci in pts:
        V, F, trunk, th = temps[kind]
        s = hgt / th
        sx = s * rng.uniform(0.85, 1.15)
        a = rng.uniform(0, 6.283)
        ca, sa = math.cos(a), math.sin(a)
        P = V.copy()
        P[:, 0], P[:, 1] = (V[:, 0] * ca - V[:, 1] * sa) * sx, (V[:, 0] * sa + V[:, 1] * ca) * sx
        P[:, 2] = V[:, 2] * s
        P += (x, y, float(ground(x, y)) - 0.4)
        c = np.where(trunk[:, None], TRUNK, CANOPY[ci] * rng.uniform(0.8, 1.25))
        Vs.append(P)
        Fs.append(F + off)
        Cs.append(c)
        Ds.append(np.where(trunk, 0.0, leaf_weight(x, y, kind)))
        off += len(V)
    o = mesh_obj("Trees", np.concatenate(Vs), np.concatenate(Fs), col=np.concatenate(Cs), mat=mat)
    if LEAVES:
        at = o.data.attributes.new("leafd", "FLOAT", "POINT")
        at.data.foreach_set("value", np.concatenate(Ds).astype(np.float32))
        leaf_clumps(o)
    return o, len(pts)


LEAVES = os.environ.get("LL_LEAVES", "1") != "0"
LEAF_DENSITY = float(os.environ.get("LL_LEAF_DENSITY", "0.8"))  # clumps per m2 of crown surface, near the action


def leaf_weight(x, y, kind):
    """How densely leaf clumps cover this tree's crown: full near the flight path, thinning out, none far away."""
    a, b = Vector((P0.x, P0.y, 0)), Vector((H.x, H.y, 0))
    v = Vector((x, y, 0))
    t = max(0.0, min(1.0, (v - a).dot(b - a) / (b - a).length_squared))
    d = (v - a.lerp(b, t)).length
    if kind >= 3:
        return 1.0
    return float(1.0 - 0.9 * sstep(150.0, 500.0, d)) * float(d < 1000.0)


def leaf_mat():
    m, nt = new_mat("Leaves")
    at = N(nt, "ShaderNodeAttribute")
    at.attribute_type = "INSTANCER"
    at.attribute_name = "Col"
    oi = N(nt, "ShaderNodeObjectInfo")
    geo = N(nt, "ShaderNodeNewGeometry")
    jit = math_node(nt, "ADD", math_node(nt, "MULTIPLY", oi.outputs["Random"], 0.55), 0.75)
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.blend_type = "MULTIPLY"
    inp(base, "Factor", "VALUE").default_value = 1.0
    L(nt, at.outputs["Color"], inp(base, "A", "RGBA"))
    cj = N(nt, "ShaderNodeCombineXYZ")
    for i in range(3):
        L(nt, jit, cj.inputs[i])
    L(nt, cj.outputs[0], inp(base, "B", "RGBA"))
    col = [o for o in base.outputs if o.type == "RGBA"][0]
    # a few leaves turn yellow-brown, as in a real hedgerow late in the season
    dry = math_node(nt, "GREATER_THAN", oi.outputs["Random"], 0.93)
    col = mixc(nt, math_node(nt, "MULTIPLY", dry, 0.6), col, (0.16, 0.12, 0.035, 1))
    p = principled(nt, col, 0.5)
    p.inputs["Specular IOR Level"].default_value = 0.35
    vein = N(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=2.0)
    L(nt, geo.outputs["Position"], vein.inputs["Vector"])
    bp = N(nt, "ShaderNodeBump", Strength=0.25, Distance=0.004)
    L(nt, vein.outputs["Fac"], bp.inputs["Height"])
    L(nt, bp.outputs["Normal"], p.inputs["Normal"])
    tr = N(nt, "ShaderNodeBsdfTranslucent")
    lit = nt.nodes.new("ShaderNodeMix")
    lit.data_type = "RGBA"
    lit.blend_type = "MULTIPLY"
    inp(lit, "Factor", "VALUE").default_value = 1.0
    L(nt, col, inp(lit, "A", "RGBA"))
    inp(lit, "B", "RGBA").default_value = (0.85, 1.0, 0.4, 1)
    L(nt, [o for o in lit.outputs if o.type == "RGBA"][0], tr.inputs["Color"])
    mx = N(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.2
    out = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]
    L(nt, p.outputs[0], mx.inputs[1])
    L(nt, tr.outputs[0], mx.inputs[2])
    L(nt, mx.outputs[0], out.inputs["Surface"])
    add_haze(m)
    return m


def leaf_clump_mesh():
    """One clump of ~14 leaves (small diamond blades, slightly cupped), about 0.6 m across."""
    r = random.Random(11)
    V, F = [], []
    for i in range(14):
        c = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.7, 0.7)))
        c = c.normalized() * 0.28 * r.uniform(0.3, 1.0) if c.length > 0 else c
        q = Quaternion(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(), r.uniform(0, 6.28))
        ln, w = r.uniform(0.13, 0.2), r.uniform(0.06, 0.09)
        k = len(V)
        for p in ((0, -ln / 2, 0), (w / 2, 0, 0.012), (0, ln / 2, 0), (-w / 2, 0, 0.012), (0, 0, -0.006)):
            V.append(c + q @ Vector(p))
        F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
    o = mesh_obj("LeafClump", V, F, mat=leaf_mat(), smooth=False)
    o.hide_render = True
    try:
        o.hide_set(True)
    except Exception:
        pass
    return o


def _sock(node, name, kind, outputs=False):
    for s_ in (node.outputs if outputs else node.inputs):
        if s_.name == name and s_.type == kind and (outputs or s_.enabled):
            return s_
    for s_ in (node.outputs if outputs else node.inputs):
        if s_.name == name and s_.type == kind:
            return s_
    raise KeyError(name)


def leaf_clumps(trees):
    """Geometry nodes: scatter leaf clumps over the crowns (density from the leafd attribute), kept as instances."""
    clump = leaf_clump_mesh()
    ng = bpy.data.node_groups.new("LeafClumps", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    nd, lk = ng.nodes, ng.links
    gi, go = nd.new("NodeGroupInput"), nd.new("NodeGroupOutput")
    att = nd.new("GeometryNodeInputNamedAttribute")
    att.data_type = "FLOAT"
    att.inputs["Name"].default_value = "leafd"
    mul = nd.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = LEAF_DENSITY
    lk.new(_sock(att, "Attribute", "VALUE", True), mul.inputs[0])
    dist = nd.new("GeometryNodeDistributePointsOnFaces")
    dist.distribute_method = "RANDOM"
    lk.new(gi.outputs[0], dist.inputs["Mesh"])
    lk.new(mul.outputs[0], dist.inputs["Density"])
    dist.inputs["Seed"].default_value = 3
    oi = nd.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = clump
    rv = nd.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    _sock(rv, "Max", "VECTOR").default_value = (6.283, 6.283, 6.283)
    rs = nd.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    _sock(rs, "Min", "VALUE").default_value = 1.2
    _sock(rs, "Max", "VALUE").default_value = 2.1
    _sock(rs, "Seed", "INT").default_value = 9
    iop = nd.new("GeometryNodeInstanceOnPoints")
    lk.new(dist.outputs["Points"], iop.inputs["Points"])
    lk.new(oi.outputs["Geometry"], iop.inputs["Instance"])
    lk.new(_sock(rv, "Value", "VECTOR", True), iop.inputs["Rotation"])
    lk.new(_sock(rs, "Value", "VALUE", True), iop.inputs["Scale"])
    join = nd.new("GeometryNodeJoinGeometry")
    lk.new(iop.outputs["Instances"], join.inputs[0])
    lk.new(gi.outputs[0], join.inputs[0])
    lk.new(join.outputs[0], go.inputs[0])
    mod = trees.modifiers.new("Leaves", "NODES")
    mod.node_group = ng


def build_grass(mat, rng):
    n = 70000
    r = 40.0 * rng.uniform(0, 1, n) ** 0.75  # denser near the pad, thinning out toward the edge
    a = rng.uniform(0, 6.283, n)
    cx, cy = H.x + r * np.cos(a), H.y + r * np.sin(a)
    rel_pad = np.maximum(np.abs(cx - H.x), np.abs(cy - H.y))
    rc = np.hypot(cx - CASE.x, cy - CASE.y)
    ok = (rel_pad > 0.95) & (rc > 0.45) & (rng.uniform(0, 1, len(cx)) < 1.15 - r / 40.0)
    cx, cy = cx[ok], cy[ok]
    gz = ground(cx, cy)
    V, F, C = [], [], []
    blades = 3
    for i in range(len(cx)):
        for b in range(blades):
            ox, oy = rng.normal(0, 0.035, 2)
            ang = rng.uniform(0, 6.283)
            w = rng.uniform(0.004, 0.009)
            h = rng.uniform(0.07, 0.2)
            lean = rng.uniform(-0.05, 0.05, 2)
            bx, by = cx[i] + ox, cy[i] + oy
            dx, dy = math.cos(ang) * w, math.sin(ang) * w
            k = len(V)
            V += [(bx - dx, by - dy, gz[i] - 0.01), (bx + dx, by + dy, gz[i] - 0.01),
                  (bx + lean[0], by + lean[1], gz[i] + h)]
            F.append((k, k + 1, k + 2))
            col = np.array((0.05, 0.085, 0.022)) * rng.uniform(0.7, 1.5) + np.array((0.03, 0.02, 0.0)) * rng.uniform(0, 1)
            C += [col * 0.6, col * 0.6, col]
    return mesh_obj("Grass", np.array(V), np.array(F), col=np.array(C), mat=mat, smooth=False)


def build_pylons(steel, wire_mat):
    cross = P0.x + (LINE_Y - P0.y) * DIRH.x / DIRH.y  # where the path home meets the line
    bases = []
    for k in (-2.5, -1.5, -0.5, 0.5, 1.5):
        p = Vector((cross + k * 125.0, LINE_Y, 0.0))
        p.z = float(ground(p.x, p.y))
        bases.append(p)
    bm = bmesh.new()
    arms = []
    rot = Matrix.Rotation(math.pi / 2, 4, "Z")  # arms across the line, wires along x
    for b in bases:
        def T(x, y, z):
            return b + (rot @ Vector((x, y, z)))
        legs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        def leg(z, i):
            w = 3.0 - 2.2 * (z / 33.0)
            return T(legs[i][0] * w, legs[i][1] * w, z)
        lv = [0, 6, 12, 18, 22, 26, 30, 33]
        for i in range(4):
            for z0, z1 in zip(lv[:-1], lv[1:]):
                beam(bm, leg(z0, i), leg(z1, i), 0.09)
                beam(bm, leg(z0, i), leg(z1, (i + 1) % 4), 0.04)
                beam(bm, leg(z1, i), leg(z0, (i + 1) % 4), 0.04)
            for z in lv[1:]:
                beam(bm, leg(z, i), leg(z, (i + 1) % 4), 0.05)
        for z in (22.0, 26.0, 30.0):
            w = 3.0 - 2.2 * (z / 33.0)
            for side in (-1, 1):
                tip = T(0, side * 5.2, z)
                beam(bm, T(-w, side * w, z), tip, 0.06)
                beam(bm, T(w, side * w, z), tip, 0.06)
                beam(bm, T(0, side * w, z + 2.0), tip, 0.04)
                ins = tip - Vector((0, 0, 1.1))
                beam(bm, tip, ins, 0.07, seg=8)
                arms.append((b, side, z, ins))
    py = bm_obj("Pylons", bm, steel, smooth=False)
    cu = bpy.data.curves.new("Wires", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 0.034
    cu.bevel_resolution = 1
    for i in range(len(bases) - 1):
        for side in (-1, 1):
            for z in (22.0, 26.0, 30.0):
                a = [x[3] for x in arms if x[0] is bases[i] and x[1] == side and x[2] == z][0]
                b = [x[3] for x in arms if x[0] is bases[i + 1] and x[1] == side and x[2] == z][0]
                sp = cu.splines.new("POLY")
                n = 48
                sp.points.add(n - 1)
                for j in range(n):
                    t = j / (n - 1)
                    p = a.lerp(b, t) - Vector((0, 0, 3.0 * 4 * t * (1 - t)))
                    sp.points[j].co = (p.x, p.y, p.z, 1.0)
    wo = link(bpy.data.objects.new("Wires", cu))
    cu.materials.append(wire_mat)
    return py, wo


# ----------------------------------------------------------------------------------------------- props on the ground
def build_pad():
    m, _ = image_mat("Pad", os.path.join(TEX, "pad.png"), rough=0.75)
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.8, calc_uvs=True)
    for v in bm.verts:
        v.co.z = 0.026
    top = bm_obj("PadTop", bm, m, smooth=False)
    bm = bmesh.new()
    box(bm, (1.6, 1.6, 0.024), (0, 0, 0.012))
    base = bm_obj("PadBase", bm, simple_mat("PadEdge", (0.03, 0.03, 0.032), 0.8), smooth=False)
    for o in (top, base):
        o.location = (H.x, H.y, HZ)
        o.rotation_euler.z = PSIH
    return top


def build_case_and_controller():
    olive = simple_mat("CaseOlive", (0.075, 0.08, 0.045), 0.55, coat=0.1)
    dark = simple_mat("CaseDark", (0.02, 0.02, 0.022), 0.6)
    metal = simple_mat("Latch", (0.55, 0.55, 0.56), 0.3, metal=1.0)
    root = link(bpy.data.objects.new("CaseRoot", None))
    root.location = CASE
    root.rotation_euler.z = PSIH + 0.25
    bm = bmesh.new()
    box(bm, (0.58, 0.42, 0.21), (0, 0, 0.105))
    bm_obj("Case", bm, olive, parent=root,
           mods=[("BEVEL", {"width": 0.025, "segments": 4, "limit_method": "ANGLE"})])
    bm = bmesh.new()
    box(bm, (0.585, 0.425, 0.008), (0, 0, 0.15))
    for x in (-0.2, 0.2):
        box(bm, (0.012, 0.03, 0.05), (x, -0.213, 0.065))
        box(bm, (0.012, 0.03, 0.05), (x, 0.213, 0.065))
    bm_obj("CaseSeam", bm, dark, parent=root, smooth=False)
    bm = bmesh.new()
    for x in (-0.16, 0.16):
        box(bm, (0.06, 0.02, 0.05), (x, -0.215, 0.15))
    bm_obj("Latches", bm, metal, parent=root, smooth=False)

    ctrl = link(bpy.data.objects.new("Controller", None))
    ctrl.parent = root
    ctrl.location = (0.02, -0.03, 0.212)
    ctrl.rotation_euler.z = -0.18
    body_m = simple_mat("CtrlBody", (0.028, 0.03, 0.033), 0.45, coat=0.2)
    rubber = simple_mat("CtrlRubber", (0.012, 0.012, 0.013), 0.8)
    accent = simple_mat("CtrlAccent", (0.6, 0.6, 0.62), 0.35, metal=1.0)
    bm = bmesh.new()
    box(bm, (0.27, 0.115, 0.034), (0, 0, 0.022))
    for x in (-0.115, 0.115):
        sphere(bm, 0.05, (x, -0.02, 0.012), (0.75, 1.0, 0.42), 20)
    bm_obj("CtrlShell", bm, body_m, parent=ctrl, mods=[("BEVEL", {"width": 0.009, "segments": 4,
                                                                    "limit_method": "ANGLE"})])
    bm = bmesh.new()
    for x in (-0.1, 0.1):
        cyl(bm, 0.019, 0.004, (x, -0.012, 0.0405), seg=28)
    bm_obj("StickRings", bm, accent, parent=ctrl)
    bm = bmesh.new()
    for x in (-0.1, 0.1):
        cyl(bm, 0.004, 0.014, (x, -0.012, 0.048), seg=12)
        cyl(bm, 0.0105, 0.006, (x, -0.012, 0.056), seg=24)
    for x, y in ((-0.1, 0.035), (-0.075, 0.04), (0.075, 0.04), (0.1, 0.035)):
        cyl(bm, 0.006, 0.004, (x, y, 0.04), seg=16)
    bm_obj("Sticks", bm, rubber, parent=ctrl)
    bm = bmesh.new()
    box(bm, (0.142, 0.084, 0.004), (0, 0.004, 0.0395))
    bm_obj("Bezel", bm, rubber, parent=ctrl, smooth=False)
    scr_m, scr_tex = image_mat("Screen", os.path.join(TEX, "feed_lost.png"), rough=0.08, emit=1.6, coat=1.0)
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True)
    for v in bm.verts:
        v.co.x *= 0.128 / 1.0
        v.co.y *= 0.072 / 1.0
        v.co.z = 0.0418
        v.co.y += 0.004
    scr = bm_obj("ScreenPlane", bm, scr_m, smooth=False, parent=ctrl)
    bm = bmesh.new()
    ant_tips = []
    for side in (-1, 1):
        hinge = Vector((side * 0.09, 0.058, 0.03))
        d = Vector((side * 0.22, 0.25, 1.0)).normalized()
        tip = hinge + d * 0.095
        L_, mid, rot = beam_rot(hinge, tip)
        box(bm, (0.026, 0.008, L_), mid, rot)
        ant_tips.append(tip)
    bm_obj("CtrlAntennas", bm, body_m, parent=ctrl, mods=[("BEVEL", {"width": 0.004, "segments": 3,
                                                                       "limit_method": "ANGLE"})])
    tip = link(bpy.data.objects.new("CtrlTip", None))
    tip.parent = ctrl
    tip.location = (ant_tips[0] + ant_tips[1]) / 2
    sc = link(bpy.data.objects.new("CtrlScreen", None))
    sc.parent = ctrl
    sc.location = (0, 0.004, 0.042)
    return root, scr_tex


# ----------------------------------------------------------------------------------------------- the drone
LOGO_ASPECT = 2048 / 355  # tex/zurel_*.png, from assets/img/zurel-logo.svg (the client's own outlined logo)


def plastic_mat(name, base, rough, coat=0.3, grain=0.06, decals=()):
    """Moulded plastic: a faint orange-peel bump, a little roughness variation, and ZUREL decals projected in object space.

    decals: (image file, face, centre (x, y, z), length) with face "+y", "-y", "top" or "bottom"; each reads the right way
    round from outside the drone."""
    m, nt = new_mat(name)
    tc = N(nt, "ShaderNodeTexCoord")
    sep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, tc.outputs["Object"], sep.inputs[0])
    nsep = N(nt, "ShaderNodeSeparateXYZ")
    L(nt, tc.outputs["Normal"], nsep.inputs[0])
    peel = N(nt, "ShaderNodeTexNoise", Scale=900.0, Detail=1.0)
    L(nt, tc.outputs["Object"], peel.inputs["Vector"])
    mot = N(nt, "ShaderNodeTexNoise", Scale=40.0, Detail=3.0)
    L(nt, tc.outputs["Object"], mot.inputs["Vector"])
    col = mixc(nt, math_node(nt, "MULTIPLY", mot.outputs["Fac"], grain), (*base, 1), (base[0] * 0.8, base[1] * 0.8,
                                                                                     base[2] * 0.8, 1))
    ink_mask = None
    for img, face, c, ln in decals:
        image = bpy.data.images.load(os.path.join(TEX, img), check_existing=True)
        h = ln * image.size[1] / max(1, image.size[0]) if image.size[0] else ln / LOGO_ASPECT
        x = math_node(nt, "SUBTRACT", sep.outputs["X"], c[0])
        y = math_node(nt, "SUBTRACT", sep.outputs["Y"], c[1])
        z = math_node(nt, "SUBTRACT", sep.outputs["Z"], c[2])
        if face == "+y":
            u, v, nf = math_node(nt, "MULTIPLY", x, -1.0 / ln), math_node(nt, "MULTIPLY", z, 1.0 / h), nsep.outputs["Y"]
        elif face == "-y":
            u, v = math_node(nt, "MULTIPLY", x, 1.0 / ln), math_node(nt, "MULTIPLY", z, 1.0 / h)
            nf = math_node(nt, "MULTIPLY", nsep.outputs["Y"], -1.0)
        elif face == "top":
            u, v, nf = math_node(nt, "MULTIPLY", x, 1.0 / ln), math_node(nt, "MULTIPLY", y, 1.0 / h), nsep.outputs["Z"]
        else:  # bottom
            u, v = math_node(nt, "MULTIPLY", x, -1.0 / ln), math_node(nt, "MULTIPLY", y, 1.0 / h)
            nf = math_node(nt, "MULTIPLY", nsep.outputs["Z"], -1.0)
        uv = N(nt, "ShaderNodeCombineXYZ")
        L(nt, math_node(nt, "ADD", u, 0.5), uv.inputs[0])
        L(nt, math_node(nt, "ADD", v, 0.5), uv.inputs[1])
        tex = N(nt, "ShaderNodeTexImage")
        tex.image = image
        tex.extension = "CLIP"
        tex.interpolation = "Cubic"
        L(nt, uv.outputs[0], tex.inputs["Vector"])
        facing = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", nf, 0.45), 4.0, clamp=True)
        a = math_node(nt, "MULTIPLY", tex.outputs["Alpha"], facing)
        col = mixc(nt, a, col, tex.outputs["Color"])
        ink_mask = a if ink_mask is None else math_node(nt, "MAXIMUM", ink_mask, a)
    p = principled(nt, col, rough, coat=coat)
    rr = math_node(nt, "ADD", math_node(nt, "MULTIPLY", mot.outputs["Fac"], 0.16), rough - 0.08)
    if ink_mask is not None:  # printed ink is a touch glossier than the moulding
        rr = math_node(nt, "SUBTRACT", rr, math_node(nt, "MULTIPLY", ink_mask, 0.12))
    L(nt, rr, p.inputs["Roughness"])
    b = N(nt, "ShaderNodeBump", Strength=0.04, Distance=0.0004)
    L(nt, peel.outputs["Fac"], b.inputs["Height"])
    L(nt, b.outputs["Normal"], p.inputs["Normal"])
    return m


def carbon_mat(name):
    """Woven carbon arms: a twill weave in the bump and in the sheen."""
    m, nt = new_mat(name)
    tc = N(nt, "ShaderNodeTexCoord")
    ck = N(nt, "ShaderNodeTexChecker", Scale=420.0)
    ck.inputs["Color1"].default_value = (1, 1, 1, 1)
    ck.inputs["Color2"].default_value = (0, 0, 0, 1)
    L(nt, tc.outputs["Object"], ck.inputs["Vector"])
    col = mixc(nt, math_node(nt, "MULTIPLY", ck.outputs["Fac"], 0.6), (0.012, 0.012, 0.014, 1), (0.035, 0.036, 0.04, 1))
    p = principled(nt, col, 0.3, coat=0.8)
    L(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", ck.outputs["Fac"], 0.14), 0.22), p.inputs["Roughness"])
    b = N(nt, "ShaderNodeBump", Strength=0.12, Distance=0.0006)
    L(nt, ck.outputs["Fac"], b.inputs["Height"])
    L(nt, b.outputs["Normal"], p.inputs["Normal"])
    return m


def brushed_mat(name, base):
    m, nt = new_mat(name)
    tc = N(nt, "ShaderNodeTexCoord")
    mp = N(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 260.0)
    L(nt, tc.outputs["Object"], mp.inputs["Vector"])
    n = N(nt, "ShaderNodeTexNoise", Scale=30.0, Detail=6.0)
    L(nt, mp.outputs[0], n.inputs["Vector"])
    p = principled(nt, base, 0.3, metal=1.0)
    L(nt, math_node(nt, "ADD", math_node(nt, "MULTIPLY", n.outputs["Fac"], 0.2), 0.18), p.inputs["Roughness"])
    try:
        p.inputs["Anisotropic"].default_value = 0.6
    except KeyError:
        pass
    return m


def build_drone():
    white = plastic_mat("DroneWhite", (0.72, 0.73, 0.74), 0.32, coat=0.35)
    # the body carries the ZUREL logo on both flanks and underneath (seen from below in shot A); the dark top cover
    # carries it in white, read from the right-hand side and from behind-right (shots C, E, G)
    body_m = plastic_mat("DroneBody", (0.72, 0.73, 0.74), 0.32, coat=0.35, decals=(
        ("zurel_word_navy.png", "+y", (0.0, 0.0, 0.001), 0.12),
        ("zurel_word_navy.png", "-y", (0.033, 0.0, 0.001), 0.09),
        ("zurel_navy.png", "bottom", (-0.012, 0.0, 0.0), 0.16)))
    grey = plastic_mat("DroneGrey", (0.05, 0.052, 0.056), 0.35, coat=0.4, grain=0.12)
    cover_m = plastic_mat("DroneCover", (0.05, 0.052, 0.056), 0.35, coat=0.4, grain=0.12, decals=(
        ("zurel_white.png", "top", (-0.005, 0.0, 0.0), 0.125),))
    carbon = carbon_mat("DroneCarbon")
    metal = brushed_mat("DroneMetal", (0.3, 0.31, 0.33))
    glass = simple_mat("DroneGlass", (0.0, 0.0, 0.0), 0.04, coat=1.0)
    prop_m, prop_nt = new_mat("Prop")
    principled(prop_nt, (0.03, 0.03, 0.032), 0.35, coat=0.3)
    tip_m = simple_mat("PropTip", (0.9, 0.35, 0.05), 0.4)
    root = link(bpy.data.objects.new("Drone", None))
    root.rotation_mode = "XYZ"
    bm = bmesh.new()
    box(bm, (0.19, 0.11, 0.055), (0, 0, 0))
    sphere(bm, 0.05, (0.08, 0, -0.002), (0.9, 0.95, 0.5), 24)
    bm_obj("Body", bm, body_m, parent=root, mods=[("BEVEL", {"width": 0.02, "segments": 5, "limit_method": "ANGLE"})])
    bm = bmesh.new()
    sphere(bm, 0.06, (-0.01, 0, 0.026), (1.25, 0.72, 0.22), 28)
    bm_obj("TopCover", bm, cover_m, parent=root)
    bm = bmesh.new()
    for i in range(5):  # cooling vents on the rear face (the flanks carry the logo)
        box(bm, (0.004, 0.05, 0.004), (-0.096, 0.0, -0.012 + i * 0.006))
    bm_obj("Vents", bm, grey, parent=root, smooth=False)
    motors = [(0.125, 0.165, 1), (0.125, -0.165, -1), (-0.125, 0.165, -1), (-0.125, -0.165, 1)]
    bm = bmesh.new()
    for x, y, _ in motors:
        a = Vector((math.copysign(0.083, x), math.copysign(0.035, y), 0.0))  # roots at the corners: a clear logo panel
        b = Vector((x, y, 0.012))
        L_, mid, rot = beam_rot(a, b)
        box(bm, (0.024, 0.016, L_), mid, rot)
    bm_obj("Arms", bm, carbon, parent=root, mods=[("BEVEL", {"width": 0.006, "segments": 3, "limit_method": "ANGLE"})])
    bm = bmesh.new()
    for x, y, _ in motors:
        cyl(bm, 0.022, 0.026, (x, y, 0.016), seg=32)
    bm_obj("Motors", bm, metal, parent=root, mods=[("BEVEL", {"width": 0.003, "segments": 2, "limit_method": "ANGLE"})])
    bm = bmesh.new()
    for x, y, _ in motors:
        cyl(bm, 0.0235, 0.006, (x, y, 0.024), seg=32)
    bm_obj("MotorBands", bm, grey, parent=root)
    bm = bmesh.new()  # landing legs and skids
    for s in (-1, 1):
        for x in (-0.045, 0.045):
            beam(bm, (x, s * 0.04, -0.02), (x * 1.3, s * 0.085, -0.085), 0.006, 12)
        beam(bm, (-0.085, s * 0.085, -0.085), (0.085, s * 0.085, -0.085), 0.0065, 12)
    bm_obj("Legs", bm, white, parent=root)
    bm = bmesh.new()  # gimbal camera
    sphere(bm, 0.024, (0.098, 0, -0.04), (1.0, 1.0, 0.95), 24)
    box(bm, (0.012, 0.04, 0.02), (0.088, 0, -0.022))
    bm_obj("Gimbal", bm, grey, parent=root)
    bm = bmesh.new()
    cyl(bm, 0.011, 0.006, (0.121, 0, -0.04), Matrix.Rotation(math.pi / 2, 4, "Y"), seg=28)
    bm_obj("Lens", bm, glass, parent=root)
    bm = bmesh.new()  # antennas
    tips = []
    for s in (-1, 1):
        a = Vector((-0.075, s * 0.03, 0.022))
        b = a + Vector((-0.02, s * 0.006, 0.05))
        beam(bm, a, b, 0.0035, 10)
        tips.append(b)
    bm_obj("DroneAntennas", bm, white, parent=root)
    ant = link(bpy.data.objects.new("DroneAnt", None))
    ant.parent = root
    ant.location = (tips[0] + tips[1]) / 2
    for name, pos, col, st in (("LedFront", [(0.125, 0.165, -0.0), (0.125, -0.165, -0.0)], (1.0, 0.95, 0.85), 30),
                                ("LedRear", [(-0.125, 0.165, -0.0), (-0.125, -0.165, -0.0)], (1.0, 0.06, 0.03), 40),
                                ("LedTop", [(-0.05, 0.0, 0.037)], (0.1, 1.0, 0.25), 25)):
        bm = bmesh.new()
        for p in pos:
            sphere(bm, 0.0045, p if name == "LedTop" else (p[0], p[1], -0.002), (1, 1, 0.6), 12)
        bm_obj(name, bm, simple_mat(name + "M", (0, 0, 0), 0.3, emit=col, es=st), parent=root)
    props = []
    for x, y, spin in motors:  # two-blade props with twist and orange tips
        p = link(bpy.data.objects.new("Prop", None))
        p.parent = root
        p.location = (x, y, 0.036)
        p.rotation_mode = "XYZ"
        p["spin"] = spin
        bm = bmesh.new()
        cyl(bm, 0.008, 0.008, (0, 0, 0), seg=16)
        for side in (1, -1):
            seg = 8
            for i in range(seg):
                r0, r1 = 0.01 + 0.105 * i / seg, 0.01 + 0.105 * (i + 1) / seg
                r = (r0 + r1) / 2
                chord = 0.022 * (1.0 - 0.55 * (r / 0.115))
                tw = math.radians(22 - 14 * r / 0.115) * spin
                m = Matrix.Rotation(math.pi if side < 0 else 0, 4, "Z") @ Matrix.Translation((r, 0, 0)) @ \
                    Matrix.Rotation(tw, 4, "X")
                box(bm, (r1 - r0 + 0.001, chord, 0.0025), (0, 0, 0), m)
        bm_obj("PropBlades", bm, prop_m, parent=p, smooth=False)
        bm = bmesh.new()
        for side in (1, -1):
            m = Matrix.Rotation(math.pi if side < 0 else 0, 4, "Z") @ Matrix.Translation((0.106, 0, 0)) @ \
                Matrix.Rotation(math.radians(8) * spin, 4, "X")
            box(bm, (0.018, 0.0105, 0.003), (0, 0, 0), m)
        bm_obj("PropTips", bm, tip_m, parent=p, smooth=False)
        props.append(p)
    return root, ant, props


# ----------------------------------------------------------------------------------------------- shots
def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ease5(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def bob(T):
    return Vector((0.03 * math.sin(1.3 * T), 0.025 * math.sin(0.9 * T + 1.0), 0.035 * math.sin(1.7 * T + 0.5)))


HOVER_W = 2 * math.pi * 47.0


def S(dp, yaw, cp, ct, lens, fstop=2.8, pitch=None, roll=None, w=HOVER_W, fd=None, T=0.0):
    return {"dp": dp, "yaw": yaw, "pitch": 0.014 * math.sin(1.1 * T) if pitch is None else pitch,
            "roll": 0.012 * math.sin(1.4 * T + 2.0) if roll is None else roll, "w": w, "cp": cp, "ct": ct,
            "lens": lens, "fstop": fstop, "fd": fd}


def shot_state(name, T, lt):
    if name == "A":  # close, from below, backlit against the evening sky: the moment the link drops
        dp = P0 + bob(T)
        cp = dp + Vector((-0.75 + 0.10 * lt, -2.05 + 0.08 * lt, -0.62))
        return S(dp, PSI0 + 0.03 * math.sin(T), cp, dp + Vector((0, 0, 0.12)), 42, 2.8, T=T)
    if name == "B":  # the controller on its case: frozen feed, LINK LOST
        yaw = PSIH + 0.25 - 0.18
        sc = bpy.data.objects["CtrlScreen"].matrix_world.translation.copy()
        k = 1.0 - 0.2 * ease(lt / 2.3)
        cp = sc + Matrix.Rotation(yaw, 3, "Z") @ Vector((0.03, -0.30 * k, 0.32 * k))
        return S(P0 + bob(T), PSI0, cp, sc, 50, 2.4, T=T, fd=(cp - sc).length)
    if name == "C":  # alone in the sky: so who's flying it now?
        dp = P0 + bob(T)
        a = 1.75 + 0.28 * lt  # north of the drone, looking back over the valley and the river
        cp = dp + Vector((3.4 * math.cos(a), 3.4 * math.sin(a), 0.75))
        return S(dp, PSI0, cp, dp, 45, 3.2, T=T)
    if name == "D":  # flashback: takeoff from the pad, home saved
        z = ON_PAD + 5.0 * ease(max(0.0, lt - 1.35) / 2.9)
        air = ease((lt - 1.3) / 0.6)
        dp = Vector((H.x, H.y, z)) + bob(T) * air
        w = HOVER_W * ease((lt - 0.55) / 0.7)
        cp = H - PERP * 2.6 - DIRH * 1.4 + Vector((0, 0, 0.42 + 0.3 * ease(lt / 4.0)))
        ct = dp.lerp(Vector((H.x, H.y, ON_PAD)), 0.25) + Vector((0, 0, 0.12 - 0.3 * (1 - air)))
        return S(dp, PSIH + 0.6, cp, ct, 30, 3.2, w=w, pitch=0.01 * air * math.sin(T), roll=0.0, T=T)
    if name == "E":  # step one: wait and listen
        dp = P0 + bob(T)
        u = Vector((0.62, 0.78, 0.0)).normalized()  # from the sun side: front-lit, the valley behind
        dist = 5.8 + (2.3 - 5.8) * ease5(lt / 6.45)
        cp = dp + u * dist + Vector((0, 0, 0.25 + 0.05 * dist))
        return S(dp, PSI0 + 0.04 * math.sin(0.7 * T), cp, dp, 55, 2.8, T=T)
    if name in ("F", "G"):
        zc = 18.0 + (SAFE_Z - 18.0) * ease5((T - 18.4) / 4.2)
    if name == "F":  # step two: climb above the treetops and the wires
        dp = Vector((P0.x, P0.y, zc)) + bob(T)
        zl = 18.0 + (SAFE_Z - 18.0) * ease5((T - 18.6) / 4.4)
        cp = F_CAM + Vector((0.0, 0.0, 0.93 * (zl - 18.0)))
        ct = Vector((P0.x, P0.y, zl)) + DIRH * 3.0 + Vector((0, 0, 0.9))
        return S(dp, PSI0, cp, ct, 26, 5.6, T=T, fd=(dp - cp).length)
    if name == "G":  # step three: turn for home
        dp = Vector((P0.x, P0.y, SAFE_Z)) + bob(T)
        k = ease5((T - 25.27) / 1.15)
        yaw = PSI0 + (PSIH - PSI0) * k
        a0, a1 = PSI0 + 0.9, PSIH + math.pi + 0.5
        a = a0 + (a1 - a0) * ease((lt - 0.4) / 2.2)
        cp = dp + Vector((2.6 * math.cos(a), 2.6 * math.sin(a), 0.5))
        return S(dp, yaw, cp, dp, 40, 2.8, T=T)
    if name == "H":  # flying straight back, chase, sun ahead
        tau, v = 0.65, 15.0
        s = v * (lt - tau * (1 - math.exp(-lt / tau)))
        dp = Vector((P0.x, P0.y, SAFE_Z)) + DIRH * s + bob(T) * 0.5
        pitch = 0.16 + 0.10 * math.exp(-lt / 0.5)
        sway = 0.3 * math.sin(0.8 * lt)
        cp = dp - DIRH * 2.3 + PERP * (0.45 + sway * 0.6) + Vector((0, 0, 0.62))
        return S(dp, PSIH, cp, dp + DIRH * 5.0 + Vector((0, 0, -0.35)), 32, 4.0, pitch=pitch, roll=-0.02 * sway, T=T,
                 fd=(dp - cp).length)
    if name == "I":  # step four: land, top-down
        k = 1 - (1 - min(lt / 4.4, 1.0)) ** 3
        dp = Vector((H.x, H.y, ON_PAD + 3.6 * (1 - k))) + bob(T) * (1 - k)
        w = HOVER_W if lt < 4.45 else HOVER_W * math.exp(-(lt - 4.45) / 0.22)
        off = Matrix.Rotation(0.05 * lt, 3, "Z") @ (PERP * 0.45 - DIRH * 0.75)
        cp = Vector((H.x, H.y, HZ + 5.6)) + off
        return S(dp, PSIH + 0.35 * (1 - k), cp, Vector((H.x, H.y, HZ + 0.05)), 32, 5.6, w=w, T=T,
                 fd=(cp - Vector((H.x, H.y, HZ))).length - 0.25)
    if name == "J":  # if the link comes back: the controller in front, the drone in the sky
        dp = H - DIRH * (27.0 - 4.0 * lt) + PERP * 5.0 + Vector((0, 0, 11.5 - 1.0 * lt))
        tipw = bpy.data.objects["CtrlTip"].matrix_world.translation
        cp = tipw + DIRH * 0.78 - PERP * 0.06 + Vector((0, 0, 0.07))
        dirv = (dp - cp).normalized()
        flat = Vector((dirv.x, dirv.y, 0)).normalized()
        el = math.radians(9)
        ct = cp + (flat * math.cos(el) + Vector((0, 0, math.sin(el)))) * 10
        fd = 0.8 + (26.0 - 0.8) * ease((lt - 1.5) / 1.0)
        return S(dp, PSIH, cp, ct, 30, 4.0, pitch=0.12, T=T, fd=fd)
    if name == "K":  # landing line: slow pull-back at dusk, looking down the valley
        dp = Vector((H.x, H.y, ON_PAD))
        e = ease5(lt / (END_T - 38.55))
        c0 = H + DIRH * 2.6 - PERP * 1.4 + Vector((0, 0, 1.15))
        c1 = H + DIRH * 70.0 - PERP * 24.0 + Vector((0, 0, 34.0))
        cp = c0.lerp(c1, e)
        ct = Vector((H.x, H.y, HZ + 0.15)).lerp(H - DIRH * 260.0 + Vector((0, 0, -10.0)), 0.42 * e)
        return S(dp, PSIH + 0.5, cp, ct, 30, 4.0, w=0.0, pitch=0.0, roll=0.0, T=T,
                 fd=(cp - Vector((H.x, H.y, HZ))).length)
    raise KeyError(name)


def shot_frames():
    out = []
    for name, a, b in SHOTS:
        out.append((name, round(a * FPS), round(b * FPS) - 1))
    return out


def shot_of(f):
    for name, f0, f1 in shot_frames():
        if f0 <= f <= f1:
            return name, f0, f1
    raise KeyError(f)


def look_quat(cp, ct, prev=None):
    q = (ct - cp).normalized().to_track_quat("-Z", "Y")
    if prev is not None and q.dot(prev) < 0:
        q.negate()
    return q


def animate(drone, props, cam):
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    except Exception:
        pass
    cam.rotation_mode = "QUATERNION"
    prevq = None
    angles = [0.0] * len(props)
    for name, f0, f1 in shot_frames():
        for f in list(range(f0, f1 + 1)) + [f1 + 0.46]:
            T = f / FPS
            st = shot_state(name, T, T - f0 / FPS)
            drone.location = st["dp"]
            drone.rotation_euler = (st["roll"], st["pitch"], st["yaw"])
            drone.keyframe_insert("location", frame=f)
            drone.keyframe_insert("rotation_euler", frame=f)
            dt = (1.0 / FPS) if f == int(f) else 0.46 / FPS
            for i, p in enumerate(props):
                if f != f0:
                    angles[i] += st["w"] * dt * p["spin"]
                else:
                    angles[i] = 0.7 * i
                p.rotation_euler.z = angles[i]
                p.keyframe_insert("rotation_euler", index=2, frame=f)
            cam.location = st["cp"]
            q = look_quat(st["cp"], st["ct"], prevq if f != f0 else None)
            prevq = q
            cam.rotation_quaternion = q
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cam.data.lens = st["lens"]
            cam.data.keyframe_insert("lens", frame=f)
            fd = st["fd"] if st["fd"] is not None else (st["dp"] - st["cp"]).length
            cam.data.dof.focus_distance = fd
            cam.data.dof.aperture_fstop = st["fstop"]
            cam.data.dof.keyframe_insert("focus_distance", frame=f)
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)


# ----------------------------------------------------------------------------------------------- build + render
def build():
    t0 = time.time()
    clear_scene()
    sc = bpy.context.scene
    rng = np.random.default_rng(7)
    sky, bg = build_world()
    sun = link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")))
    sun.data.angle = math.radians(1.2)
    terrain = build_terrain(terrain_mat())
    build_water(water_mat())
    trees, ntrees = build_trees(foliage_mat(), rng)
    build_grass(foliage_mat("GrassM", haze=False), rng)
    steel = simple_mat("Steel", (0.12, 0.125, 0.13), 0.55, metal=0.6)
    add_haze(steel)
    wire = simple_mat("Wire", (0.05, 0.05, 0.05), 0.4, metal=0.8)
    add_haze(wire)
    build_pylons(steel, wire)
    build_pad()
    _, scr_tex = build_case_and_controller()
    drone, ant, props = build_drone()
    cam = link(bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")))
    cam.data.sensor_fit = "AUTO"
    cam.data.sensor_width = 36.0
    cam.data.clip_start = 0.02
    cam.data.clip_end = 6000.0
    cam.data.dof.use_dof = True
    sc.camera = cam
    bpy.context.view_layer.update()
    animate(drone, props, cam)
    set_sun(sun, sky, 7.0)
    print(f"built: {ntrees} trees, {len(terrain.data.vertices)} terrain verts in {time.time() - t0:.1f}s")
    return {"sky": sky, "sun": sun, "cam": cam, "drone": drone, "ant": ant, "screen": scr_tex}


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
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, 1, 2
    cy.transmission_bounces, cy.transparent_max_bounces = 2, 4
    try:  # one real bounce, then an AO-style approximation: foliage-heavy frames render far faster, look the same
        cy.use_fast_gi = True
        cy.fast_gi_method = "REPLACE"
        sc.world.light_settings.distance = 12.0
        cy.ao_bounces_render = 1
    except Exception:
        pass
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.45
    try:
        sc.render.motion_blur_position = "START"
    except Exception:
        pass
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    if os.environ.get("LL_COMP", "1") != "0":
        setup_compositor(sc)
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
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
    """Lens realism: a faint glow around the bright sky and the LEDs, and a trace of chromatic dispersion at the edges."""
    try:
        sc.use_nodes = True
        nt = sc.node_tree
    except AttributeError:
        nt = None
    if nt is None:  # Blender 5: compositing is a node group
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
    _set(gl, threshold=1.2, size=7, mix=-0.88, strength=0.12, saturation=1.0)
    ld = nt.nodes.new("CompositorNodeLensdist")
    _set(ld, use_fit=False, use_jitter=False)
    _set(ld, distort=0.0, dispersion=0.006)
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], ld.inputs["Image"])
    nt.links.new(ld.outputs["Image"], out.inputs[0])
    print("compositor: glare + dispersion")


def per_shot(W, name):
    set_sun(W["sun"], W["sky"], SUN_EL.get(name, 9.0))
    bpy.context.scene.view_settings.exposure = BASE_EXPOSURE + EXPOSURE.get(name, 0.0)
    bpy.context.scene.view_settings.look = LOOK
    W["screen"].image = bpy.data.images.load(os.path.join(TEX, "feed_ok.png" if name == "J" else "feed_lost.png"),
                                             check_existing=True)


def render_frames(W, frames, out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    last = None
    for f in frames:
        name = shot_of(f)[0]
        if name != last:
            per_shot(W, name)
            last = name
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f"f_{f:04d}.jpg")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} shot {name} {time.time() - t:.1f}s", flush=True)


def render_shot(W, name, out, lim=None):
    _, f0, f1 = [s for s in shot_frames() if s[0] == name][0]
    if lim:
        f0, f1 = max(f0, lim[0]), min(f1, lim[1])
        if f0 > f1:
            return
    per_shot(W, name)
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
    pts = {k: [] for k in ("ant", "drone", "home", "ctrl", "screen", "safeL", "safeR")}
    tip = bpy.data.objects["CtrlTip"]
    scr = bpy.data.objects["CtrlScreen"]
    for f in range(total):
        sc.frame_set(f)
        wp = {"ant": W["ant"].matrix_world.translation, "drone": W["drone"].matrix_world.translation,
              "home": Vector((H.x, H.y, PAD_TOP)), "ctrl": tip.matrix_world.translation,
              "screen": scr.matrix_world.translation,
              "safeL": Vector((P0.x, P0.y, SAFE_Z)) - PERP * 14.0, "safeR": Vector((P0.x, P0.y, SAFE_Z)) + PERP * 14.0}
        for k, v in wp.items():
            c = world_to_camera_view(sc, W["cam"], v)
            pts[k].append([round(c.x, 4), round(1.0 - c.y, 4), 1 if c.z > 0 else 0])
    data = {"fps": FPS, "frames": total, "shots": {n: [a, b] for n, a, b in shot_frames()}, "pts": pts}
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print("tracks:", out, total, "frames")


def main():
    a = get_args()
    a["out"] = os.path.abspath(a["out"])  # Blender resolves relative output paths against its own folder
    W = build()
    if a["mode"] == "tracks":
        tracks(W, a["out"])
        return
    if a["mode"] == "save":
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a["out"]))
        return
    setup_render(a["quality"], a["res"], a["device"])
    if a["mode"] == "render":
        names = [s[0] for s in SHOTS] if a["shot"] in (None, "all") else a["shot"].split(",")
        sc = bpy.context.scene
        sc.render.use_overwrite = False  # a restarted run skips the frames already on disk
        sc.render.use_placeholder = True
        lim = tuple(int(v) for v in a["frames"].split("-")) if a["frames"] else None
        for n in names:
            render_shot(W, n, a["out"], lim)
    else:
        frames = []
        for part in (a["frames"] or "30").split(","):
            if "-" in part:
                x, y = part.split("-")
                frames += list(range(int(x), int(y) + 1))
            else:
                frames.append(int(part))
        render_frames(W, frames, a["out"])


if __name__ == "__main__":
    main()
