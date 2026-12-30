"""Nxtlvl GROW ad: the whole 22 s film as one Blender 4.5 scene (Eevee), 660 frames at 30 fps, 1080x1920.
blender -b --factory-startup -P blender/scene.py -- --screens DIR --out DIR [--frames 1-660 | 1,45,90] [--pct 100] [--samples 48]
Stages: hero phone at the origin (shots 1-3, the camera climbs with the ribbon), pedestals around it (shot 4), the DM and
logo stage at z = 7 (shot 5). Every move is a function of time, baked to keyframes; word times live in plan/beats.json."""
import argparse
import json
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(HERE, "plan", "beats.json")))
IMG = os.path.join(HERE, "assets", "img")
N, FPS = 660, 30
NAVY, ORANGE = "#101A3A", "#F28C28"
ap = argparse.ArgumentParser()
ap.add_argument("--screens", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default="1-660")
ap.add_argument("--pct", type=int, default=100)
ap.add_argument("--samples", type=int, default=48)
ap.add_argument("--noblur", action="store_true")
ap.add_argument("--cpu", action="store_true", help="CPU layout stills on a machine without a GPU")
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])


# ---------- maths ----------
def lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], a)


def clamp(x, a=0., b=1.):
    return max(a, min(b, x))


def seg(t, a, b):
    return clamp((t - a) / (b - a))


def io(x):  # smooth in and out
    return x * x * x * (x * (x * 6 - 15) + 10)


def out3(x):
    return 1 - (1 - x) ** 3


def back(x, s=1.9):  # out, with a slight overshoot
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    return tuple(lerp(a, b, k) for a, b in zip(p, q))


def path(t, keys):
    """keys: [(time, value or tuple)]; quintic ease between neighbours, holds outside."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b:
            k = io(seg(t, a, b))
            return mix(p, q, k) if isinstance(p, tuple) else lerp(p, q, k)
    return keys[-1][1]


# ---------- keyframe baking ----------
T = [(f - 1) / FPS for f in range(1, N + 1)]


def bake(idb, dpath, vals, interp=1):
    """One value or tuple per frame -> fcurves (constant channels are only set)."""
    multi = isinstance(vals[0], (tuple, list, Vector))
    setv = tuple(vals[0]) if multi else vals[0]
    owner, _, prop = dpath.rpartition(".")
    tgt = idb.path_resolve(owner) if owner else idb
    if prop.endswith("]"):
        raise ValueError(dpath)
    setattr(tgt, prop, setv)
    idb.keyframe_insert(dpath, frame=1)
    ad = idb.animation_data  # an object and its data share one action in 4.5: use this slot's own curves
    curves = ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
    for i in range(len(setv) if multi else 1):
        ch = [v[i] for v in vals] if multi else [float(v) for v in vals]
        fc = next(c for c in curves if c.data_path == dpath and (not multi or c.array_index == i))
        if max(ch) - min(ch) < 1e-7:
            continue
        kp = fc.keyframe_points
        kp.add(N - 1)
        co = [x for f, v in enumerate(ch, 1) for x in (f, v)]
        kp.foreach_set("co", co)
        kp.foreach_set("interpolation", [interp] * N)
        fc.update()


def anim(ob, loc=None, rot=None, scale=None):
    if loc:
        bake(ob, "location", [tuple(loc(t)) for t in T])
    if rot:
        bake(ob, "rotation_euler", [tuple(math.radians(a) for a in rot(t)) for t in T])
    if scale:
        bake(ob, "scale", [(lambda s: tuple(s) if isinstance(s, tuple) else (s, s, s))(scale(t)) for t in T])


def vis(ob, a, b):
    bake(ob, "hide_render", [not (a <= t < b) for t in T], interp=0)
    for c in ob.children_recursive:
        bake(c, "hide_render", [not (a <= t < b) for t in T], interp=0)


# ---------- materials ----------
def mat(name, base="#808080", rough=.5, metal=0., emit=None, strength=0., coat=0.):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = lin(base)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = .05
    if emit:
        p.inputs["Emission Color"].default_value = lin(emit)
        p.inputs["Emission Strength"].default_value = strength
    return m


def msock(m, sock, fn, colour=False):
    p = m.node_tree.nodes["Principled BSDF"]
    i = list(p.inputs).index(p.inputs[sock])
    bake(m.node_tree, f'nodes["Principled BSDF"].inputs[{i}].default_value', [fn(t) for t in T])


def image_mat(name, img, strength=1., seq=None, tint=None, coat=False):
    """Emissive picture. With alpha: an icon (blended). seq=(start frame, count): a clip."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(img, check_existing=True)
    tx.extension = "EXTEND"
    if seq:
        tx.image.source = "SEQUENCE"
        u = tx.image_user
        u.frame_start, u.frame_duration, u.frame_offset = seq[0], seq[1], seq[0] - 1
        u.use_auto_refresh = True
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    p.inputs["Roughness"].default_value = .12 if coat else 1
    p.inputs["Specular IOR Level"].default_value = .35 if coat else 0
    p.inputs["Emission Strength"].default_value = strength
    if tint:
        p.inputs["Emission Color"].default_value = lin(tint)
        nt.links.new(tx.outputs["Alpha"], p.inputs["Alpha"])
        m.surface_render_method = "BLENDED"
    else:
        nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
    return m


# ---------- meshes ----------
def link(name, me, m=None, parent=None):
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if m:
        me.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    return ob


