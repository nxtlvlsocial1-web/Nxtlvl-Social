"""ZUREL reel 5 "Urban canyon": a finished cyber city at sunset and a ZUREL-branded autonomous utility vehicle that keeps
its position when the towers break GPS. Built procedurally in Blender 4.5 (Cycles), with CC0 Poly Haven skies and
textures (assets/ph, fetched by assets/ph/fetch.py).

  blender -b --factory-startup -P blender/urban.py -- --mode still --view wide,chase,detail --quality preview --out stills
  blender -b --factory-startup -P blender/urban.py -- --mode save --out build/urban.blend

Educational and generic: the city, the vehicle and its sensors are illustrative, not a real product or place.
"""
import glob
import math
import os
import re
import sys
import time

import bpy  # noqa: I001
import bmesh
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PH = os.path.join(ROOT, "assets", "ph")
LOGO_SVG = os.path.normpath(os.path.join(ROOT, "..", "brands", "zurel", "logo-light.svg"))
FPS = int(os.environ.get("UC_FPS", "35"))
HDRI = os.environ.get("UC_HDRI", "kloppenheim_06_puresky")
SUN_AZ = float(os.environ.get("UC_SUN_AZ", "240"))      # where the sun sits, degrees from +X (90 = straight down the avenue)
WORLD_GAIN = float(os.environ.get("UC_SKY", "1.0"))
EXPOSURE = float(os.environ.get("UC_EXPOSURE", "-1.2"))
SUNLAMP = float(os.environ.get("UC_SUNLAMP", "9.0"))
WIN = float(os.environ.get("UC_WIN", "0.32"))            # lit-window brightness
NEON = float(os.environ.get("UC_NEON", "1.0"))
DENS = float(os.environ.get("UC_DENS", "0.45"))
FOG = float(os.environ.get("UC_FOG", "0.85"))
FOG_COL = tuple(float(v) for v in os.environ.get("UC_FOG_COL", "0.42,0.3,0.4").split(","))
QUALITY = {  # samples, adaptive threshold, resolution %
    "draft": (16, 0.1, 25),
    "preview": (int(os.environ.get("UC_PSAMPLES", "48")), 0.04, 50),
    "final": (int(os.environ.get("UC_SAMPLES", "128")), 0.015, 100),
}
ACCENT = (0.17, 0.47, 1.0, 1.0)   # #73B7FF in linear
rng = np.random.default_rng(int(os.environ.get("UC_SEED", "11")))

# the avenue runs along +Y; x = 0 is its centre line
AVE = 10.0        # half roadway
AVE_WALK = 5.0    # sidewalk width on the avenue
ST = 7.0          # half roadway of the other streets
ST_WALK = 3.5
PITCH = 100.0
GX = np.arange(-1500, 1501, PITCH)
GY = np.arange(-700, 2801, PITCH)
NEAR_Y = (-200.0, 1100.0)   # the stretch of avenue the camera works in: full detail here
LANDMARK = (22.0, 74.0, 1108.0, 1162.0, 470.0)
VEH = {"x": 3.35, "y": 240.0, "heading": 0.0}
GPS_LOCAL = [Vector((0.0, -1.65, 1.68))]   # set by the vehicle build


def get_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {"mode": "still", "quality": "preview", "view": "wide", "out": os.path.join(ROOT, "stills"), "res": None,
         "frames": None}
    i = 0
    while i < len(argv):
        a[argv[i].lstrip("-")] = argv[i + 1]
        i += 2
    return a


# ----------------------------------------------------------------------------------------------- generic helpers
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def new_coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def bm_obj(name, bm, mats, coll=None, parent=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    if smooth:
        me.shade_smooth()
    o = link(bpy.data.objects.new(name, me), coll)
    if parent:
        o.parent = parent
    return o


def box(bm, size, at=(0, 0, 0), rot=None, mat=0):
    m = Matrix.Translation(Vector(at))
    if rot is not None:
        m = m @ rot
    m = m @ Matrix.Diagonal(Vector((size[0], size[1], size[2], 1.0)))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    fs = {f for v in r["verts"] for f in v.link_faces}
    for f in fs:
        f.material_index = mat
    return r


def cyl(bm, r, h, at=(0, 0, 0), rot=None, seg=24, r2=None, mat=0):
    m = Matrix.Translation(Vector(at))
    if rot is not None:
        m = m @ rot
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h,
                                matrix=m)
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mat
    return res


def rotx(a):
    return Matrix.Rotation(a, 4, "X")


def roty(a):
    return Matrix.Rotation(a, 4, "Y")


def rotz(a):
    return Matrix.Rotation(a, 4, "Z")


# ----------------------------------------------------------------------------------------------- shader helpers
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def _in(nt, sock, v):
    if v is None:
        return
    if isinstance(v, bpy.types.NodeSocket):
        nt.links.new(v, sock)
    else:
        sock.default_value = v


def mth(nt, op, a, b=None, c=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b, c)):
        if x is not None:
            _in(nt, n.inputs[i], float(x) if isinstance(x, (int, float)) else x)
    return n.outputs[0]


def _sock(lst, ident):
    return next(s for s in lst if s.identifier == ident)


