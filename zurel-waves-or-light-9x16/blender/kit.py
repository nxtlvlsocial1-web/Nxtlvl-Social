"""Shared helpers: scene setup, meshes, materials."""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, "..", "assets"); V = Vector; pi = math.pi
C, S, DYN, GL = bpy.context, None, None, 1.0
rnd = random.Random(7)


# ------------------------------------------------------------------ basics
def reset(W, H, spp):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; r = S.render; c = S.cycles; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, H; r.fps = 30; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces = 10; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 5; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .42; r.use_persistent_data = True
    try:
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
        for d in p.devices: d.use = d.type == "OPTIX"
        if any(d.use for d in p.devices): c.device = "GPU"; c.denoising_use_gpu = True; print("GPU")
    except Exception as e: print("CPU:", e)
    S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True; b = S.world.node_tree.nodes["Background"]; b.inputs[0].default_value = (.010, .020, .030, 1); b.inputs[1].default_value = .55


def add(o, parent=None):
    S.collection.objects.link(o); o.parent = parent
    if DYN is not None: DYN.append(o)
    return o
def empty(loc=(0, 0, 0), parent=None): o = bpy.data.objects.new("e", None); o.location = loc; return add(o, parent)
def mesh(name, v, f, m, parent=None, smooth=True, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, x)) for x in v], [], [tuple(map(int, x)) for x in f]); me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth)); me.materials.append(m)
    if uv is not None: l = me.uv_layers.new(name="uv"); i = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", i); l.data.foreach_set("uv", np.asarray(uv, np.float32)[i].ravel())
    me.update(); return add(bpy.data.objects.new(name, me), parent)


def frame(d):   # rotation that takes +Z to d
    return V(d).normalized().to_track_quat("Z", "Y")


def lathe(prof, m, p=(0, 0, 0), d=(0, 0, 1), seg=48, parent=None, sharp=28, name="lathe"):   # prof: (r, z) list, r=0 closes an end
    q = frame(d); v, f = [], []; a = np.arange(seg) * 2 * pi / seg
    for r, z in prof: v += [V(p) + q @ V((max(r, 1e-5) * math.cos(t), max(r, 1e-5) * math.sin(t), z)) for t in a]
    for i in range(len(prof) - 1): f += [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for j in range(seg)]
    o = mesh(name, v, f, m, parent); edge(o, sharp); return o


def edge(o, deg=28):
    try: o.data.set_sharp_from_angle(angle=math.radians(deg))
    except Exception: pass


def box(size, m, p=(0, 0, 0), rot=(0, 0, 0), bev=.01, parent=None, seg=3):
    x, y, z = [s / 2 for s in size]; v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh("box", v, f, m, parent); o.location = p; o.rotation_euler = rot
    if bev: b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = seg; b.limit_method = "ANGLE"; o.modifiers.new("w", "WEIGHTED_NORMAL")
    return o


def tube(pts, r, m, parent=None, res=6, smooth=True):   # a round cable through points; r a number or one per point
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 3; cu.resolution_u = res; s = cu.splines.new("NURBS" if smooth else "POLY"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = r[i] if hasattr(r, "__len__") else r
    if smooth: s.use_endpoint_u = True; s.order_u = 4
    cu.materials.append(m); return add(bpy.data.objects.new("t", cu), parent)


def text(s, size, m, p, rot, parent=None, align="LEFT", font="jbmono-bold.ttf"):
    t = bpy.data.curves.new("txt", "FONT"); t.body = s; t.size = size; t.align_x = align; fp = os.path.join(AS, "fonts", font)
    if os.path.exists(fp): t.font = bpy.data.fonts.load(fp, check_existing=True)
    t.materials.append(m); o = add(bpy.data.objects.new("txt", t), parent); o.location = p; o.rotation_euler = rot; return o


# ------------------------------------------------------------------ materials
MC = {}
def P(name, col=(.5, .5, .5), rough=.4, metal=0, coat=0, emit=None, es=0, trans=0, ior=1.45, sheen=0, sss=0, spec=.5):
    if name in MC: return MC[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; i = b.inputs; i["Base Color"].default_value = (*col, 1); i["Roughness"].default_value = rough; i["Metallic"].default_value = metal; i["Coat Weight"].default_value = coat; i["Coat Roughness"].default_value = .05; i["Transmission Weight"].default_value = trans; i["IOR"].default_value = ior; i["Sheen Weight"].default_value = sheen; i["Specular IOR Level"].default_value = spec
    if sss: i["Subsurface Weight"].default_value = sss; i["Subsurface Radius"].default_value = (.12, .07, .05)
    if emit: i["Emission Color"].default_value = (*emit, 1); i["Emission Strength"].default_value = es
    MC[name] = m; return m


def N(m, kind, **kw):
    n = m.node_tree.nodes.new("ShaderNode" + kind)
    for k, v in kw.items():
        if k[0] == "_": setattr(n, k[1:], v)
        else: n.inputs[k.replace("_", " ")].default_value = v
    return n
def L(m, a, b): m.node_tree.links.new(a, b)
def bsdf(m): return m.node_tree.nodes["Principled BSDF"]
def coords(m, which="Object", scale=(1, 1, 1)):
    t, mp = N(m, "TexCoord"), N(m, "Mapping"); mp.inputs["Scale"].default_value = scale; L(m, t.outputs[which], mp.inputs[0]); return mp.outputs[0]
def rng(m, src, a, b, c, d): r = N(m, "MapRange", From_Min=a, From_Max=b, To_Min=c, To_Max=d); L(m, src, r.inputs[0]); return r.outputs[0]
def bump(m, src, strength, dist):
    b = N(m, "Bump", Strength=strength, Distance=dist); L(m, src, b.inputs["Height"]); prev = bsdf(m).inputs["Normal"]
    if prev.is_linked: L(m, prev.links[0].from_socket, b.inputs["Normal"])
    L(m, b.outputs[0], prev)


def smudge(m, lo, hi, scale=3.0, stretch=(1, 1, 1)):   # nothing real has one even gloss
    n = N(m, "TexNoise", Scale=scale, Detail=8, Roughness=.65); L(m, coords(m, scale=stretch), n.inputs["Vector"]); L(m, rng(m, n.outputs["Fac"], .35, .68, lo, hi), bsdf(m).inputs["Roughness"]); return m


def steel(): return MC["steel"] if "steel" in MC else smudge(P("steel", (.62, .64, .66), .22, 1), .14, .34, 5, (1, 1, 6))
def dsteel(): return MC["dsteel"] if "dsteel" in MC else smudge(P("dsteel", (.10, .105, .115), .3, 1), .22, .42, 4)
def glow(name, col, es): return P("g_" + name, (0, 0, 0), .5, emit=col, es=es * GL)
def dark(): return MC["dark"] if "dark" in MC else smudge(P("dark", (.012, .013, .015), .4), .30, .55, 6)
def copper(): return P("copper", (.85, .36, .18), .26, 1)
def rubber(): return P("rubber", (.018, .018, .02), .62)