def rr_pts(w, h, r, n=10):
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def slab(name, pts, d, m, parent=None, bevel=.01, segs=4):
    """A flat outline in XZ, given thickness d along Y, with rounded edges. d = 0: a single face with UVs."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((x, -d / 2, z)) for x, z in pts]
    f = bm.faces.new(vs)
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    if d:
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, d, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new()
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    z0, z1 = min(p[1] for p in pts), max(p[1] for p in pts)
    for fa in bm.faces:
        for lo in fa.loops:
            lo[uv].uv = ((lo.vert.co.x - x0) / (x1 - x0), (lo.vert.co.z - z0) / (z1 - z0))
    bm.to_mesh(me)
    bm.free()
    ob = link(name, me, m, parent)
    if d:
        for p in me.polygons:
            p.use_smooth = True
        b = ob.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, segs, "ANGLE", math.radians(40)
        b.harden_normals = True
    return ob


def box(name, w, h, d, r, m, parent=None, bevel=.012):
    return slab(name, rr_pts(w, h, r), d, m, parent, bevel)


def prim(op, name, m, parent=None, smooth=True, **kw):
    getattr(bpy.ops.mesh, op)(**kw)
    ob = bpy.context.object
    ob.name = name
    ob.data.materials.append(m)
    ob.parent = parent
    if smooth:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


FONT = None


def text(name, s, size, m, parent=None, ext=.012, align="CENTER", loc=(0, 0, 0)):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.font, c.size, c.extrude, c.bevel_depth, c.bevel_resolution = s, FONT, size, ext, .0025, 2
    c.align_x, c.align_y, c.space_character = align, "CENTER", 1.035
    ob = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(ob)
    c.materials.append(m)
    ob.parent, ob.location, ob.rotation_euler = parent, loc, (math.radians(90), 0, 0)
    return ob


def curve(name, pts, m, tube=0., prof=None, res=24):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.resolution_u, c.twist_mode = "3D", res, "Z_UP"
    sp = c.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (*q, 1)
    sp.use_endpoint_u, sp.order_u = True, 4
    if prof:
        c.bevel_mode, c.bevel_object = "OBJECT", prof
    else:
        c.bevel_depth, c.bevel_resolution = tube, 6
    c.use_fill_caps = True
    ob = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(ob)
    c.materials.append(m)
    return ob


def heart_pts(s, n=44):
    return [(s * 16 * math.sin(a) ** 3 / 17, s * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17)
            for a in (2 * math.pi * i / n for i in range(n))]


def bubble_pts(w, h, r, side):
    """A chat bubble: rounded box with one tight corner on the sender's side."""
    pts = []
    for (cx, cz, a0, k) in ((1, 1, 0, 0), (-1, 1, 90, 0), (-1, -1, 180, side < 0), (1, -1, 270, side > 0)):
        q = .02 if k else r
        for i in range(9):
            a = math.radians(a0 + 90 * i / 8)
            pts.append((cx * (w / 2 - q) + q * math.cos(a), cz * (h / 2 - q) + q * math.sin(a)))
    return pts


# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = FPS
FONT = bpy.data.fonts.load(os.path.join(HERE, "assets", "fonts", "Bricolage-ExtraBold.ttf"))
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = lin("#22315f")
w.node_tree.nodes["Background"].inputs[1].default_value = .55

GREY = mat("Grey", "#7c8498", .5)
WHITE = mat("White", "#eef1f8", .35, coat=.3)
DARK = mat("Dark", "#0b1024", .3, .1)
METAL = mat("Metal", "#39415c", .28, .9)
GLASS = mat("Glass", "#04060d", .06, coat=1)
ODK = "#7a3405"
OR = mat("Orange", ODK, .35, emit=ORANGE, strength=.82, coat=.3)
NAVYT = mat("NavyText", "#0c1430", .5)
WHITET = mat("WhiteText", "#ffffff", .5, emit="#ffffff", strength=.8)

# studio: one curved navy wall and floor
FLOOR = -1.42
STUDIO = mat("Studio", NAVY, .34)
me = bpy.data.meshes.new("cyc")
prof = [(-14, FLOOR), (3.5, FLOOR)] + [(3.5 + 4 * math.sin(a), FLOOR + 4 - 4 * math.cos(a)) for a in (math.radians(d) for d in range(6, 91, 6))] + [(7.5, 16)]
vs = [(x, y, z) for x in (-16, 16) for y, z in prof]
k = len(prof)
me.from_pydata(vs, [], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)])
cyc = link("Studio", me, STUDIO)
for p in me.polygons:
    p.use_smooth = True