def mixc(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    _in(nt, _sock(n.inputs, "Factor_Float"), float(fac) if isinstance(fac, (int, float)) else fac)
    _in(nt, _sock(n.inputs, "A_Color"), a)
    _in(nt, _sock(n.inputs, "B_Color"), b)
    return _sock(n.outputs, "Result_Color")


def mixf(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "FLOAT"
    _in(nt, _sock(n.inputs, "Factor_Float"), float(fac) if isinstance(fac, (int, float)) else fac)
    _in(nt, _sock(n.inputs, "A_Float"), float(a) if isinstance(a, (int, float)) else a)
    _in(nt, _sock(n.inputs, "B_Float"), float(b) if isinstance(b, (int, float)) else b)
    return _sock(n.outputs, "Result_Float")


PNAMES = {"base": "Base Color", "metal": "Metallic", "rough": "Roughness", "coat": "Coat Weight",
          "coat_rough": "Coat Roughness", "em": "Emission Color", "es": "Emission Strength", "normal": "Normal",
          "spec": "Specular IOR Level", "ior": "IOR", "alpha": "Alpha", "trans": "Transmission Weight"}


def principled(nt, **kw):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        if isinstance(v, (int, float)):
            v = float(v)
        _in(nt, p.inputs[PNAMES[k]], v)
    return p


def tex_path(name, short):
    hits = glob.glob(os.path.join(PH, "tex", name, f"{name}_{short}.*"))
    return hits[0] if hits else None


def img(nt, name, short, vec, noncolor=False):
    path = tex_path(name, short)
    if not path:
        return None
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        n.image.colorspace_settings.name = "Non-Color"
    nt.links.new(vec, n.inputs["Vector"])
    return n


def pbr_set(nt, name, vec, tint=None, rough_mul=1.0, nstr=1.0):
    """Poly Haven texture set -> (base colour, roughness, normal) sockets."""
    d = img(nt, name, "diff", vec)
    r = img(nt, name, "rough", vec, True)
    n = img(nt, name, "nor", vec, True)
    base = d.outputs["Color"]
    if tint is not None:
        base = mixc(nt, 1.0, base, tint)
        base.node.blend_type = "MULTIPLY"
    rough = mth(nt, "MULTIPLY", r.outputs["Color"], rough_mul) if r else 0.6
    nm = None
    if n:
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = nstr
        nt.links.new(n.outputs["Color"], nmap.inputs["Color"])
        nm = nmap.outputs["Normal"]
    return base, rough, nm


def scaled(nt, vec, s):
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation = "SCALE"
    nt.links.new(vec, n.inputs[0])
    n.inputs["Scale"].default_value = s
    return n.outputs[0]


def sep(nt, vec):
    n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, n.inputs[0])
    return n.outputs


def comb(nt, x, y, z):
    n = nt.nodes.new("ShaderNodeCombineXYZ")
    for i, v in enumerate((x, y, z)):
        _in(nt, n.inputs[i], float(v) if isinstance(v, (int, float)) else v)
    return n.outputs[0]


def noise(nt, vec, scale, detail=2.0, rough=0.5):
    n = nt.nodes.new("ShaderNodeTexNoise")
    nt.links.new(vec, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    return n.outputs


def bump(nt, height, strength=1.0, dist=0.05, normal=None):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    nt.links.new(height, b.inputs["Height"])
    if normal is not None:
        nt.links.new(normal, b.inputs["Normal"])
    return b.outputs["Normal"]


def simple(name, base, rough=0.5, metal=0.0, coat=0.0, em=None, es=0.0, nscale=0.0, nbump=0.0):
    m, nt, out = new_mat(name)
    kw = {"base": base, "rough": rough, "metal": metal, "coat": coat}
    if em is not None:
        kw.update(em=em, es=es)
    if nscale > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = noise(nt, tc.outputs["Object"], nscale, 6.0, 0.6)
        kw["rough"] = mth(nt, "MULTIPLY_ADD", nz["Fac"], rough * 0.6, rough * 0.7)
        if nbump > 0:
            kw["normal"] = bump(nt, nz["Fac"], nbump, 0.01)
    p = principled(nt, **kw)
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def emit(name, col, strength):
    m, nt, out = new_mat(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = col
    e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


# ----------------------------------------------------------------------------------------------- city materials
def facade_mat(name, kind, wmod, fh, tint, metal=0.75, dens=0.45, warm=0.6, es=4.0, gloss=0.05):
    """Building skin from metric UVs (u along the face from its first corner, v = height) and a per-building 'rnd'
    attribute: window grid, mullions, spandrels, per-pane roughness and warm/cool interior lights."""
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv = sep(nt, tc.outputs["UV"])
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type = "GEOMETRY"
    at.attribute_name = "rnd"
    rnd = at.outputs["Fac"]
    wm = mth(nt, "MULTIPLY_ADD", rnd, wmod * 0.45, wmod * 0.8)
    cx = mth(nt, "DIVIDE", uv[0], wm)
    cz = mth(nt, "DIVIDE", uv[1], fh)
    fx, fz = mth(nt, "FRACT", cx), mth(nt, "FRACT", cz)
    ix, iz = mth(nt, "FLOOR", cx), mth(nt, "FLOOR", cz)
    wn = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wn.noise_dimensions = "3D"
    nt.links.new(comb(nt, ix, iz, mth(nt, "MULTIPLY", rnd, 97.0)), wn.inputs["Vector"])
    r1 = wn.outputs["Value"]
    rc = sep(nt, wn.outputs["Color"])
    r2, r3 = rc[0], rc[1]
    clu = noise(nt, comb(nt, mth(nt, "MULTIPLY", ix, 0.11), mth(nt, "MULTIPLY", iz, 0.23),
                         mth(nt, "MULTIPLY", rnd, 13.0)), 1.0, 1.0)["Fac"]
    dens_e = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY_ADD", clu, 2.2, -0.55, clamp=True), dens * 1.6 * DENS)
    lit = mth(nt, "LESS_THAN", r1, dens_e)
    if kind == "curtain":
        win = mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", fx, 0.06), mth(nt, "GREATER_THAN", fz, 0.2))
    elif kind == "punched":
        win = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", fx, 0.2), mth(nt, "LESS_THAN", fx, 0.8)),
                  mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", fz, 0.24), mth(nt, "LESS_THAN", fz, 0.86)))
    elif kind == "strip":
        win = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", fz, 0.32), mth(nt, "LESS_THAN", fz, 0.86)),
                  mth(nt, "GREATER_THAN", fx, 0.035))
    else:  # store
        win = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", fz, 0.06), mth(nt, "LESS_THAN", fz, 0.9)),
                  mth(nt, "GREATER_THAN", fx, 0.03))
    # interior light: brighter near the ceiling, random warm/cool, some panes dim
    grad = mth(nt, "MULTIPLY_ADD", fz, 0.6, 0.4)
    soft = mth(nt, "POWER", mth(nt, "MULTIPLY", mth(nt, "SINE", mth(nt, "MULTIPLY", fx, math.pi)),
                                mth(nt, "SINE", mth(nt, "MULTIPLY", fz, math.pi))), 0.7)
    # blinds on a few windows only; never on shopfronts
    stripes = mth(nt, "MULTIPLY_ADD", mth(nt, "GREATER_THAN", mth(nt, "FRACT", mth(nt, "MULTIPLY", fz, 16.0)), 0.45), 0.7, 0.3)
    blinds = mth(nt, "MAXIMUM", mth(nt, "GREATER_THAN", r2, 0.12 if kind != "store" else -1.0), stripes)
    inten = mth(nt, "MULTIPLY_ADD", mth(nt, "POWER", r3, 2.0), 1.1, 0.12)
    # a real room behind each window (interior mapping): the view ray is traced through a box room in the window's
    # own UV space, so ceilings, side walls, back walls and furniture move in true parallax
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tg = nt.nodes.new("ShaderNodeTangent")
    tg.direction_type = "UV_MAP"

    def vdot(a, b):
        n = nt.nodes.new("ShaderNodeVectorMath")
        n.operation = "DOT_PRODUCT"
        nt.links.new(a, n.inputs[0])
        nt.links.new(b, n.inputs[1])
        return n.outputs["Value"]
    inc = geo.outputs["Incoming"]
    rdepth = 1.5 if kind == "store" else 1.15
    ra = mth(nt, "ADD", mth(nt, "DIVIDE", mth(nt, "MULTIPLY", vdot(inc, tg.outputs["Tangent"]), -1.0), wm), 1e-5)
    rb = mth(nt, "ADD", mth(nt, "DIVIDE", mth(nt, "MULTIPLY", sep(nt, inc)[2], -1.0), fh), 1e-5)
    rc_ = mth(nt, "MAXIMUM", mth(nt, "DIVIDE", mth(nt, "ABSOLUTE", vdot(inc, geo.outputs["True Normal"])),
                                 mth(nt, "MULTIPLY", wm, rdepth)), 1e-4)
    tu = mth(nt, "DIVIDE", mth(nt, "SUBTRACT", mth(nt, "GREATER_THAN", ra, 0.0), fx), ra)
    tv = mth(nt, "DIVIDE", mth(nt, "SUBTRACT", mth(nt, "GREATER_THAN", rb, 0.0), fz), rb)
    tn = mth(nt, "DIVIDE", 1.0, rc_)
    tuv = mth(nt, "MINIMUM", tu, tv)
    t_ = mth(nt, "MINIMUM", tuv, tn)
    hu = mth(nt, "MULTIPLY_ADD", ra, t_, fx)
    hv = mth(nt, "MULTIPLY_ADD", rb, t_, fz)
    hd = mth(nt, "MULTIPLY", rc_, t_)
    is_back = mth(nt, "LESS_THAN", tn, mth(nt, "ADD", tuv, 1e-4))
    not_back = mth(nt, "SUBTRACT", 1.0, is_back)
    is_side = mth(nt, "MULTIPLY", not_back, mth(nt, "LESS_THAN", tu, tv))
    is_fc = mth(nt, "MULTIPLY", not_back, mth(nt, "SUBTRACT", 1.0, mth(nt, "LESS_THAN", tu, tv)))
    is_ceil = mth(nt, "MULTIPLY", is_fc, mth(nt, "GREATER_THAN", rb, 0.0))
    is_floor = mth(nt, "SUBTRACT", is_fc, is_ceil)
    panel = mth(nt, "MULTIPLY", mth(nt, "LESS_THAN", mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", hu, 0.5)), 0.3),
                mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", hd, 0.15), mth(nt, "LESS_THAN", hd, 0.8)))
    ceil_b = mth(nt, "MULTIPLY_ADD", panel, 2.2, 0.7)
    furn = noise(nt, comb(nt, mth(nt, "MULTIPLY_ADD", hu, 2.5, mth(nt, "MULTIPLY", ix, 3.1)), mth(nt, "MULTIPLY", iz, 1.7),
                          mth(nt, "MULTIPLY", rnd, 5.0)), 1.0, 2.0)["Fac"]
    furn = mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", furn, 0.52), mth(nt, "LESS_THAN", hv, 0.45))
    back_b = mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", 1.0, mth(nt, "MULTIPLY", furn, 0.85)),
                 mth(nt, "MULTIPLY_ADD", hv, 0.35, 0.35))
    if kind == "store":   # shelving and goods on the back wall, display tables low down
        shelf = mth(nt, "GREATER_THAN", mth(nt, "FRACT", mth(nt, "MULTIPLY", hv, 7.0)), 0.18)
        goods = noise(nt, comb(nt, mth(nt, "MULTIPLY", hu, 9.0), mth(nt, "FLOOR", mth(nt, "MULTIPLY", hv, 7.0)),
                               mth(nt, "MULTIPLY", ix, 7.3)), 1.0, 1.0)["Fac"]
        back_b = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", shelf, mth(nt, "MULTIPLY_ADD", goods, 1.2, 0.15)), 0.75)
    side_b = mth(nt, "MULTIPLY_ADD", hv, 0.25, 0.3)
    room = mth(nt, "ADD", mth(nt, "ADD", mth(nt, "MULTIPLY", is_back, back_b), mth(nt, "MULTIPLY", is_side, side_b)),
               mth(nt, "ADD", mth(nt, "MULTIPLY", is_ceil, ceil_b), mth(nt, "MULTIPLY", is_floor, 0.2)))
    room = mth(nt, "MULTIPLY", room, mth(nt, "MULTIPLY_ADD", hd, -0.35, 1.0))
    if os.environ.get("UC_NOROOM"):
        room = 0.55
    shape = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", room, mth(nt, "MULTIPLY_ADD", soft, 0.3, 0.7)), blinds)
    glow = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", mth(nt, "MULTIPLY_ADD", lit, 0.94, 0.06), shape), mth(nt, "MULTIPLY", inten, es * (WIN if kind != "store" else 0.75)))
    glow = mth(nt, "MULTIPLY", glow, win)
    warmcol = mixc(nt, r3, (1.0, 0.58, 0.28, 1), (1.0, 0.76, 0.5, 1))
    coolcol = mixc(nt, r3, (0.6, 0.76, 1.0, 1), (0.88, 0.94, 1.0, 1))
    emc = mixc(nt, mth(nt, "LESS_THAN", r2, warm), coolcol, warmcol)
    emc = mixc(nt, mth(nt, "GREATER_THAN", r1, 0.985), emc, (0.9, 0.25, 1.0, 1))
    if kind == "store":   # some shops lit in their own colour
        emc = mixc(nt, mth(nt, "GREATER_THAN", r2, 0.8), emc, mixc(nt, r3, (1.0, 0.3, 0.6, 1), (0.3, 0.8, 1.0, 1)))
    # glass: reflective, every pane slightly different (no perfect mirror)
    pane_r = mth(nt, "MULTIPLY_ADD", r2, gloss * 1.4, gloss)
    pillow = mth(nt, "MULTIPLY", mth(nt, "SINE", mth(nt, "MULTIPLY", fx, math.pi)),
                 mth(nt, "SINE", mth(nt, "MULTIPLY", fz, math.pi)))
    hgt = mth(nt, "ADD", mth(nt, "MULTIPLY", win, -1.0), mth(nt, "MULTIPLY", pillow, mth(nt, "MULTIPLY", r1, 0.25)))
    nrm = bump(nt, hgt, 0.55, 0.04)
    glass = principled(nt, base=tint, metal=metal, rough=pane_r, em=emc, es=glow, normal=nrm, spec=0.8)
    if kind == "curtain":
        mull = principled(nt, base=(0.055, 0.058, 0.062, 1), metal=0.9, rough=0.38, normal=nrm)
        span = principled(nt, base=tint, metal=metal, rough=mth(nt, "ADD", pane_r, 0.08), normal=nrm, spec=0.8)
        nonwin = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mth(nt, "LESS_THAN", fx, 0.06), nonwin.inputs[0])
        nt.links.new(span.outputs[0], nonwin.inputs[1])
        nt.links.new(mull.outputs[0], nonwin.inputs[2])
        nonwin_out = nonwin.outputs[0]
    elif kind == "punched":
        vec = scaled(nt, tc.outputs["UV"], 0.25)
        b, r, n = pbr_set(nt, "rectangular_facade_tiles", vec, tint=(0.62, 0.6, 0.6, 1))
        p = principled(nt, base=b, rough=r, normal=n)
        nonwin_out = p.outputs[0]
    elif kind == "strip":
        vec = scaled(nt, tc.outputs["UV"], 0.33)
        b, r, n = pbr_set(nt, "painted_metal_shutter", vec, tint=(0.35, 0.37, 0.4, 1), rough_mul=0.8)
        p = principled(nt, base=b, rough=r, normal=n, metal=0.6)
        nonwin_out = p.outputs[0]
    else:
        p = principled(nt, base=(0.03, 0.03, 0.032, 1), metal=0.9, rough=0.3)
        nonwin_out = p.outputs[0]
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(win, mix.inputs[0])
    nt.links.new(nonwin_out, mix.inputs[1])
    nt.links.new(glass.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def road_mat():
    """Wet asphalt with puddles and the avenue's paint (lanes, edge lines, a double yellow, crosswalks)."""
    m, nt, out = new_mat("Road")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    p = sep(nt, pos)
    x, y = p[0], p[1]
    b, r, n = pbr_set(nt, "asphalt_02", scaled(nt, pos, 0.2), tint=(0.75, 0.75, 0.78, 1), nstr=0.8)
    wetn = noise(nt, scaled(nt, pos, 0.045), 1.0, 5.0, 0.62)["Fac"]
    wet = mth(nt, "MULTIPLY_ADD", wetn, 9.0, -4.6, clamp=True)
    wet = mth(nt, "MAXIMUM", wet, 0.35)
    ax = mth(nt, "ABSOLUTE", x)
    # distance from the nearest cross street centre (every PITCH m)
    dy = mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", mth(nt, "FRACT", mth(nt, "DIVIDE", y, PITCH)), 0.5))
    dy = mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", 0.5, dy), PITCH)       # 0 at the crossing centre
    in_ave = mth(nt, "LESS_THAN", ax, AVE)
    not_x = mth(nt, "GREATER_THAN", dy, ST + 4.5)

    def band(c, w):
        return mth(nt, "LESS_THAN", mth(nt, "ABSOLUTE", mth(nt, "SUBTRACT", ax, c)), w)

    dash = mth(nt, "LESS_THAN", mth(nt, "FRACT", mth(nt, "DIVIDE", y, 12.0)), 0.45)
    lanes = mth(nt, "MULTIPLY", mth(nt, "MAXIMUM", band(3.33, 0.075), band(6.66, 0.075)), dash)
    white = mth(nt, "MAXIMUM", lanes, band(9.5, 0.09))
    white = mth(nt, "MULTIPLY", white, not_x)
    xw = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", mth(nt, "GREATER_THAN", dy, ST + 0.8), mth(nt, "LESS_THAN", dy, ST + 4.0)),
             mth(nt, "LESS_THAN", mth(nt, "FRACT", mth(nt, "DIVIDE", x, 1.1)), 0.5))
    xw = mth(nt, "MULTIPLY", xw, mth(nt, "LESS_THAN", ax, AVE - 0.4))
    white = mth(nt, "MULTIPLY", mth(nt, "MAXIMUM", white, xw), in_ave)
    yel = mth(nt, "MULTIPLY", mth(nt, "MULTIPLY", band(0.2, 0.07), not_x), in_ave)
    wear = mth(nt, "MULTIPLY_ADD", noise(nt, scaled(nt, pos, 1.3), 1.0, 3.0)["Fac"], 2.0, -0.25, clamp=True)
    white = mth(nt, "MULTIPLY", white, wear)
    yel = mth(nt, "MULTIPLY", yel, wear)
    base = mixc(nt, mth(nt, "MULTIPLY", wet, 0.55), b, (0.006, 0.006, 0.007, 1))
    base = mixc(nt, white, base, (0.62, 0.62, 0.6, 1))
    base = mixc(nt, yel, base, (0.62, 0.38, 0.04, 1))
    paint = mth(nt, "MAXIMUM", white, yel)
    rough = mixf(nt, wet, r, 0.035)
    rough = mixf(nt, paint, rough, 0.4)
    nmap = nt.nodes.new("ShaderNodeMix")
    nmap.data_type = "VECTOR"
    _in(nt, _sock(nmap.inputs, "Factor_Float"), wet)
    _in(nt, _sock(nmap.inputs, "A_Vector"), n)
    _in(nt, _sock(nmap.inputs, "B_Vector"), geo.outputs["Normal"])
    pr = principled(nt, base=base, rough=rough, normal=_sock(nmap.outputs, "Result_Vector"), spec=0.6)
    nt.links.new(pr.outputs[0], out.inputs["Surface"])
    return m


def pavers_mat():
    m, nt, out = new_mat("Sidewalk")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    b, r, n = pbr_set(nt, "concrete_wall_008", scaled(nt, pos, 0.33), tint=(0.55, 0.55, 0.56, 1))
    br = nt.nodes.new("ShaderNodeTexBrick")
    nt.links.new(pos, br.inputs["Vector"])
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Mortar Smooth"].default_value = 0.3
    br.inputs["Brick Width"].default_value = 1.5
    br.inputs["Row Height"].default_value = 1.5
    br.inputs["Color1"].default_value = (0.95, 0.95, 0.95, 1)
    br.inputs["Color2"].default_value = (0.72, 0.71, 0.7, 1)
    br.inputs["Mortar"].default_value = (0.12, 0.12, 0.12, 1)
    br.offset = 0.0
    grout = br.outputs["Fac"]
    b = mixc(nt, 1.0, b, br.outputs["Color"])
    b.node.blend_type = "MULTIPLY"
    grime = noise(nt, scaled(nt, pos, 0.6), 1.0, 6.0, 0.65)["Fac"]
    b = mixc(nt, mth(nt, "MULTIPLY_ADD", grime, 1.2, -0.45, clamp=True), b, (0.1, 0.095, 0.09, 1))
    wetn = noise(nt, scaled(nt, pos, 0.08), 1.0, 4.0, 0.6)["Fac"]
    wet = mth(nt, "MULTIPLY_ADD", wetn, 7.0, -3.4, clamp=True)
    base = mixc(nt, mth(nt, "MULTIPLY", wet, 0.5), b, (0.02, 0.02, 0.022, 1))
    rough = mixf(nt, wet, r, 0.06)
    pr = principled(nt, base=base, rough=rough, normal=bump(nt, mth(nt, "SUBTRACT", 1.0, grout), 0.6, 0.01, n))
    nt.links.new(pr.outputs[0], out.inputs["Surface"])
    return m


def roof_mat():
    m, nt, out = new_mat("Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    b, r, n = pbr_set(nt, "concrete_wall_008", scaled(nt, tc.outputs["UV"], 0.12), tint=(0.42, 0.42, 0.44, 1))
    pr = principled(nt, base=b, rough=r, normal=n)
    nt.links.new(pr.outputs[0], out.inputs["Surface"])
    return m


def led_mat(name, c1, c2, strength):
    """A billboard: a slow two-colour gradient with scan lines (generic, no real brand)."""
    m, nt, out = new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    uv = sep(nt, tc.outputs["UV"])
    nz = noise(nt, tc.outputs["UV"], 2.2, 3.0)["Fac"]
    g = mth(nt, "ADD", mth(nt, "MULTIPLY", uv[1], 0.8), mth(nt, "MULTIPLY", nz, 0.5))
    col = mixc(nt, mth(nt, "FRACT", g), c1, c2)
    scan = mth(nt, "MULTIPLY_ADD", mth(nt, "SINE", mth(nt, "MULTIPLY", uv[1], 900.0)), 0.12, 0.88)
    e = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(col, e.inputs["Color"])
    _in(nt, e.inputs["Strength"], mth(nt, "MULTIPLY", scan, strength * NEON))
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


# ----------------------------------------------------------------------------------------------- city geometry
class Acc:
    """One big mesh for the city: boxes with metric UVs, a material index and a per-building random value."""

    def __init__(self, mats):
        self.mats = mats
        self.idx = {m.name: i for i, m in enumerate(mats)}
        self.V, self.F, self.M, self.UV, self.R = [], [], [], [], []

    def box(self, x0, x1, y0, y1, z0, z1, side, top=None, rnd=0.0, bottom=False, sides=(1, 1, 1, 1)):
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        b = len(self.V)
        P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1),
             (x0, y1, z1)]
        self.V += P
        faces = []
        if sides[0]:
            faces.append(((0, 1, 5, 4), side, "-y"))
        if sides[1]:
            faces.append(((1, 2, 6, 5), side, "+x"))
        if sides[2]:
            faces.append(((2, 3, 7, 6), side, "+y"))
        if sides[3]:
            faces.append(((3, 0, 4, 7), side, "-x"))
        if top:
            faces.append(((4, 5, 6, 7), top, "top"))
        if bottom:
            faces.append(((0, 3, 2, 1), top or side, "bot"))
        for f, mat, kind in faces:
            self.F.append([b + i for i in f])
            self.M.append(self.idx[mat])
            self.R.append(rnd)
            p0 = P[f[0]]
            for i in f:
                p = P[i]
                if kind == "-y":
                    u = p[0] - p0[0]
                elif kind == "+x":
                    u = p[1] - p0[1]
                elif kind == "+y":
                    u = p0[0] - p[0]
                elif kind == "-x":
                    u = p0[1] - p[1]
                else:
                    u = p[0]
                v = p[2] if kind not in ("top", "bot") else p[1]
                self.UV.append((u, v))

    def build(self, name, coll):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.V, [], self.F)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.asarray(self.M, dtype=np.int32))
        uvl = me.uv_layers.new(name="UVMap")
        uvl.data.foreach_set("uv", np.asarray(self.UV, dtype=np.float32).ravel())
        at = me.attributes.new("rnd", "FLOAT", "FACE")
        at.data.foreach_set("value", np.asarray(self.R, dtype=np.float32))
        me.update()
        return link(bpy.data.objects.new(name, me), coll)


def street_lines(lines, main_half, other_half):
    """[(lo, hi)] of the roadway around each grid line (the avenue is x = 0)."""
    return [(c - (main_half if c == 0 else other_half), c + (main_half if c == 0 else other_half)) for c in lines]


def height_at(xc, yc):
    d = math.hypot(xc * 0.9, (yc - 900.0) * 0.75)
    h = 34.0 + 250.0 * math.exp(-(d / 760.0) ** 2) + 60.0 * math.exp(-(d / 1600.0) ** 2)
    return h


FACADES = [("Glass_teal", "curtain"), ("Glass_blue", "curtain"), ("Glass_bronze", "curtain"),
           ("Glass_dark", "curtain"), ("Concrete_win", "punched"), ("Metal_strip", "strip")]
FRONT = []   # avenue-facing building boxes: (side, x_face, y0, y1, z0, z1)
STORES = []  # avenue shopfronts near the camera: (side, x_face, y0, y1, podium top)


def build_city(coll):
    mats = [facade_mat("Glass_teal", "curtain", 1.6, 3.8, (0.05, 0.12, 0.13, 1), 0.7, dens=0.42, warm=0.55),
            facade_mat("Glass_blue", "curtain", 1.35, 3.6, (0.04, 0.07, 0.13, 1), 0.75, dens=0.38, warm=0.4),
            facade_mat("Glass_bronze", "curtain", 1.8, 4.0, (0.12, 0.08, 0.05, 1), 0.7, dens=0.45, warm=0.75),
            facade_mat("Glass_dark", "curtain", 1.2, 3.5, (0.025, 0.028, 0.032, 1), 0.8, dens=0.32, warm=0.5),
            facade_mat("Concrete_win", "punched", 2.4, 3.4, (0.03, 0.035, 0.04, 1), 0.5, dens=0.5, warm=0.7),
            facade_mat("Metal_strip", "strip", 1.5, 3.6, (0.03, 0.04, 0.05, 1), 0.6, dens=0.42, warm=0.5),
            facade_mat("Store", "store", 3.0, 5.2, (0.02, 0.02, 0.022, 1), 0.5, dens=0.95, warm=0.7, es=3.6),
            roof_mat(), pavers_mat(),
            simple("Curb", (0.3, 0.3, 0.3, 1), 0.7, nscale=40.0, nbump=0.3),
            simple("Fin", (0.06, 0.063, 0.068, 1), 0.35, metal=0.9),
            simple("Mech", (0.16, 0.165, 0.17, 1), 0.55, metal=0.4, nscale=6.0),
            emit("StripCyan", (0.15, 0.8, 1.0, 1), 14.0 * NEON), emit("StripPink", (1.0, 0.15, 0.55, 1), 14.0 * NEON),
            emit("StripWarm", (1.0, 0.6, 0.25, 1), 10.0 * NEON)]
    acc = Acc(mats)
    xs = street_lines(GX, AVE, ST)
    ys = street_lines(GY, ST, ST)
    nb = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            bx0, bx1 = xs[i][1], xs[i + 1][0]
            by0, by1 = ys[j][1], ys[j + 1][0]
            acc.box(bx0, bx1, by0, by1, 0.0, 0.15, "Curb", "Sidewalk")
            wl = AVE_WALK if abs(GX[i]) < 1 else ST_WALK
            wr = AVE_WALK if abs(GX[i + 1]) < 1 else ST_WALK
            lx0, lx1, ly0, ly1 = bx0 + wl, bx1 - wr, by0 + ST_WALK, by1 - ST_WALK
            xc, yc = (lx0 + lx1) / 2, (ly0 + ly1) / 2
            front = abs(GX[i + 1]) < 1 or abs(GX[i]) < 1
            near = front and NEAR_Y[0] - 150 < yc < NEAR_Y[1] + 450
            # split the block into lots
            ny = int(rng.choice([1, 2, 2, 3])) if not near else int(rng.choice([2, 3]))
            nx = int(rng.choice([1, 1, 2]))
            cuts_y = np.sort(rng.uniform(0.3, 0.7, ny - 1)) if ny > 1 else []
            ey = [ly0] + [ly0 + (ly1 - ly0) * c for c in cuts_y] + [ly1]
            ex = [lx0, (lx0 + lx1) / 2, lx1] if nx == 2 else [lx0, lx1]
            for a in range(len(ex) - 1):
                for b in range(len(ey) - 1):
                    x0, x1 = ex[a] + (1.2 if a else 0), ex[a + 1] - (1.2 if a < len(ex) - 2 else 0)
                    y0, y1 = ey[b] + (1.5 if b else 0), ey[b + 1] - (1.5 if b < len(ey) - 2 else 0)
                    if (LANDMARK[0] - 5 < x1 and x0 < LANDMARK[1] + 5 and LANDMARK[2] - 5 < y1 and y0 < LANDMARK[3] + 5):
                        continue
                    H = height_at(xc, yc) * rng.uniform(0.45, 1.35)
                    if rng.random() < 0.06:
                        H *= 1.6
                    if near:
                        H = max(H, rng.uniform(70, 190))
                    H = max(H, 12.0)
                    sd = 1 if abs(GX[i]) < 1 and a == 0 else (-1 if abs(GX[i + 1]) < 1 and a == len(ex) - 2 else 0)
                    building(acc, x0, x1, y0, y1, H, float(rng.random()), front and near, side=sd)
                    nb += 1
    landmark(acc)
    ob = acc.build("City", coll)
    print(f"city: {nb} buildings, {len(acc.F)} faces")
    return ob