# a soft lift of the same navy behind the subject
nt = STUDIO.node_tree
geo, sub, ln, rmp = (nt.nodes.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeMapRange"))
sub.operation, ln.operation = "SUBTRACT", "LENGTH"
rmp.inputs["From Min"].default_value, rmp.inputs["From Max"].default_value = 0, 5.5
rmp.inputs["To Min"].default_value, rmp.inputs["To Max"].default_value = 1.05, .52
rmp.interpolation_type = "SMOOTHERSTEP"
nt.links.new(geo.outputs["Position"], sub.inputs[0])
nt.links.new(sub.outputs[0], ln.inputs[0])
nt.links.new(ln.outputs["Value"], rmp.inputs["Value"])
pb = nt.nodes["Principled BSDF"]
pb.inputs["Emission Color"].default_value = lin("#1c2c66")
sepn, msp = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMath")  # sheen on the floor, none on the wall
msp.operation, msp.inputs[1].default_value = "MULTIPLY", .3
nt.links.new(geo.outputs["Normal"], sepn.inputs[0])
nt.links.new(sepn.outputs["Z"], msp.inputs[0])
nt.links.new(msp.outputs[0], pb.inputs["Specular IOR Level"])
nt.links.new(rmp.outputs["Result"], pb.inputs["Emission Strength"])


# ---------- camera ----------
def cam_state(t):
    pos = path(t, [(0, (.34, -5.15, .16)), (3.0, (.06, -4.5, .06)), (3.9, (-.12, -5.25, .02)), (7.9, (.16, -5.0, -.02)), (8.55, (.1, -4.95, .1)),
                   (10.3, (-.12, -5.0, 2.0)), (12.55, (.12, -4.7, 1.98)), (13.4, (-.1, -7.7, .5)), (17.65, (.12, -7.2, .34)),
                   (18.25, (.1, -5.1, 7.02)), (21.0, (0, -4.75, 7.0))])
    aim = path(t, [(0, (0, 0, .02)), (3.0, (0, 0, .03)), (3.9, (0, 0, -.2)), (7.9, (0, 0, -.2)), (8.55, (0, 0, -.05)), (10.3, (0, 0, 2.0)),
                   (12.55, (0, 0, 1.95)), (13.4, (0, 0, .13)), (17.65, (0, 0, .1)), (18.25, (0, 0, 7.0)), (21.0, (0, 0, 7.0))])
    s = B["block"] + .3  # the grey block lands: a short, heavy shake
    if t > s:
        a = .05 * math.exp(-(t - s) * 7) * math.sin((t - s) * 62)
        pos, aim = (pos[0], pos[1], pos[2] + a), (aim[0], aim[1], aim[2] + a)
    return Vector(pos), Vector(aim)


cd = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cd)
bpy.context.collection.objects.link(cam)
sc.camera = cam
cd.lens, cd.sensor_width, cd.clip_end = 50, 36, 80
S = [cam_state(t) for t in T]
bake(cam, "location", [tuple(p) for p, _ in S])
bake(cam, "rotation_euler", [tuple((a - p).to_track_quat("-Z", "Y").to_euler()) for p, a in S])
cd.dof.use_dof = True
cd.dof.aperture_fstop = .9  # f/2.8 at phone scale (1 unit = about 10 cm)
foc = empty("Focus")
_near = lambda t: -1.0 * (io(seg(t, B["block"], B["block"] + .3)) - io(seg(t, 17.7, 18.2)))  # onto the block and badge in shot 4
bake(foc, "location", [(0, _near(t), a.z) for (p, a), t in zip(S, T)])
cd.dof.focus_object = foc

# ---------- light: one big soft key front left, one orange rim behind ----------
rig = empty("Rig")
anim(rig, loc=lambda t: (0, 0, cam_state(t)[1].z))


def area(name, loc, size, energy, col):
    ld = bpy.data.lights.new(name, "AREA")
    ld.size, ld.energy, ld.color = size, energy, lin(col)[:3]
    o = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(o)
    o.parent, o.location = rig, loc
    o.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


area("Key", (-3.4, -4.4, 3.0), 3.6, 330, "#eef2ff")
area("Rim", (2.7, 2.6, 1.9), 2.2, 260, ORANGE)
area("RimL", (-3.0, 2.8, .8), 1.6, 130, ORANGE)


# ---------- phones ----------
def phone(name, screen, seq):
    e = empty(name)
    box(name + "Body", .74, 1.54, .085, .115, METAL, e, .016)
    g = box(name + "Glass", .712, 1.512, .006, .103, GLASS, e, .002)
    g.location.y = -.0435
    m = image_mat(name + "Screen", screen, 1.0, seq, coat=True)
    s = slab(name + "Scr", rr_pts(.668, 1.462, .085), 0, m, e)
    s.location.y = -.0475
    i = box(name + "Isl", .17, .042, .002, .0205, DARK, e, .0005)
    i.location = (0, -.049, .672)
    for z, h in ((.3, .16), (.1, .1), (-.02, .1)):
        b = box(name + "Btn", .012, h, .03, .005, METAL, e, .003)
        b.location = (.373 if z == .3 else -.373, 0, z + .1)
    return e, m


SD = os.path.abspath(A.screens)
hero, hero_m = phone("Hero", os.path.join(SD, "hero", "0001.jpg"), (1, 660))


def hop(t, b, h=.09):
    k = seg(t, b, b + .5)
    return h * math.sin(math.pi * k) * (1 - k) if 0 < k < 1 else 0


def fl(t, p=0, a=.018):
    return a * math.sin(t * 1.7 + p)


anim(hero,
     loc=lambda t: (0, 0, fl(t) * (1 - seg(t, 12.55, 13.0)) + path(t, [(3.0, 0.), (3.7, .13), (7.9, .13), (8.5, 0.), (12.55, 0.), (12.95, -.02)]) + hop(t, B["businesses"])),
     rot=lambda t: (path(t, [(0, 4.), (3, 1.), (3.7, -3.), (8, 0.)]), 0,
                    path(t, [(0, 17.), (3, 8.), (4.0, -7.), (7.9, 6.), (8.6, -5.), (10.3, 6.), (13.0, 0.)]) + 5 * math.exp(-max(0, t - B["colour"]) * 6) * math.sin(max(0, t - B["colour"]) * 22)))
msock(hero_m, "Emission Strength", lambda t: .95 + .5 * math.exp(-max(0, t - B["colour"] - .2) * 5) * (t > B["colour"] + .2) - .75 * (seg(t, 12.7, 12.95) - seg(t, B["businesses"] - .05, B["businesses"] + .12)))