def building(acc, x0, x1, y0, y1, H, rnd, detail, side=0):
    fac = FACADES[int(rnd * 997) % len(FACADES)][0]
    if H < 30 and rng.random() < 0.6:
        fac = "Concrete_win"
    hp = 0.0
    if H > 35:
        hp = float(rng.uniform(5.2, 5.2 * 3))
        hp = 5.2 * round(hp / 5.2)
        acc.box(x0, x1, y0, y1, 0.15, 5.35, "Store", None, rnd)
        acc.box(x0, x1, y0, y1, 5.35, hp, "Concrete_win", "Roof", rnd)
        if side and detail:
            STORES.append((side, x0 if side > 0 else x1, y0, y1, hp))
    z = max(hp, 0.15)
    ins = float(rng.uniform(0.5, 4.0)) if hp else 0.0
    tiers = int(rng.choice([1, 2, 2, 3])) if H > 60 else 1
    tops = sorted(rng.uniform(0.45, 0.85, tiers - 1)) + [1.0]
    strip = None
    if H > 55 and rng.random() < (0.55 if detail else 0.28):
        strip = str(rng.choice(["StripCyan", "StripPink", "StripWarm", "StripCyan"]))
    cx0, cx1, cy0, cy1 = x0 + ins, x1 - ins, y0 + ins, y1 - ins
    for k, f in enumerate(tops):
        zt = max(z + 6.0, H * f)
        if cx1 - cx0 < 6 or cy1 - cy0 < 6:
            break
        acc.box(cx0, cx1, cy0, cy1, z, zt, fac, "Roof", rnd)
        if strip and k == 0:   # LED strips up the corners
            for (px, py) in ((cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)):
                acc.box(px - 0.18, px + 0.18, py - 0.18, py + 0.18, z, zt, strip, strip, rnd)
        if strip and k == len(tops) - 1:   # and a crown band
            acc.box(cx0 - 0.1, cx1 + 0.1, cy0 - 0.1, cy1 + 0.1, zt - 1.4, zt - 0.8, strip, None, rnd)
        if side:
            FRONT.append((side, cx0 if side > 0 else cx1, cy0, cy1, z, zt))
        if detail and fac.startswith("Glass") and side:
            fins(acc, side, cx0 if side > 0 else cx1, cy0, cy1, z, zt, rnd)
        # a slab edge at the setback
        acc.box(cx0 - 0.25, cx1 + 0.25, cy0 - 0.25, cy1 + 0.25, zt, zt + 0.6, "Fin", "Roof", rnd)
        z = zt + 0.6
        d = float(rng.uniform(1.5, 6.0))
        cx0, cx1, cy0, cy1 = cx0 + d, cx1 - d, cy0 + d, cy1 - d
    # rooftop plant and, on tall ones, a mast with a warning light (added as instances later)
    if cx1 - cx0 > 4 and cy1 - cy0 > 4:
        for _ in range(int(rng.integers(1, 4))):
            w, d = rng.uniform(2, 6), rng.uniform(2, 6)
            px, py = rng.uniform(cx0, max(cx0 + 0.1, cx1 - w)), rng.uniform(cy0, max(cy0 + 0.1, cy1 - d))
            acc.box(px, px + w, py, py + d, z, z + rng.uniform(1.5, 4.5), "Mech", "Mech", rnd)
    if H > 150:
        MASTS.append(((cx0 + cx1) / 2, (cy0 + cy1) / 2, z, float(rng.uniform(12, 35))))


MASTS = []


def fins(acc, side, xf, y0, y1, z0, z1, rnd):
    step = float(rng.choice([3.0, 4.5, 6.0]))
    depth = float(rng.uniform(0.35, 0.8))
    n = int((y1 - y0) / step)
    for k in range(1, n):
        y = y0 + k * step
        if side > 0:
            acc.box(xf - depth, xf, y - 0.15, y + 0.15, z0, z1, "Fin", "Fin", rnd)
        else:
            acc.box(xf, xf + depth, y - 0.15, y + 0.15, z0, z1, "Fin", "Fin", rnd)


def landmark(acc):
    x0, x1, y0, y1, H = LANDMARK
    acc.box(x0 - 4, x1 + 4, y0 - 4, y1 + 4, 0.15, 14.0, "Store", "Roof", 0.31)
    z, ins = 14.0, 0.0
    for f, d in ((0.42, 0.0), (0.68, 3.5), (0.86, 7.0), (0.97, 10.5)):
        zt = H * f
        acc.box(x0 + d, x1 - d, y0 + d, y1 - d, z, zt, "Glass_blue", "Roof", 0.31)
        FRONT.append((1, x0 + d, y0 + d, y1 - d, z, zt))
        acc.box(x0 + d - 0.4, x1 - d + 0.4, y0 + d - 0.4, y1 - d + 0.4, zt, zt + 1.2, "Fin", "Roof", 0.31)
        z = zt + 1.2
    acc.box(x0 + 14, x1 - 14, y0 + 14, y1 - 14, z, H, "Glass_dark", "Roof", 0.31)
    MASTS.append(((x0 + x1) / 2, (y0 + y1) / 2, H, 60.0))


def ground(coll):
    m = road_mat()
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6000.0)
    return bm_obj("Ground", bm, [m], coll)


def city_dressing(coll):
    """Streetlights, signals, masts, skybridges, neon blade signs and billboards along the avenue."""
    mats = {
        "pole": simple("Pole", (0.05, 0.052, 0.055, 1), 0.4, metal=0.8, nscale=30.0),
        "lamp": emit("LampHead", (0.95, 0.9, 0.82, 1), 40.0),
        "red": emit("SigRed", (1.0, 0.05, 0.02, 1), 30.0),
        "green": emit("SigGreen", (0.1, 1.0, 0.45, 1), 30.0),
        "mastlight": emit("MastLight", (1.0, 0.03, 0.02, 1), 120.0),
    }
    bm = bmesh.new()
    lights = []
    for y in np.arange(NEAR_Y[0] - 300, NEAR_Y[1] + 600, 32.0):
        if abs((y + PITCH / 2) % PITCH - PITCH / 2) < ST + 2:
            continue
        for s in (-1, 1):
            x = s * (AVE + 0.7)
            cyl(bm, 0.12, 9.0, (x, y, 4.65), seg=10, mat=0)
            box(bm, (2.8, 0.18, 0.18), (x - s * 1.3, y, 9.0), mat=0)
            box(bm, (0.9, 0.32, 0.08), (x - s * 2.4, y, 8.88), mat=1)
            if NEAR_Y[0] < y < NEAR_Y[1]:
                lights.append((x - s * 2.4, y, 8.7))
    for gy in GY:
        if not (NEAR_Y[0] - 100 < gy < NEAR_Y[1] + 300):
            continue
        for s in (-1, 1):
            x, y = s * (AVE + 0.8), gy - s * (ST + 2.5)
            cyl(bm, 0.16, 6.5, (x, y, 3.4), seg=10, mat=0)
            box(bm, (7.5, 0.2, 0.2), (x - s * 3.75, y, 6.4), mat=0)
            for k, hx in enumerate((x - s * 3.0, x - s * 6.5)):
                box(bm, (0.36, 0.3, 1.05), (hx, y, 5.75), mat=0)
                box(bm, (0.24, 0.05, 0.24), (hx, y - s * 0.17, 6.05 if s > 0 else 5.45), mat=2 if s > 0 else 3)
    for (x, y, z, h) in MASTS:
        cyl(bm, 0.35, h, (x, y, z + h / 2), seg=8, mat=0)
        cyl(bm, 0.6, 0.6, (x, y, z + h + 0.3), seg=8, mat=4)
    o = bm_obj("Street", bm, [mats["pole"], mats["lamp"], mats["red"], mats["green"], mats["mastlight"]], coll)
    for (x, y, z) in ([] if os.environ.get("UC_NOSL") else lights):
        lt = bpy.data.lights.new("SL", "SPOT")
        lt.energy = 900.0
        lt.spot_size = math.radians(120)
        lt.spot_blend = 0.6
        lt.color = (1.0, 0.86, 0.7)
        lt.use_shadow = True
        lo = link(bpy.data.objects.new("SL", lt), coll)
        lo.location = (x, y, z)
        try:
            lo.visible_glossy = False
        except AttributeError:
            pass
    skybridges(coll)
    neon(coll)
    billboards(coll)
    return o


def front_box(side, y, z):
    """The avenue-facing box at (y, z) on one side: returns its facade x, or None."""
    best = None
    for (s, xf, y0, y1, z0, z1) in FRONT:
        if s == side and y0 <= y <= y1 and z0 <= z <= z1:
            if best is None or abs(xf) < abs(best):
                best = xf
    return best


def skybridges(coll):
    glass = bpy.data.materials["Glass_dark"]
    strip = emit("BridgeStrip", (0.6, 0.85, 1.0, 1), 25.0)
    frame = bpy.data.materials["Fin"]
    acc = Acc([glass, frame, strip])
    for (y, z, h, w) in ((452.0, 38.0, 5.0, 7.0), (782.0, 64.0, 6.0, 9.0)):
        xl, xr = front_box(-1, y, z + 2) or -16.0, front_box(1, y, z + 2) or 16.0
        acc.box(xl, xr, y - w / 2, y + w / 2, z, z + h, "Glass_dark", "Fin", 0.5, bottom=True)
        acc.box(xl, xr, y - w / 2 - 0.3, y + w / 2 + 0.3, z - 0.8, z, "Fin", "Fin", 0.5, bottom=True)
        for yy in (y - w / 2 - 0.35, y + w / 2 + 0.05):
            acc.box(xl, xr, yy, yy + 0.3, z - 0.55, z - 0.35, "BridgeStrip", "BridgeStrip", 0.5, bottom=True)
    acc.build("Skybridges", coll)


SIGN_WORDS = ["HOTEL", "24H", "RAMEN", "PARKING", "OPEN", "BAR", "PHARMACY", "TAXI", "NOODLES", "ARCADE", "CLINIC",
              "LOUNGE", "DINER", "KARAOKE", "MARKET", "SUSHI", "CAFE", "GARAGE"]
NEON_COLS = [(1.0, 0.12, 0.5, 1), (0.1, 0.85, 1.0, 1), (1.0, 0.5, 0.08, 1), (0.6, 0.25, 1.0, 1), (0.25, 1.0, 0.6, 1)]


def font():
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/bahnschrift.ttf"):
        if os.path.exists(f):
            return bpy.data.fonts.load(f, check_existing=True)
    return None


def text_obj(word, size, col_mat, coll, loc, rot, extrude=0.03):
    cu = bpy.data.curves.new("T_" + word, "FONT")
    cu.body = word
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    f = font()
    if f:
        cu.font = f
    cu.materials.append(col_mat)
    o = link(bpy.data.objects.new("T_" + word, cu), coll)
    o.location = loc
    o.rotation_euler = rot
    return o


def neon(coll):
    back = simple("SignBack", (0.02, 0.02, 0.022, 1), 0.35, metal=0.6)
    nmats = [emit(f"Neon{i}", c, 28.0 * NEON) for i, c in enumerate(NEON_COLS)]
    bm = bmesh.new()
    k = 0
    for y in np.arange(NEAR_Y[0] + 10, NEAR_Y[1] - 20, 23.0):
        for s in (-1, 1):
            if rng.random() < 0.3:
                continue
            xf = front_box(s, y + 0.5, 12.0)
            if xf is None:
                continue
            word = SIGN_WORDS[k % len(SIGN_WORDS)]
            k += 1
            nm = nmats[int(rng.integers(len(nmats)))]
            zc = float(rng.uniform(9.0, 20.0))
            if rng.random() < 0.55:   # blade sign: letters stacked, sticking out over the sidewalk
                L = len(word)
                hh = L * 1.25 + 0.8
                out = -s * 1.1
                box(bm, (1.6, 0.45, hh), (xf + out, y, zc), mat=0)
                for i, ch in enumerate(word):
                    zz = zc + hh / 2 - 0.9 - i * 1.25
                    text_obj(ch, 1.05, nm, coll, (xf + out, y - 0.24, zz), (math.pi / 2, 0, 0))
            else:                     # flat sign over the storefront, facing the avenue
                w = len(word) * 1.2 + 1.2
                box(bm, (0.3, w, 1.9), (xf - s * 0.15, y, 6.6), mat=0)
                text_obj(word, 1.3, nm, coll, (xf - s * 0.33, y, 6.6), (math.pi / 2, 0, -s * math.pi / 2))
    bm_obj("SignBacks", bm, [back], coll)


def billboards(coll):
    specs = [((1.0, 0.1, 0.45, 1), (0.2, 0.5, 1.0, 1)), ((0.1, 0.9, 1.0, 1), (0.5, 0.2, 1.0, 1)),
             ((1.0, 0.55, 0.1, 1), (1.0, 0.1, 0.3, 1))]
    mats = [led_mat(f"LED{i}", a, b, 9.0) for i, (a, b) in enumerate(specs)]
    for i, (s, y, z, w, h) in enumerate(((1, 330.0, 26.0, 14.0, 22.0), (-1, 610.0, 34.0, 16.0, 26.0),
                                          (1, 905.0, 48.0, 18.0, 30.0), (-1, 170.0, 20.0, 12.0, 18.0),
                                          (-1, 1010.0, 60.0, 20.0, 32.0))):
        xf = front_box(s, y, z)
        if xf is None:
            continue
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
        o = bm_obj(f"Billboard{i}", bm, [mats[i % len(mats)]], coll)
        o.scale = (w, h, 1)
        o.location = (xf - s * 0.35, y, z)
        o.rotation_euler = (math.pi / 2, 0, -s * math.pi / 2)
        me = o.data
        uvl = me.uv_layers.new(name="UVMap")
        uvl.data.foreach_set("uv", np.array([0, 0, 1, 0, 1, 1, 0, 1], dtype=np.float32))