# ---------- shot 1 and 3: the graph line, the counter, the growth ribbon ----------
gl = [(-.8, 0, -.985), (-.55, 0, -.975), (-.35, 0, -.992), (-.1, 0, -.98), (.15, 0, -.99), (.4, 0, -.98), (.62, 0, -.985), (.8, 0, -.985)]
flat = curve("Flat", gl, GREY, tube=.0135)
vis(flat, 0, 13)
base = box("GraphBase", 1.72, .012, .012, .005, mat("Rule", "#3a4668", .6), None, .002)
base.location = (0, .02, -1.1)
vis(base, 0, 3.25)
anim(flat, loc=lambda t: (0, 0, -1.2 * (io(seg(t, 3.0, 3.5)) - io(seg(t, 7.6, 8.0)))))
pr = bpy.data.curves.new("prof", "CURVE")
pr.dimensions = "2D"
sp = pr.splines.new("POLY")
pp = rr_pts(.05, .17, .024, 6)
sp.points.add(len(pp) - 1)
for a, b in zip(sp.points, pp):
    a.co = (*b, 0, 1)
sp.use_cyclic_u = True
profo = bpy.data.objects.new("prof", pr)
bpy.context.collection.objects.link(profo)
profo.hide_render = True
RIB = mat("Ribbon", ODK, .25, emit=ORANGE, strength=.95, coat=.5)
RP = [(-.85, 0, -.985), (-.4, 0, -.985), (.1, 0, -.985), (.62, 0, -.985), (1.0, .02, -.8), (.98, .3, -.2), (.55, .62, .55), (-.3, .62, 1.0),
      (-.85, .3, 1.35), (-.6, .1, 1.85), (.1, .05, 2.02), (.5, 0, 2.3), (.62, 0, 2.62), (.66, 0, 2.8)]
rib = curve("Ribbon", RP, RIB, prof=profo, res=40)


def rib_end(t):
    return path(t, [(B["ribbon"], .0), (B["ribbon"] + .55, .27), (B["growth"] + .75, 1.0)])


bake(rib.data, "bevel_factor_end", [rib_end(t) for t in T])
bake(rib.data, "bevel_factor_start", [path(t, [(B["auto"] - .35, 0.), (B["auto"] + .45, .86), (12.5, .86), (12.85, 1.)]) for t in T])
vis(rib, B["ribbon"], 13.25)

cnt = empty("Counter")
CM = mat("CounterM", "#9aa3b8", .4, emit="#9aa3b8", strength=.35)
for sock in ("Base Color", "Emission Color"):
    msock(CM, sock, lambda t, sock=sock: mix(lin("#aab2c6"), lin(ORANGE if sock[0] == "E" else ODK), io(seg(t, B["ribbon"] + .1, B["ribbon"] + .5))))
msock(CM, "Emission Strength", lambda t: lerp(.45, .9, io(seg(t, B["ribbon"] + .1, B["ribbon"] + .5))))


def count(t):
    k = seg(t, B["ribbon"] + .3, B["growth"] + .9)
    return int(round(1204 + (24860 - 1204) * k ** 1.7))


vals = [count(t) for t in T]
f = 0
while f < N:
    g = min(f + 2, N) if vals[f] != vals[min(f + 1, N - 1)] or vals[f] not in (1204, 24860) else next((j for j in range(f, N) if vals[j] != vals[f]), N)
    o = text(f"n{f}", f"{vals[f]:,}", .165, CM, cnt, .01)
    bake(o, "hide_render", [not (f <= i < g) or T[i] > 13.0 or 3.35 < T[i] < 7.75 for i in range(N)], interp=0)
    f = g
anim(cnt,
     loc=lambda t: (.53, -.06, -.82 - 1.2 * (io(seg(t, 3.0, 3.5)) - io(seg(t, 7.6, 8.0)))) if t < B["growth"] else (-.4, -.12, 2.5),
     scale=lambda t: (1 - io(seg(t, B["ribbon"] + .4, B["ribbon"] + .6)) if t < B["growth"] else 1.5 * back(seg(t, B["growth"] + .3, B["growth"] + .65), 1.8)) * (1 - io(seg(t, 12.6, 12.85))) + 1e-4)

# hearts and comments rising from the phone
rnd = random.Random(4)
for i in range(15):
    h = i % 3 != 2
    ob = slab(f"up{i}", heart_pts(rnd.uniform(.05, .085)) if h else bubble_pts(.17, .11, .045, -1), .035, OR if h else WHITE, None, .01)
    t0 = B["ribbon"] + .4 + i * .09
    x0, x1, y0, ph, life = rnd.uniform(-.25, .25), rnd.uniform(-.8, .8), rnd.uniform(-.5, -.18), rnd.uniform(0, 6), rnd.uniform(1.05, 1.35)
    anim(ob, loc=lambda t, t0=t0, x0=x0, x1=x1, y0=y0, ph=ph, life=life: (lerp(x0, x1, out3(seg(t, t0, t0 + life))) + .05 * math.sin(3 * t + ph), y0, lerp(-.3, 1.75, seg(t, t0, t0 + life) ** 1.25)),
         rot=lambda t, ph=ph: (0, 16 * math.sin(2.4 * t + ph), 28 * math.sin(1.9 * t + ph)),
         scale=lambda t, t0=t0, life=life: back(seg(t, t0, t0 + .3)) * (1 - io(seg(t, t0 + life - .35, t0 + life))) + 1e-4)
    vis(ob, t0, t0 + life)