# ----------------------------------------------------------------------------------------------- traffic
CAR_COLS = [(0.6, 0.6, 0.62, 1), (0.02, 0.02, 0.022, 1), (0.5, 0.04, 0.03, 1), (0.85, 0.85, 0.86, 1),
            (0.05, 0.12, 0.25, 1), (0.25, 0.25, 0.27, 1)]


def car(coll, x, y, heading, col_i):
    paint = bpy.data.materials.get(f"CarPaint{col_i}") or simple(f"CarPaint{col_i}", CAR_COLS[col_i], 0.25,
                                                                  metal=0.5, coat=0.8)
    glass = bpy.data.materials.get("CarGlass") or simple("CarGlass", (0.01, 0.012, 0.015, 1), 0.04, coat=1.0)
    tire = bpy.data.materials.get("CarTire") or simple("CarTire", (0.02, 0.02, 0.02, 1), 0.6)
    head = bpy.data.materials.get("CarHead") or emit("CarHead", (1.0, 0.95, 0.85, 1), 60.0)
    tail = bpy.data.materials.get("CarTail") or emit("CarTail", (1.0, 0.02, 0.01, 1), 35.0)
    L, W = float(rng.uniform(4.3, 4.9)), float(rng.uniform(1.78, 1.9))
    bm = bmesh.new()
    box(bm, (W, L, 0.62), (0, 0, 0.62), mat=0)
    r = box(bm, (W * 0.86, L * 0.5, 0.5), (0, -L * 0.06, 1.17), mat=1)
    top = [v for v in r["verts"] if v.co.z > 1.3]
    for v in top:
        v.co.x *= 0.9
        v.co.y = v.co.y * 0.72 - L * 0.02
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(bm, 0.33, 0.24, (sx * (W / 2 - 0.08), sy * L * 0.32, 0.33), rot=roty(math.pi / 2), seg=16, mat=2)
        box(bm, (0.36, 0.04, 0.1), (sx * (W / 2 - 0.28), L / 2 + 0.005, 0.78), mat=3)
        box(bm, (0.42, 0.04, 0.09), (sx * (W / 2 - 0.26), -L / 2 - 0.005, 0.8), mat=4)
    o = bm_obj("Car", bm, [paint, glass, tire, head, tail], coll)
    mod = o.modifiers.new("bev", "BEVEL")
    mod.width = 0.06
    mod.segments = 2
    o.location = (x, y, 0.0)
    o.rotation_euler = (0, 0, heading)
    return o


def traffic(coll):
    sys.path.insert(0, HERE)
    import lux_vehicle
    MODELS = lux_vehicle.traffic_models(globals())
    cars = []
    for k in range(70):
        lane = int(rng.choice([-3, -2, -1, 1, 2, 3]))
        x = lane * 3.33 - math.copysign(1.66, lane)
        y = float(rng.uniform(NEAR_Y[0], NEAR_Y[1] + 300))
        if abs(y - VEH["y"]) < 14 and lane > 0:
            continue
        e = bpy.data.objects.new("Car", None)
        e.instance_type = "COLLECTION"
        e.instance_collection = MODELS[int(rng.integers(len(MODELS)))]
        e.location = (x + float(rng.uniform(-0.25, 0.25)), y, 0.0)
        e.rotation_euler = (0, 0, 0.0 if lane > 0 else math.pi)
        coll.objects.link(e)
        cars.append(e)
    return cars


# ----------------------------------------------------------------------------------------------- the ZUREL vehicle
def svg_paths(path):
    """The logo SVG is plain M/L/Z polygons: returns [[(x, y), ...] per subpath] per <path>, in SVG units."""
    txt = open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'translate\(([-\d.]+) ([-\d.]+)\)"><g transform="scale\(([-\d.]+)\)"><path[^>]* d="([^"]+)"',
                         txt):
        tx, ty, s, d = float(m.group(1)), float(m.group(2)), float(m.group(3)), m.group(4)
        polys = []
        for sub in re.findall(r"M[^Z]+Z", d):
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", sub)]
            pts = [(tx + s * nums[i], ty + s * nums[i + 1]) for i in range(0, len(nums) - 1, 2)]
            polys.append(pts)
        out.append(polys)
    return out