# automation: messages in, a glowing node answers each one
LINE = mat("Line", ORANGE, .5, emit=ORANGE, strength=.9)
SK = mat("Sk", "#a3abc0", .6)
CHK = image_mat("Chk", os.path.join(IMG, "ic_check.png"), 1., tint="#0c1430")
ROWS = [B["auto"] + .38 * i for i in range(3)]
go = lambda t, i: 1 - io(seg(t, 12.45 + .05 * i, 12.7 + .05 * i))
for i, t0 in enumerate(ROWS):
    z = 1.9 - .4 * i
    inn = slab(f"in{i}", bubble_pts(.56, .27, .1, -1), .06, WHITE, None, .02)
    prim("primitive_uv_sphere_add", "av", GREY, inn, radius=.062, location=(-.17, -.03, 0), scale=(1, .35, 1))
    for q, (ln_, dz) in enumerate(((.27, .045), (.17, -.045))):
        b = box("sk", ln_, .034, .012, .016, SK, inn, .003)
        b.location = (-.075 + ln_ / 2, -.034, dz)
    anim(inn, loc=lambda t, t0=t0, z=z: (lerp(-1.7, -.5, back(seg(t, t0, t0 + .36), 1.1)), -.32, z + fl(t, z * 5, .012)),
         rot=lambda t, t0=t0: (0, 0, 24 * (1 - out3(seg(t, t0, t0 + .45)))), scale=lambda t, i=i: go(t, i) + 1e-4)
    ta = t0 + .32
    nd = prim("primitive_uv_sphere_add", f"node{i}", OR, None, radius=.065, segments=40, ring_count=20)
    anim(nd, loc=lambda t, z=z: (-.02, -.32, z), scale=lambda t, ta=ta, i=i: go(t, i) * back(seg(t, ta - .2, ta), 2.4) * (1 + .55 * math.exp(-max(0, t - ta) * 9) * (t > ta)) + 1e-4)
    rg = prim("primitive_torus_add", f"ring{i}", LINE, None, major_radius=.12, minor_radius=.007, rotation=(math.radians(90), 0, 0))
    bake(rg, "location", [(-.02, -.32, z) for t in T])
    anim(rg, scale=lambda t, ta=ta: lerp(.4, 1.5, out3(seg(t, ta, ta + .5))) * (seg(t, ta, ta + .02)) * (1 - seg(t, ta + .42, ta + .5)) + 1e-4)
    for a, b, s0 in ((-.215, -.09, ta - .15), (.05, .19, ta + .02)):
        ln2 = box("ln", 1, .012, .012, .004, LINE, None, .001)
        anim(ln2, loc=lambda t, a=a, b=b, z=z, s0=s0: (lerp(a, (a + b) / 2, seg(t, s0, s0 + .1)), -.32, z),
             scale=lambda t, a=a, b=b, s0=s0: ((b - a) * seg(t, s0, s0 + .1) + 1e-4, 1, 1 if t > s0 else 1e-4))
        vis(ln2, s0, 12.5 + .05 * i)
    rep = slab(f"rep{i}", bubble_pts(.55, .27, .1, 1), .06, OR, None, .02)
    for q, (ln_, dz) in enumerate(((.23, .045), (.15, -.045))):
        b = box("sk", ln_, .034, .012, .016, NAVYT, rep, .003)
        b.location = (-.2 + ln_ / 2, -.034, dz)
    c = slab("chk", rr_pts(.17, .17, .01), 0, CHK, rep)
    c.location = (.165, -.034, 0)
    anim(rep, loc=lambda t, z=z, ta=ta: (lerp(.2, .48, out3(seg(t, ta + .08, ta + .36))), -.32, z + fl(t, z * 5, .012)),
         scale=lambda t, ta=ta, i=i: go(t, i) * back(seg(t, ta + .08, ta + .36), 2.2) + 1e-4)
    for o in (inn, nd, rg, rep):
        vis(o, t0 - .02, 13.0)

# ---------- shot 2: the clip unrolls into a glowing timeline ----------
tl = empty("TL")
anim(tl, loc=lambda t: (0, -.5, path(t, [(3.0, -2.1), (3.5, -.95), (7.75, -.93), (8.2, -2.3)]) + fl(t, 2, .008)), rot=lambda t: (-17, 0, path(t, [(3.0, 9.), (7.9, -6.)])))
panel = box("Panel", 1.74, .74, .05, .07, mat("Panel", "#18244d", .38, coat=.3), tl, .014)
for i in range(25):
    b = box("tick", .006, .05 if i % 4 == 0 else .026, .004, .002, GREY, tl, .0005)
    b.location = (-.78 + i * .065, -.028, .315)
GH = mat("Ghost", "#25356b", .5)
BW, GAP = .375, .025
BX = [-.6 + i * (BW + GAP) for i in range(4)]
for i, (key, ic) in enumerate(zip(("cut", "caption", "motion", "d3"), ("scissors", "captions", "spline", "box"))):
    g = box("ghost", BW, .27, .012, .045, GH, tl, .003)
    g.location = (BX[i], -.028, .125)
    bm_ = mat("Blk" + key, ODK, .32, emit=ORANGE, strength=.8, coat=.4)
    hit = B[key]
    msock(bm_, "Emission Strength", lambda t, hit=hit: .8 + .3 * math.exp(-max(0, t - hit) * 6) * (t >= hit))
    bl = box("block" + key, BW, .27, .11, .05, bm_, tl, .02)
    im = image_mat("ic" + ic, os.path.join(IMG, f"ic_{ic}.png"), 1., tint="#ffffff")
    p = slab("icp", rr_pts(.225, .225, .01), 0, im, bl)
    p.location = (0, -.058, 0)
    a0 = hit - .3
    sx = (-1, -.4, .4, 1)[i]
    anim(bl, loc=lambda t, a0=a0, hit=hit, i=i, sx=sx: (lerp(BX[i] + sx * .5, BX[i], out3(seg(t, a0, hit))), lerp(-1.5, -.085, back(seg(t, a0, hit + .08), 1.3)), lerp(1.0, .125, out3(seg(t, a0, hit)))),
         rot=lambda t, a0=a0, hit=hit, sx=sx: (lerp(70, 0, out3(seg(t, a0, hit))), lerp(50 * sx, 0, back(seg(t, a0, hit + .1), 1.6)), 0),
         scale=lambda t, a0=a0, hit=hit: lerp(.5, 1, seg(t, a0, a0 + .2)) * (1 + .1 * math.exp(-max(0, t - hit) * 11) * math.cos(max(0, t - hit) * 30) * (t >= hit)))
    vis(bl, a0, 8.25)