def decal(name, polys, to3d, thick, mat, coll, parent):
    bm = bmesh.new()
    for poly in polys:
        vs = [bm.verts.new(to3d(x, y, 0.0)) for (x, y) in poly]
        es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    geo = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    nv = [v for v in geo["geom"] if isinstance(v, bmesh.types.BMVert)]
    off = Vector(to3d(0, 0, thick)) - Vector(to3d(0, 0, 0))
    bmesh.ops.translate(bm, vec=off, verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm_obj(name, bm, [mat], coll, parent)


def arch_pts(yc, zc=0.46, r=0.585):
    return [(yc + r * math.cos(math.radians(a)), zc + r * math.sin(math.radians(a)))
            for a in (186, 162, 138, 112, 90, 68, 42, 18, -6)]


def build_vehicle(coll):
    M = {
        "paint": vehicle_paint(),
        "glass": simple("VGlass", (0.008, 0.009, 0.011, 1), 0.02, coat=1.0),
        "liner": simple("VLiner", (0.012, 0.012, 0.013, 1), 0.75, nscale=60.0, nbump=0.4),
        "trim": simple("VTrim", (0.02, 0.021, 0.023, 1), 0.55, nscale=90.0, nbump=0.25),
        "head": emit("VHead", (1.0, 0.97, 0.92, 1), 30.0),
        "drl": emit("VDrl", (0.35, 0.65, 1.0, 1), 25.0),
        "tail": emit("VTail", (1.0, 0.03, 0.02, 1), 40.0),
        "logo": simple("VLogo", (0.86, 0.88, 0.9, 1), 0.28, coat=0.7),
        "accent": simple("VAccent", ACCENT, 0.3, coat=0.7),
        "rubber": simple("VTire", (0.016, 0.016, 0.017, 1), 0.62, nscale=120.0, nbump=0.2),
        "rim": simple("VRim", (0.045, 0.047, 0.05, 1), 0.26, metal=1.0),
        "disc": simple("VDisc", (0.35, 0.35, 0.36, 1), 0.35, metal=1.0, nscale=200.0),
        "alu": simple("VAlu", (0.55, 0.56, 0.58, 1), 0.3, metal=1.0),
        "white": simple("VWhite", (0.8, 0.8, 0.82, 1), 0.35, coat=0.5),
        "lens": simple("VLens", (0.0, 0.0, 0.0, 1), 0.01, coat=1.0),
    }
    root = link(bpy.data.objects.new("Vehicle", None), coll)
    # --- lower hull: side profile with angular wheel arches, extruded across the width
    prof = [(-2.48, 0.42)] + arch_pts(-1.62) + arch_pts(1.62) + [(2.42, 0.42), (2.63, 0.57), (2.61, 0.97),
                                                                 (2.36, 1.08), (0.92, 1.16), (-2.50, 1.16),
                                                                 (-2.63, 1.03), (-2.63, 0.58)]
    bm = bmesh.new()
    vs = [bm.verts.new((-1.0, y, z)) for (y, z) in prof]
    f = bm.faces.new(vs)
    geo = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(2.0, 0, 0), verts=[v for v in geo["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for fc in bm.faces:
        c = fc.calc_center_median()
        if fc.normal.z < -0.3 or (abs(fc.normal.x) < 0.5 and c.z < 1.0 and fc.normal.z < 0.95 and
                                  min(abs(c.y - 1.62), abs(c.y + 1.62)) < 0.62 and c.z > 0.41):
            fc.material_index = 1
    hull = bm_obj("Hull", bm, [M["paint"], M["liner"]], coll, root, smooth=True)
    bev = hull.modifiers.new("bev", "BEVEL")
    bev.width = 0.035
    bev.segments = 3
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(25)
    bev.harden_normals = True
    # --- cabin: a raked, chamfered greenhouse with inset glass
    bm = bmesh.new()
    B = [(-0.97, -2.42, 1.16), (0.97, -2.42, 1.16), (0.97, 0.86, 1.16), (-0.97, 0.86, 1.16)]
    T = [(-0.80, -2.18, 1.92), (0.80, -2.18, 1.92), (0.80, -0.22, 1.92), (-0.80, -0.22, 1.92)]
    vb = [bm.verts.new(p) for p in B]
    vt = [bm.verts.new(p) for p in T]
    sides = [bm.faces.new((vb[0], vb[1], vt[1], vt[0])), bm.faces.new((vb[1], vb[2], vt[2], vt[1])),
             bm.faces.new((vb[2], vb[3], vt[3], vt[2])), bm.faces.new((vb[3], vb[0], vt[0], vt[3]))]
    bm.faces.new((vt[0], vt[1], vt[2], vt[3]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ins = bmesh.ops.inset_individual(bm, faces=sides, thickness=0.075, depth=-0.012)
    for fc in sides:
        fc.material_index = 1
    cab = bm_obj("Cabin", bm, [M["paint"], M["glass"]], coll, root)
    bev = cab.modifiers.new("bev", "BEVEL")
    bev.width = 0.03
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(20)
    # --- bolt-on parts: bumpers, grille, lights, steps, pillars, flares, roof sensors
    bm = bmesh.new()
    tr, hd, dr, tl, ac, li, al, wh, gl, ln = range(10)
    box(bm, (2.12, 0.34, 0.3), (0, 2.66, 0.5), mat=tr)
    box(bm, (1.5, 0.3, 0.08), (0, 2.6, 0.33), rot=rotx(-0.5), mat=al)
    box(bm, (2.1, 0.3, 0.28), (0, -2.68, 0.52), mat=tr)
    box(bm, (1.3, 0.05, 0.22), (0, 2.625, 0.75), mat=tr)
    for k in range(5):
        box(bm, (1.24, 0.03, 0.018), (0, 2.645, 0.67 + k * 0.04), mat=al)
    box(bm, (1.86, 0.03, 0.045), (0, 2.622, 0.915), mat=hd)
    box(bm, (1.96, 0.03, 0.014), (0, 2.624, 0.955), mat=dr)
    box(bm, (1.9, 0.03, 0.05), (0, -2.645, 0.96), mat=tl)
    for sx in (-1, 1):
        box(bm, (0.035, 2.0, 0.08), (sx * 1.05, 0.0, 0.36), mat=tr)                 # side step
        box(bm, (0.03, 0.09, 0.76), (sx * 0.9, -0.98, 1.53), rot=roty(-sx * 0.22), mat=0)
        for yc in (-1.62, 1.62):                                                       # angular fender flares
            P = arch_pts(yc, 0.46, 0.64)
            for a, b in zip(P[:-1], P[1:]):
                mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                ln_ = math.hypot(b[0] - a[0], b[1] - a[1])
                ang = math.atan2(b[1] - a[1], b[0] - a[0])
                box(bm, (0.07, ln_ + 0.02, 0.11), (sx * 1.02, mid[0], mid[1]), rot=rotx(ang), mat=tr)
        box(bm, (0.14, 0.12, 0.09), (sx * 1.06, 0.78, 1.42), mat=tr)                 # camera wing
        box(bm, (0.02, 0.06, 0.05), (sx * 1.13, 0.83, 1.42), mat=ln)
        box(bm, (0.022, 4.9, 0.03), (sx * 1.006, -0.05, 1.0), mat=li)                # character line
        for yy in (0.86, -0.97, -2.02):                                                # door shut lines
            box(bm, (0.006, 0.008, 0.62), (sx * 1.0015, yy, 0.8), mat=li)
    # roof: rack, lidar, GPS dome, corner cameras, light bar
    box(bm, (1.5, 1.7, 0.05), (0, -1.2, 1.97), mat=tr)
    for sx in (-1, 1):
        box(bm, (0.05, 1.8, 0.05), (sx * 0.72, -1.2, 2.02), mat=al)
    box(bm, (1.6, 0.12, 0.08), (0, -0.28, 2.0), mat=tr)
    box(bm, (1.4, 0.03, 0.04), (0, -0.215, 2.0), mat=hd)
    cyl(bm, 0.1, 0.16, (0, -0.55, 2.07), seg=24, mat=tr)
    cyl(bm, 0.17, 0.05, (0, -0.55, 2.17), seg=32, mat=al)
    cyl(bm, 0.16, 0.12, (0, -0.55, 2.255), seg=32, mat=gl)
    cyl(bm, 0.17, 0.035, (0, -0.55, 2.33), seg=32, mat=al)
    for sx, sy in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
        box(bm, (0.12, 0.14, 0.1), (sx * 0.66, -1.2 + sy * 0.78, 2.05), mat=tr)
        box(bm, (0.06, 0.02, 0.05), (sx * 0.66, -1.2 + sy * 0.86, 2.05), mat=ln)
    parts = bm_obj("Parts", bm, [M["trim"], M["head"], M["drl"], M["tail"], M["accent"], M["liner"], M["alu"],
                                 M["white"], M["glass"], M["lens"]], coll, root)
    pb = parts.modifiers.new("bev", "BEVEL")
    pb.width = 0.008
    pb.segments = 2
    # GPS antenna dome: the receiver the whole story is about
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.13,
                              matrix=Matrix.Translation((0, -1.62, 2.0)) @ Matrix.Diagonal((1, 1.25, 0.55, 1)))
    gps = bm_obj("GPSDome", bm, [M["white"]], coll, root, smooth=True)
    # --- branding: the ZUREL logo as real paint-thick geometry from the brand SVG
    paths = svg_paths(LOGO_SVG)
    allp = [p for ps in paths for poly in ps for p in poly]
    sx0, sx1 = min(p[0] for p in allp), max(p[0] for p in allp)
    sy0, sy1 = min(p[1] for p in allp), max(p[1] for p in allp)
    cxs, cys = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    W = 1.18
    s = W / (sx1 - sx0)
    polys = [poly for ps in paths for poly in ps]
    for side in (1, -1):
        def to3d(x, y, d, side=side):
            return (side * (1.0 + 0.002 + d), side * (x - cxs) * s - 0.02, 0.80 - (y - cys) * s)
        decal(f"LogoDoor{'R' if side > 0 else 'L'}", polys, to3d, 0.0015, M["logo"], coll, root)
        # a ZUREL-blue pinstripe under it
        bm = bmesh.new()
        box(bm, (0.004, 2.0, 0.035), (side * 1.002, 0.0, 0.52), mat=0)
        bm_obj("Stripe", bm, [M["accent"]], coll, root)
    mark = paths[0]
    mx = [p for poly in mark for p in poly]
    mcx, mcy = (min(p[0] for p in mx) + max(p[0] for p in mx)) / 2, (min(p[1] for p in mx) + max(p[1] for p in mx)) / 2
    ms = 0.5 / (max(p[0] for p in mx) - min(p[0] for p in mx))

    def hood(x, y, d):
        yy = 1.75 + (y - mcy) * ms
        zz = 1.16 + (yy - 0.92) * (1.08 - 1.16) / (2.36 - 0.92)
        return (-(x - mcx) * ms, yy, zz + 0.004 + d)
    decal("LogoHood", mark, hood, 0.0015, M["logo"], coll, root)
    word = paths[1]
    wx = [p for poly in word for p in poly]
    wcx, wcy = (min(p[0] for p in wx) + max(p[0] for p in wx)) / 2, (min(p[1] for p in wx) + max(p[1] for p in wx)) / 2
    ws = 0.62 / (max(p[0] for p in wx) - min(p[0] for p in wx))
    decal("LogoRear", word, lambda x, y, d: ((x - wcx) * ws, -2.632 - 0.002 - d, 0.8 - (y - wcy) * ws), 0.0015,
          M["logo"], coll, root)
    # --- wheels
    wheels = []
    for sx in (-1, 1):
        for yc in (-1.62, 1.62):
            wheels.append(wheel(M, coll, root, (sx * 0.86, yc, 0.46), sx))
    return root, wheels


def vehicle_paint():
    """Dark graphite with a satin clear coat, fine orange peel, and road dust on the lower body."""
    m, nt, out = new_mat("VPaint")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    z = sep(nt, obj)[2]
    nz = noise(nt, obj, 3.0, 8.0, 0.6)["Fac"]
    dust = mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", 0.78, z, clamp=True), 2.6, clamp=True)
    dust = mth(nt, "MULTIPLY", dust, mth(nt, "MULTIPLY_ADD", nz, 1.6, -0.3, clamp=True))
    base = mixc(nt, dust, (0.085, 0.09, 0.098, 1), (0.13, 0.12, 0.105, 1))
    rough = mixf(nt, dust, mth(nt, "MULTIPLY_ADD", nz, 0.08, 0.26), 0.75)
    peel = noise(nt, obj, 220.0, 2.0)["Fac"]
    nrm = bump(nt, peel, 0.06, 0.002)
    p = principled(nt, base=base, metal=0.7, rough=rough, coat=mixf(nt, dust, 0.8, 0.1), coat_rough=0.07,
                   normal=nrm)
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def wheel(M, coll, root, at, side):
    hub = link(bpy.data.objects.new("Wheel", None), coll)
    hub.parent = root
    hub.location = at
    bm = bmesh.new()
    # tyre: lathe profile around the axle (X)
    prof = [(-0.165, 0.33), (-0.172, 0.39), (-0.16, 0.44), (-0.13, 0.462), (0.13, 0.462), (0.16, 0.44),
            (0.172, 0.39), (0.165, 0.33)]
    seg = 72
    rings = []
    for (x, r) in prof:
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(bm.verts.new((x, r * math.cos(a), r * math.sin(a))))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
    for f in bm.faces:
        f.material_index = 0
    # tread blocks, two staggered rows
    for k in range(40):
        for row, off in ((-0.07, 0.0), (0.07, 0.5)):
            a = 2 * math.pi * (k + off) / 40
            box(bm, (0.11, 0.06, 0.022), (row, 0.469 * math.cos(a), 0.469 * math.sin(a)),
                rot=rotx(a + math.pi / 2), mat=0)
    # rim: barrel, six angular spokes, centre cap, disc and a ZUREL-blue caliper
    cyl(bm, 0.335, 0.3, (0, 0, 0), rot=roty(math.pi / 2), seg=48, mat=1)
    for k in range(6):
        a = 2 * math.pi * k / 6
        box(bm, (0.05, 0.3, 0.075), (side * 0.13, 0.16 * math.cos(a), 0.16 * math.sin(a)),
            rot=rotx(a), mat=1)
    cyl(bm, 0.08, 0.06, (side * 0.13, 0, 0), rot=roty(math.pi / 2), seg=24, mat=1)
    cyl(bm, 0.27, 0.025, (-side * 0.02, 0, 0), rot=roty(math.pi / 2), seg=48, mat=2)
    o = bm_obj("Tyre", bm, [M["rubber"], M["rim"], M["disc"]], coll, hub, smooth=False)
    bm = bmesh.new()
    box(bm, (0.08, 0.18, 0.12), (side * 0.02, 0.12, 0.2), mat=0)
    cal = bm_obj("Caliper", bm, [M["accent"]], coll, root)
    cal.location = Vector(at)
    return hub


# ----------------------------------------------------------------------------------------------- world, beam
def sun_dir_from_hdri(path):
    im = bpy.data.images.load(path, check_existing=True)
    w, h = im.size
    if w * h > 2048 * 1024:   # analyse a smaller copy
        im2 = im.copy()
        im2.scale(1024, 512)
        im = im2
        w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(px)
    lum = px.reshape(h, w, 4)[..., :3].sum(-1)
    row, col = np.unravel_index(int(np.argmax(lum)), lum.shape)
    u, v = (col + 0.5) / w, (row + 0.5) / h
    a, e = (0.5 - u) * 2 * math.pi, (v - 0.5) * math.pi
    d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    return d, float(lum.max())


def build_world():
    w = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    path = os.path.join(PH, "hdri", f"{HDRI}_4k.hdr")
    d, peak = sun_dir_from_hdri(path)
    az = math.atan2(d.y, d.x)
    rot = az - math.radians(SUN_AZ)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path, check_existing=True)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = WORLD_GAIN
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    w.mist_settings.start = 20.0
    w.mist_settings.depth = 1800.0
    w.mist_settings.falloff = "LINEAR"
    el = math.degrees(math.asin(max(-1, min(1, d.z))))
    if SUNLAMP > 0:   # a warm low sun matched to the sky: gold on the upper floors, the canyon in shadow
        e = math.radians(max(el, 3.0) + 2.0)
        a = math.radians(SUN_AZ)
        dw = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        lt = bpy.data.lights.new("Sun", "SUN")
        lt.energy = SUNLAMP
        lt.color = (1.0, 0.6, 0.36)
        lt.angle = math.radians(0.8)
        so = link(bpy.data.objects.new("Sun", lt))
        so.rotation_euler = dw.to_track_quat("Z", "Y").to_euler()
    print(f"sky: {HDRI} sun elevation {el:.1f} deg, rotated {math.degrees(rot):.1f} deg, peak {peak:.0f}")


def beam_path():
    """Sky -> landmark tower -> bounces between the avenue's glass -> the vehicle's GPS dome."""
    pts = [Vector((-650.0, 2400.0, 3200.0))]
    pts.append(Vector((LANDMARK[0], LANDMARK[2] + 10, 310.0)))
    for (s, y, z) in ((-1, 830.0, 175.0), (1, 600.0, 105.0), (-1, 420.0, 48.0)):
        xf = front_box(s, y, z)
        pts.append(Vector((xf if xf is not None else s * 16.0, y, z)))
    pts.append(Vector((VEH["x"], VEH["y"], 0.0)) + GPS_LOCAL[0])
    return pts


def build_beam(coll):
    mat = emit("Beam", (0.55, 0.85, 1.0, 1), 120.0)
    flare = emit("Flare", (0.7, 0.9, 1.0, 1), 300.0)
    P = beam_path()
    objs = []
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        bm = bmesh.new()
        d = b - a
        r = 1.4 if i == 0 else 0.45
        cyl(bm, r, d.length, (a + b) / 2, d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4(), seg=12)
        o = bm_obj(f"Beam{i}", bm, [mat], coll)
        o.visible_shadow = False
        objs.append(o)
    for i, p in enumerate(P[1:-1]):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=2.2 if i == 0 else 1.2,
                                  matrix=Matrix.Translation(p))
        o = bm_obj(f"Flare{i}", bm, [flare], coll)
        o.visible_shadow = False
        lt = bpy.data.lights.new("BounceLight", "POINT")
        lt.energy = 1.5e5 if i == 0 else 2.5e4
        lt.color = (0.6, 0.85, 1.0)
        lt.shadow_soft_size = 2.0
        lo = link(bpy.data.objects.new("BounceLight", lt), coll)
        lo.location = p + (Vector((-1, 0, 0)) * 4 if i == 0 else Vector((0, 0, 0)))
    return objs


# ----------------------------------------------------------------------------------------------- cameras, render
def camera(name, loc, target, lens, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 20000.0
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else (Vector(target) - Vector(loc)).length
    o = link(bpy.data.objects.new(name, cd))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def views():
    vx, vy = VEH["x"], VEH["y"]
    return {
        "wide": ((-2.0, -300.0, 135.0), (8.0, 1100.0, 175.0), 24.0, 11.0, None),
        "chase": ((vx - 1.4, vy - 7.8, 1.45), (vx + 0.4, vy + 14.0, 1.75), 26.0, 5.6, 7.9),
        "front3q": ((vx + 4.6, vy + 6.8, 0.75), (vx - 0.2, vy, 1.0), 32.0, 5.6, None),
        "ped": ((vx + 7.75, vy - 6.0, 1.55), (vx + 9.7, vy + 22.0, 1.05), 40.0, 4.0, None),
        "pedc": ((vx + 7.9, vy + 1.0, 1.45), (vx + 9.8, vy + 6.5, 1.0), 55.0, 3.2, None),
        "walk": ((vx + 8.6, vy - 4.0, 1.65), (vx + 10.6, vy + 40.0, 3.2), 26.0, 5.6, None),
        "side": ((vx + 7.5, vy + 0.3, 0.9), (vx, vy + 0.1, 0.8), 40.0, 4.0, None),
        "studio": ((vx + 6.2, vy + 5.4, 1.6), (vx, vy - 0.1, 0.75), 35.0, 5.6, None),
        "profile": ((vx + 10.0, vy + 0.0, 0.85), (vx, vy, 0.8), 35.0, 5.6, None),
        "back": ((vx - 5.0, vy - 6.0, 1.7), (vx, vy - 0.6, 0.8), 35.0, 5.6, None),
        "rear3q": ((vx - 3.8, vy - 5.6, 1.3), (vx, vy - 0.4, 0.9), 35.0, 4.0, None),
        "detail": ((vx + 3.3, vy + 1.3, 0.72), (vx + 1.0, vy - 0.15, 0.72), 50.0, 4.0, None),
        "canyon": ((vx - 6.0, vy + 60.0, 2.2), (-4.0, 640.0, 150.0), 16.0, 16.0, None),
    }


def setup_render(q, res=None):
    sc = bpy.context.scene
    samples, thr, pct = QUALITY[q]
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if os.environ.get("UC_LAND") else (1080, 1920)
    sc.render.resolution_percentage = int(res) if res else pct
    sc.render.fps = FPS
    cy = sc.cycles
    picked = None
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == backend]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == backend or (d.type == "CPU" and os.environ.get("UC_HYBRID", "0") == "1")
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
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 8, int(os.environ.get("UC_DB", "2")), int(os.environ.get("UC_GB", "4"))
    cy.transmission_bounces, cy.transparent_max_bounces = 4, 8
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.blur_glossy = 0.6
    cy.sample_clamp_indirect = 8.0
    sc.render.use_persistent_data = True
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = os.environ.get("UC_LOOK", "AgX - Medium High Contrast")
    sc.view_settings.exposure = EXPOSURE
    sc.view_layers[0].use_pass_mist = True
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


def cmath(nt, op, a, b):
    n = nt.nodes.new("CompositorNodeMath")
    n.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = float(x)
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def setup_compositor(sc):
    """Depth haze (not on the sky), bloom on the lights, a touch of lens dispersion."""
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("CompositorNodeComposite")
    rl = nt.nodes.new("CompositorNodeRLayers")
    mist = rl.outputs["Mist"]
    fog = cmath(nt, "MULTIPLY", cmath(nt, "POWER", mist, 0.85), FOG)
    fog = cmath(nt, "MULTIPLY", fog, cmath(nt, "LESS_THAN", mist, 0.9995))
    mix = nt.nodes.new("CompositorNodeMixRGB")
    nt.links.new(fog, mix.inputs[0])
    nt.links.new(rl.outputs["Image"], mix.inputs[1])
    mix.inputs[2].default_value = (*FOG_COL, 1.0)
    gl = nt.nodes.new("CompositorNodeGlare")
    _set(gl, glare_type="FOG_GLOW", quality="HIGH")
    _set(gl, threshold=1.2, size=8, mix=-0.55, strength=0.5, saturation=1.0)
    ld = nt.nodes.new("CompositorNodeLensdist")
    _set(ld, use_fit=False, use_jitter=False)
    _set(ld, distort=0.0, dispersion=0.006)
    nt.links.new(mix.outputs[0], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], ld.inputs["Image"])
    nt.links.new(ld.outputs["Image"], out.inputs[0])


def build(anim=False):
    t0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    build_world()
    city = new_coll("City")
    build_city(city)
    ground(city)
    city_dressing(city)
    sys.path.insert(0, HERE)
    import city_props
    city_props.build(new_coll("Props"), globals())
    if os.environ.get("UC_PEOPLE", "1") == "1":
        import people
        people.build(new_coll("Crowd"), globals())
    cars = traffic(new_coll("Traffic"))
    sys.path.insert(0, HERE)
    import lux_vehicle
    veh, wheels, gps = lux_vehicle.build(new_coll("Vehicle"), globals())
    GPS_LOCAL[0] = gps
    veh.location = (VEH["x"], VEH["y"], 0.0)
    if os.environ.get("UC_BEAM", "1") == "1" and not anim:
        build_beam(new_coll("Beam"))
    sc.frame_set(1)
    print(f"built in {time.time() - t0:.1f}s")
    return {"veh": veh, "wheels": wheels, "traffic": cars}


def main():
    a = get_args()
    a["out"] = os.path.abspath(a["out"])
    anim_mode = a["mode"] in ("render", "frames", "tracks", "save")
    W = build(anim=anim_mode)
    if anim_mode:
        import anim
        U, cam = anim.setup(globals(), W)
        if a["mode"] == "tracks":
            anim.export_tracks(U, cam, a["out"])
            return
        if a["mode"] == "save":
            bpy.ops.wm.save_as_mainfile(filepath=a["out"])
            return
        setup_render(a["quality"], a["res"])
        if a["mode"] == "frames":
            anim.render_frames([int(v) for v in a["frames"].split(",")], a["out"])
            return
        sc = bpy.context.scene
        sc.render.use_overwrite = False
        sc.render.use_placeholder = True
        names = [n for n, _, _ in anim.SHOTS] if a.get("shot") in (None, "all") else a["shot"].split(",")
        lim = tuple(int(v) for v in a["frames"].split("-")) if a["frames"] else None
        for n in names:
            anim.render_shot(n, a["out"], lim)
        return
    setup_render(a["quality"], a["res"])
    os.makedirs(a["out"], exist_ok=True)
    V = views()
    sc = bpy.context.scene
    if os.environ.get("UC_FRAME"):
        sc.frame_set(int(os.environ["UC_FRAME"]))
    for name in a["view"].split(","):
        loc, tgt, lens, fs, fd = V[name]
        sc.camera = camera("Cam_" + name, loc, tgt, lens, fs, fd)
        sc.render.filepath = os.path.join(a["out"], f"{name}.jpg")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"view {name} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