# film strip with a real roll at its head
L_, SH, NS, NK = 1.6, .25, 220, 28
sm = image_mat("Strip", os.path.join(SD, "strip.png"), .95)


def strip_co(u):
    r0, th = .035, .016
    xh, rest = -L_ / 2 + u * L_, (1 - u) * L_
    R = math.sqrt(rest * th / math.pi + r0 * r0) if rest > 1e-6 else r0
    out, phi, ps = [], 0., None
    for i in range(NS + 1):
        s = i / NS * L_
        if s <= u * L_ + 1e-9:
            x, y = -L_ / 2 + s, 0.
            ps = u * L_
        else:
            rho = math.sqrt(max(r0 * r0, R * R - (s - u * L_) * th / math.pi))
            phi += (s - (ps if ps is not None else u * L_)) / rho
            ps = s
            x, y = xh + rho * math.sin(phi), -R + rho * math.cos(phi)
        out += [(x, y, -SH / 2), (x, y, SH / 2)]
    return out


me = bpy.data.meshes.new("strip")
me.from_pydata(strip_co(0), [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(NS)])
uv = me.uv_layers.new()
for lo in me.loops:
    uv.data[lo.index].uv = ((lo.vertex_index // 2) / NS, lo.vertex_index % 2)
st = link("Strip", me, sm, tl)
for p in me.polygons:
    p.use_smooth = True
st.shape_key_add(name="b")
for j in range(1, NK + 1):
    sk = st.shape_key_add(name=f"u{j}")
    sk.data.foreach_set("co", [c for v in strip_co(j / NK) for c in v])
ks = me.shape_keys
ks.use_relative = False
for kb in ks.key_blocks:
    kb.interpolation = "KEY_LINEAR"
fr0, fr1 = ks.key_blocks[0].frame, ks.key_blocks[-1].frame
bake(ks, "eval_time", [lerp(fr0, fr1, io(seg(t, 3.3, 4.05))) for t in T])
anim(st, loc=lambda t: mix((.8, .35, 1.0), (0, -.045, -.185), io(seg(t, 3.0, 3.5))),
     scale=lambda t: lerp(.3, 1, io(seg(t, 3.0, 3.4))), rot=lambda t: (0, 0, 0))
vis(st, 3.0, 8.25)
ph_ = box("Playhead", .012, .76, .02, .005, WHITET, tl, .003)
anim(ph_, loc=lambda t: (lerp(-.8, .8, io(seg(t, 4.0, 7.7))), -.16, 0))
phc = box("PlayCap", .06, .07, .03, .018, WHITET, ph_, .006)
phc.location = (0, 0, .37)
for o in tl.children:
    if o.animation_data is None or o in (ph_,):
        vis(o, 3.0, 8.25)

# ---------- shot 4: creators, businesses, agencies ----------
PED = mat("Ped", "#1d2a57", .75)
left, left_m = phone("PLeft", os.path.join(SD, "left", "0380.jpg"), (380, 181))
right, right_m = phone("PRight", os.path.join(SD, "right", "0380.jpg"), (380, 181))
for e, m_, x, key, yaw in ((left, left_m, -.96, "creators", 11), (right, right_m, .96, "agencies", -11)):
    anim(e, loc=lambda t, x=x, key=key: (x, .3, -.13 + hop(t, B[key]) - 2.2 * (1 - io(seg(t, 12.55, 13.15)))), rot=lambda t, yaw=yaw: (0, 0, yaw))
    msock(m_, "Emission Strength", lambda t, key=key: lerp(.12, 1.0, seg(t, B[key] - .05, B[key] + .12)))
    vis(e, 12.55, 18.35)
for x, y, top in ((-.96, .3, -.92), (0, 0, -.81), (.96, .3, -.92)):
    c = prim("primitive_cylinder_add", "ped", PED, None, False, radius=.43, depth=1.2, vertices=96)
    b = c.modifiers.new("b", "BEVEL")
    b.width, b.segments, b.limit_method = .025, 4, "ANGLE"
    for p in c.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    anim(c, loc=lambda t, x=x, y=y, top=top: (x, y, top - .6 - 1.3 * (1 - io(seg(t, 12.45, 13.05)))))
    vis(c, 12.45, 18.35)


def pop(t, b):
    return back(seg(t, b - .08, b + .3), 2.3) * (1 - io(seg(t, 17.75, 17.95))) + 1e-4


rl = empty("RingLight", None, (-.96, .5, .72))
RL = mat("RL", "#ffffff", .4, emit="#fff6ea", strength=1.5)
prim("primitive_torus_add", "rl", RL, rl, major_radius=.36, minor_radius=.036, major_segments=96, minor_segments=20, rotation=(math.radians(90), 0, 0))
prim("primitive_torus_add", "rlb", METAL, rl, major_radius=.36, minor_radius=.05, major_segments=96, minor_segments=20, rotation=(math.radians(90), 0, 0), location=(0, .035, 0))
anim(rl, scale=lambda t: pop(t, B["creators"]))
vis(rl, B["creators"] - .1, 18.35)
aw = empty("Awning", None, (0, .02, .86))
for i in range(7):
    m_ = WHITE if i % 2 == 0 else GREY
    x = (i - 3) * .135
    q = box("aw", .134, .2, .02, .004, m_, aw, .003)
    q.location, q.rotation_euler = (x, -.11, .02), (math.radians(-52), 0, 0)
    c = prim("primitive_cylinder_add", "sc", m_, aw, True, radius=.067, depth=.018, vertices=40, rotation=(math.radians(90), 0, 0), location=(x, -.19, -.045))
sg = box("sign", .3, .2, .04, .05, WHITE, aw, .01)
sg.location = (0, .05, .2)
si = slab("si", rr_pts(.15, .15, .01), 0, image_mat("store", os.path.join(IMG, "ic_store.png"), 1., tint="#101A3A"), aw)
si.location = (0, .025, .2)
anim(aw, scale=lambda t: pop(t, B["businesses"]))
vis(aw, B["businesses"] - .1, 18.35)
fo = empty("Folders", None, (.96, .44, .42))
for i, a in enumerate((-17, 0, 17)):
    e = empty(f"f{i}", fo, (0, .05 * abs(i - 1) + .01 * i, 0))
    m_ = (GREY, WHITE, GREY)[i]
    b = box("fb", .5, .66, .025, .035, m_, e, .006)
    b.location = (0, 0, .27)
    tb = box("ft", .2, .09, .025, .025, m_, e, .006)
    tb.location = (-.13, 0, .615)
    if i == 1:
        ic = slab("fi", rr_pts(.17, .17, .01), 0, image_mat("users", os.path.join(IMG, "ic_users.png"), 1., tint="#101A3A"), e)
        ic.location = (0, -.015, .47)
    anim(e, rot=lambda t, a=a: (0, a * back(seg(t, B["agencies"], B["agencies"] + .4), 1.6), 0))
anim(fo, scale=lambda t: pop(t, B["agencies"]))
vis(fo, B["agencies"] - .1, 18.35)

# the heavy grey block, then the light orange badge
bk = box("Big", 1.62, .82, .75, .05, mat("Concrete", "#6b7180", .85), None, .03)
text("BigT", "Big agency", .235, mat("BigTx", "#e9ecf4", .6, emit="#e9ecf4", strength=.25), bk, .012, loc=(0, -.385, 0))
land = B["block"] + .3
anim(bk, loc=lambda t: (0, -1.75, lerp(3.6, FLOOR + .41, seg(t, B["block"], land) ** 2.2) + .28 * io(seg(t, B["shrink"], B["badge"]))),
     rot=lambda t: (0, 0, lerp(0, 90, io(seg(t, B["shrink"], B["badge"] + .05)))),
     scale=lambda t: 1 - .9 * io(seg(t, B["shrink"], B["badge"] + .02)))
vis(bk, B["block"], B["badge"] + .02)
bd = box("Badge", 1.5, .36, .1, .175, mat("BadgeM", ODK, .3, emit=ORANGE, strength=.9, coat=.4), None, .03)
text("BadgeT", "Budget-friendly", .18, NAVYT, bd, .008, loc=(0, -.055, 0))
anim(bd, loc=lambda t: (0, -1.85, lerp(-1.1, -.9, back(seg(t, B["badge"], B["badge"] + .4), 1.5)) + .03 * math.sin((t - B["badge"]) * 3)),
     rot=lambda t: (0, 3 * math.sin((t - B["badge"]) * 2.2), 7 * math.sin((t - B["badge"]) * 1.7)),
     scale=lambda t: back(seg(t, B["badge"], B["badge"] + .34), 2.4) + 1e-4)
vis(bd, B["badge"], 18.35)

# ---------- shot 5: DM box, ribbon, logo ----------
Z5 = 7.0
dm = box("DM", 1.62, .42, .11, .205, mat("DMm", ODK, .3, emit=ORANGE, strength=.88, coat=.3), None, .03)
send = B["send"]
anim(dm, loc=lambda t: (lerp(2.4, 0, back(seg(t, B["dm"], B["dm"] + .5), 1.1)), 0, Z5 - .12 + fl(t, 0, .01)),
     rot=lambda t: (0, 0, -20 * (1 - out3(seg(t, B["dm"], B["dm"] + .6)))),
     scale=lambda t: (1 - .06 * math.sin(math.pi * seg(t, send - .14, send + .02))) * (1 - io(seg(t, send + .02, send + .3))) + 1e-4)
xs = [-0.559, -0.359, -0.158, 0.087]
for i, chh in enumerate("GROW"):
    o = text("ltr" + chh, chh, .29, NAVYT, dm, .008, loc=(0, 0, 0))
    ti = B["type"] + i * .11
    anim(o, loc=lambda t, i=i: (xs[i], -.06, 0), rot=lambda t: (90, 0, 0), scale=lambda t, ti=ti: back(seg(t, ti, ti + .16), 2.4) + 1e-4)
cu = box("cur", .018, .24, .01, .006, NAVYT, dm, .002)
anim(cu, loc=lambda t: (-.68 if t < B["type"] else [-0.434, -0.239, -0.033, 0.253][min(3, int((t - B["type"]) / .11))], -.058, 0),
     scale=lambda t: 1e-4 if (t > B["type"] + .5 and (t - B["type"]) % .5 > .25) or t > send - .1 else 1)
sb = prim("primitive_cylinder_add", "sb", NAVYT, dm, True, radius=.145, depth=.03, vertices=72, rotation=(math.radians(90), 0, 0), location=(.6, -.055, 0))
anim(sb, scale=lambda t: 1 - .2 * math.sin(math.pi * seg(t, send - .16, send + .02)))
sa = slab("sa", rr_pts(.17, .17, .01), 0, image_mat("arr", os.path.join(IMG, "ic_arrow-up.png"), 1., tint="#ffffff"), dm)
sa.location = (.6, -.073, 0)
vis(dm, B["dm"], send + .32)

LG = json.load(open(os.path.join(IMG, "logo_polys.json")))
LS, LC = .7, (-.07, Z5 - .12)


def lg(p):
    return (LC[0] + LS * p[0], 0, LC[1] + LS * p[1])


tail, tip = lg((-.91, -.9)), lg((.27, .28))
R2P = [(0, 0, Z5 - .12), (.35, -.1, Z5 - .3), (.8, -.2, Z5 - .7), (.55, -.25, Z5 - 1.15), (-.1, -.2, Z5 - 1.3), (-.75, -.1, Z5 - 1.15),
       mix(tail, tip, -.12), mix(tail, tip, .15), mix(tail, tip, .4), mix(tail, tip, .7), tip]
r2 = curve("Ribbon2", R2P, RIB, prof=profo, res=40)
t1 = B["logo"]
bake(r2.data, "bevel_factor_end", [path(t, [(send + .05, 0.), (t1, 1.)]) for t in T])
bake(r2.data, "bevel_factor_start", [path(t, [(send + .3, 0.), (t1 + .22, 1.)]) for t in T])
vis(r2, send + .06, t1 + .24)


def fade_mat(name, col, strength):
    """Logo trail: solid at the star end, fading to nothing at the tail (mesh UVs run along the diagonal)."""
    m = mat(name, "#000000", .6, emit=col, strength=strength)
    nt = m.node_tree
    uvn, sepx, add, mr = (nt.nodes.new(x) for x in ("ShaderNodeUVMap", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMapRange"))
    nt.links.new(uvn.outputs[0], sepx.inputs[0])
    nt.links.new(sepx.outputs[0], add.inputs[0])
    nt.links.new(sepx.outputs[1], add.inputs[1])
    nt.links.new(add.outputs[0], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .02, .75
    nt.links.new(mr.outputs[0], nt.nodes["Principled BSDF"].inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    return m


for nm, m_, a, d in (("trail", fade_mat("Tr1", ORANGE, 1.05), t1 - .12, .06), ("lav", fade_mat("Tr2", "#ffb566", .9), t1 + .1, .045), ("vio", fade_mat("Tr3", "#ffb566", .9), t1 + .18, .045)):
    pts = LG[nm]
    ex = max(pts, key=lambda p: p[0] + p[1])
    o = slab("lg_" + nm, [((p[0] - ex[0]) * LS, (p[1] - ex[1]) * LS) for p in pts], 0, m_)
    base_ = lg(ex)
    anim(o, loc=lambda t, b=base_: b, scale=lambda t, a=a: out3(seg(t, a, a + .34)) + 1e-4)
    vis(o, a, 23)
STAR = mat("StarM", "#ffffff", .3, emit="#ffffff", strength=.9)
msock(STAR, "Emission Strength", lambda t: .8 + 3 * math.exp(-max(0, t - t1) * 5) * (t > t1))
sc_ = (sum(p[0] for p in LG["star"]) / len(LG["star"]), sum(p[1] for p in LG["star"]) / len(LG["star"]))
so = slab("lg_star", [((p[0] - sc_[0]) * LS, (p[1] - sc_[1]) * LS) for p in LG["star"]], .06, STAR, None, .008)
anim(so, loc=lambda t: lg(sc_), rot=lambda t: (0, -200 * (1 - out3(seg(t, t1 - .05, t1 + .55))), 0), scale=lambda t: back(seg(t, t1 - .05, t1 + .42), 2.2) + 1e-4)
vis(so, t1 - .05, 23)

# ---------- render ----------
r = sc.render
r.engine = "CYCLES" if A.cpu else "BLENDER_EEVEE_NEXT"
sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = A.samples, True, 4
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, A.pct
r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.compression = "PNG", "RGB", 40
sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
ee = sc.eevee
ee.taa_render_samples = A.samples
ee.use_raytracing = True
ee.use_shadows = True
r.use_motion_blur = not A.noblur
r.motion_blur_shutter = .5
ee.motion_blur_steps = 2
sc.use_nodes = True
ct = sc.node_tree
rlay, comp = ct.nodes["Render Layers"], ct.nodes["Composite"]
gn = ct.nodes.new("CompositorNodeGlare")
gn.glare_type, gn.quality = "BLOOM", "HIGH"
for k_, v in (("Threshold", .82), ("Smoothness", .3), ("Strength", .42), ("Size", .55)):
    if k_ in gn.inputs:
        gn.inputs[k_].default_value = v
cv = ct.nodes.new("CompositorNodeCurveRGB")  # a little contrast
c0 = cv.mapping.curves[3]
c0.points.new(.22, .195)
c0.points.new(.75, .775)
cv.mapping.update()
ct.links.new(rlay.outputs["Image"], gn.inputs["Image"])
ct.links.new(gn.outputs["Image"], cv.inputs["Image"])
ct.links.new(cv.outputs["Image"], comp.inputs["Image"])

fr = []
for part in A.frames.split(","):
    a, _, b = part.partition("-")
    fr += range(int(a), int(b or a) + 1)
os.makedirs(A.out, exist_ok=True)
import time  # noqa: E402

for f in fr:
    p = os.path.join(os.path.abspath(A.out), f"f_{f:04d}.png")
    if os.path.exists(p) and os.path.getsize(p) > 20000:
        continue
    s = time.time()
    sc.frame_set(f)
    r.filepath = p[:-4] + ".tmp.png"
    bpy.ops.render.render(write_still=True)
    os.replace(p[:-4] + ".tmp.png", p)
    print(f"FRAME {f} {time.time() - s:.1f}s", flush=True)
print("RENDER DONE", flush=True)
