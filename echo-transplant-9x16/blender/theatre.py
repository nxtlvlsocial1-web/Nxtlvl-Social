"""The Transplant: a smart speaker on the operating table, robot arms, a glowing brain.
blender -b --factory-startup --python theatre.py -- OUT W H SAMPLES SHOT[:t] ...   (stills: hook scalpel lift flatline donor implant awake)"""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
HERE = os.path.dirname(os.path.abspath(__file__)); AS = os.path.join(HERE, "..", "assets"); V = Vector; pi = math.pi
BLUE, ORANGE, RED = (.002, .17, 1.0), (1.0, .135, .004), (1.0, .012, .008)
C, S = bpy.context, None
DYN = None   # film.py: a list here collects what is rebuilt every frame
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
def shell(): return MC["shell"] if "shell" in MC else smudge(P("shell", (.70, .72, .73), .3, 0, .35), .24, .46, 2.2)
def dark(): return MC["dark"] if "dark" in MC else smudge(P("dark", (.012, .013, .015), .4), .30, .55, 6)
def gold(): return MC["gold"] if "gold" in MC else smudge(P("gold", (.95, .60, .22), .2, 1), .12, .30, 6)
def copper(): return P("copper", (.85, .36, .18), .26, 1)
def rubber(): return P("rubber", (.018, .018, .02), .62)
def glow(name, col, es): return P("g_" + name, (0, 0, 0), .5, emit=col, es=es * GL)
GL = .15   # keeps coloured light coloured: the soft halo is added after the render


def fabric():   # the speaker's woven side
    if "fabric" in MC: return MC["fabric"]
    m = P("fabric", (.030, .032, .036), .82, sheen=.35); uv = coords(m, "UV", (1, 1, 1)); sp = N(m, "SeparateXYZ"); L(m, uv, sp.inputs[0]); hs = []
    for ax, k in (("X", 600), ("Y", 90)):
        a = N(m, "Math", _operation="MULTIPLY"); a.inputs[1].default_value = k * pi; L(m, sp.outputs[ax], a.inputs[0]); s = N(m, "Math", _operation="SINE"); L(m, a.outputs[0], s.inputs[0]); hs.append(s.outputs[0])
    w = N(m, "Math", _operation="MULTIPLY"); L(m, hs[0], w.inputs[0]); L(m, hs[1], w.inputs[1]); bump(m, w.outputs[0], .9, .012); r = N(m, "ValToRGB"); e = r.color_ramp.elements; e[0].color = (.010, .011, .013, 1); e[1].color = (.075, .080, .090, 1); L(m, rng(m, w.outputs[0], -1, 1, 0, 1), r.inputs[0]); L(m, r.outputs[0], bsdf(m).inputs["Base Color"]); return m


def lid_mat():   # soft-touch black plastic: fine grain, a few hairline scratches, finger marks
    if "lid" in MC: return MC["lid"]
    m = smudge(P("lid", (.0055, .0060, .0072), .3, spec=.28), .30, .40, 2.0); n = N(m, "TexNoise", Scale=210, Detail=2); L(m, coords(m), n.inputs["Vector"]); bump(m, n.outputs["Fac"], .10, .004)
    w = N(m, "TexNoise", Scale=5, Detail=9, Roughness=.75); L(m, coords(m, scale=(1, 26, 1)), w.inputs["Vector"]); bump(m, rng(m, w.outputs["Fac"], .66, .70, 0, 1), .05, .003); return m


def ring_mat(col, power, oy=1.0, name="ring"):   # 28 LEDs behind a milky diffuser, each a little hotter in the middle
    m = glow(name, col, power); t = N(m, "TexCoord"); mp = N(m, "Mapping"); mp.inputs["Location"].default_value = (0, oy, 0); L(m, t.outputs["Object"], mp.inputs[0]); g = N(m, "TexGradient", _gradient_type="RADIAL"); L(m, mp.outputs[0], g.inputs[0]); a = N(m, "Math", _operation="MULTIPLY"); a.inputs[1].default_value = 28 * 2 * pi; L(m, g.outputs["Fac"], a.inputs[0]); c = N(m, "Math", _operation="COSINE"); L(m, a.outputs[0], c.inputs[0]); hot = rng(m, c.outputs[0], -1, 1, 0, 1)
    pw = N(m, "Math", _operation="POWER"); pw.inputs[1].default_value = 1.8; L(m, hot, pw.inputs[0]); lv = rng(m, pw.outputs[0], 0, 1, .52 * power * GL, .95 * power * GL); lv.node.name = "lv"; L(m, lv, bsdf(m).inputs["Emission Strength"]); r = N(m, "ValToRGB"); r.name = "rp"; e = r.color_ramp.elements; e[0].color = (*[k * .9 for k in col], 1); e[1].color = (*[min(1, k + .06 * (1 - k)) for k in col], 1); L(m, pw.outputs[0], r.inputs[0]); L(m, r.outputs[0], bsdf(m).inputs["Emission Color"]); return m


def cloth():
    if "cloth" in MC: return MC["cloth"]
    m = P("cloth", (.030, .155, .165), .86, sheen=.5, spec=.25); o = coords(m); n = N(m, "TexNoise", Scale=1.3, Detail=2.5, Roughness=.45, Distortion=.15); L(m, o, n.inputs["Vector"]); bump(m, n.outputs["Fac"], .6, .16)
    r = N(m, "ValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .3, .75; e[0].color = (.020, .110, .122, 1); e[1].color = (.045, .205, .212, 1); L(m, n.outputs["Fac"], r.inputs[0]); L(m, r.outputs[0], bsdf(m).inputs["Base Color"])
    for dr in "XY": w = N(m, "TexWave", Scale=62, Distortion=.6, Detail=1, _bands_direction=dr); L(m, o, w.inputs["Vector"]); bump(m, w.outputs["Fac"], .30, .006)
    c = N(m, "TexNoise", Scale=2.1, Detail=5, Roughness=.52, Distortion=.35, _noise_type="RIDGED_MULTIFRACTAL", _normalize=True); L(m, coords(m, scale=(1, .55, 1)), c.inputs["Vector"]); bump(m, c.outputs["Fac"], .55, .075); fz = N(m, "TexNoise", Scale=120, Detail=2); L(m, o, fz.inputs["Vector"]); bump(m, fz.outputs["Fac"], .10, .006)
    return m


def pcb():
    if "pcb" in MC: return MC["pcb"]
    m = P("pcb", (.02, .1, .05), .38, coat=.4); uv = coords(m, "UV"); a = N(m, "TexImage"); a.image = bpy.data.images.load(os.path.join(AS, "pcb.jpg"), check_existing=True); b = N(m, "TexImage"); b.image = bpy.data.images.load(os.path.join(AS, "pcb_m.jpg"), check_existing=True); b.image.colorspace_settings.name = "Non-Color"
    for t in (a, b): L(m, uv, t.inputs["Vector"])
    L(m, a.outputs[0], bsdf(m).inputs["Base Color"]); L(m, b.outputs[0], bsdf(m).inputs["Metallic"]); bw = N(m, "RGBToBW"); L(m, a.outputs[0], bw.inputs[0]); bump(m, bw.outputs[0], .5, .006); return m


def brain_mat(key, col, power):   # wet tissue on the ridges, light living in the grooves, and slow pulses that travel through it
    m = P("brain_" + key, tuple(.25 * c + .02 for c in col), .24, coat=.9, sss=.35); a = N(m, "Attribute", _attribute_name="h"); f = a.outputs["Fac"]; no = N(m, "TexNoise", Scale=2.6, Detail=3); L(m, coords(m), no.inputs["Vector"]); no.name = "pulse"
    r = N(m, "ValToRGB"); e = r.color_ramp.elements; e[0].position, e[1].position = .05, .80; e[0].color = (*[min(1, .80 * c + .20) for c in col], 1); e[1].color = (*[c * .30 for c in col], 1); e.new(.32).color = (*col, 1); L(m, f, r.inputs[0]); L(m, r.outputs[0], bsdf(m).inputs["Emission Color"])
    g = rng(m, f, .0, .75, 1.0, .05); p = rng(m, no.outputs["Fac"], .35, .68, .35, 1.7); mu = N(m, "Math", _operation="MULTIPLY"); L(m, g, mu.inputs[0]); L(m, p, mu.inputs[1]); k = N(m, "Math", _operation="MULTIPLY"); k.name = "power"; k.inputs[1].default_value = power * .55; L(m, mu.outputs[0], k.inputs[0]); L(m, k.outputs[0], bsdf(m).inputs["Emission Strength"])
    fn = N(m, "TexNoise", Scale=26, Detail=5); L(m, coords(m), fn.inputs["Vector"]); bump(m, fn.outputs["Fac"], .16, .02); return m


# ------------------------------------------------------------------ the set
def room():
    m = smudge(P("floor", (.030, .040, .046), .2, spec=.6), .10, .34, 1.2); b = N(m, "TexBrick", _offset=0, Scale=1, Mortar_Size=.012); b.inputs["Brick Width"].default_value = 1.6; b.inputs["Row Height"].default_value = 1.6; b.inputs["Color1"].default_value = (.034, .046, .052, 1); b.inputs["Color2"].default_value = (.026, .036, .042, 1); b.inputs["Mortar"].default_value = (.008, .010, .012, 1); L(m, coords(m), b.inputs["Vector"]); L(m, b.outputs["Color"], bsdf(m).inputs["Base Color"])
    mesh("floor", [(-16, -16, -3.6), (16, -16, -3.6), (16, 16, -3.6), (-16, 16, -3.6)], [(0, 1, 2, 3)], m)
    w = smudge(P("wall", (.05, .085, .095), .25, spec=.6), .14, .38, 1.5); b = N(w, "TexBrick", _offset=0, Scale=1, Mortar_Size=.018); b.inputs["Brick Width"].default_value = .62; b.inputs["Row Height"].default_value = .62; b.inputs["Color1"].default_value = (.055, .100, .110, 1); b.inputs["Color2"].default_value = (.040, .078, .088, 1); b.inputs["Mortar"].default_value = (.012, .020, .022, 1); L(w, coords(w, "UV"), b.inputs["Vector"]); L(w, b.outputs["Color"], bsdf(w).inputs["Base Color"]); L(w, b.outputs["Fac"], N(w, "Invert").inputs["Color"]); bump(w, rng(w, b.outputs["Fac"], 0, 1, 1, 0), .5, .03)
    for a, c in (((-16, 9), (16, 9)), ((-9, 16), (-9, -16)), ((9, -16), (9, 16))): mesh("wall", [(*a, -3.6), (*c, -3.6), (*c, 11), (*a, 11)], [(0, 1, 2, 3)], w, uv=[(0, 0), (32, 0), (32, 14.6), (0, 14.6)])
    cool = glow("strip", (.30, .72, 1.0), 3.2)
    for x in (-6.4, -2.3, 2.3, 6.4): box((.09, .05, 6.4), cool, (x, 8.93, 2.6), bev=0); box((.24, .10, 6.6), dsteel(), (x, 8.99, 2.6))
    cab = dsteel(); lit = glow("cab", (.30, .62, .75), .75)   # glass cabinets full of bottles, far out of focus
    for x in (-4.35, 4.35):
        box((3.2, .9, 4.6), cab, (x, 8.6, -.4), bev=.04); box((2.9, .02, 4.2), lit, (x, 8.14, -.4), bev=0)
        for k in range(4):
            box((2.9, .55, .05), steel(), (x, 7.95, -2.0 + k * 1.05), bev=.01)
            for j in range(9): h = rnd.uniform(.25, .7); lathe([(0, 0), (.10, 0), (.10, h * .75), (.045, h * .85), (.045, h), (0, h)], P("bot%d" % (j % 4), [(.12, .30, .36), (.40, .16, .04), (.55, .58, .60), (.05, .12, .30)][j % 4], .2), (x - 1.25 + j * .31, 7.92, -1.97 + k * 1.05), seg=14)
    for i in range(26): box((.07, .04, .07), glow("led%d" % (i % 3), [(.1, .9, .5), (1, .45, .08), (.2, .55, 1)][i % 3], 14), (rnd.uniform(-7, 7), 8.0, rnd.uniform(3.2, 5.4)), bev=0)


def table():
    d = np.load(os.path.join(AS, "drape.npz")); v = d["v"].copy(); k = d["k"]; r = np.hypot(v[:, 0], v[:, 1]); a = np.arctan2(v[:, 1], v[:, 0]); top = np.clip((v[:, 2] + .25) / .25, 0, 1)   # the sheet, with folds that run out from the opening
    fold = sum(w * np.sin(n * a + p + 1.3 * np.sin(2.1 * r + p)) for n, p, w in ((5, .4, .5), (9, 2.1, .35), (14, 4.4, .22))); cr = lambda q, p, w: np.exp(-np.abs((q - p + .02 * np.sin(5 * (v[:, 0] + v[:, 1]))) / w)); v[:, 2] += top * np.clip((r - 1.15) / .25, 0, 1) * (.055 * cr(v[:, 0], -1.02, .045) - .040 * cr(v[:, 0], .98, .05) + .050 * cr(v[:, 1], -1.42, .045) - .035 * cr(v[:, 1], 1.3, .05) - .035 * cr(v[:, 1], -2.25, .05)); v[:, 2] += top * (.050 * fold * np.exp(-((r - 1.9) / .8) ** 2) + .16 * np.exp(-(r - 1.12).clip(0) / .16)); f = d["f"]; q = np.where(r < 1.6, 1.035 + (r - 1.12).clip(0) * (.565 / .48), r) / r; v[:, :2] *= q[:, None]
    o = mesh("sheet", v, f, cloth()); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .022; u = o.modifiers.new("u", "SUBSURF"); u.levels = u.render_levels = 1
    box((3.7, 5.2, .34), dsteel(), (0, 0, -.25), bev=.08); lathe([(.55, -3.2), (.55, -.4)], steel(), seg=40); lathe([(0, 0), (1.3, 0), (1.3, .18), (.7, .32), (.55, .42)], dsteel(), (0, 0, -3.6), seg=48)


class Speaker:   # the patient. Radius 1, the opening at z=.95, the lid hinged at the back
    def __init__(s, ring, power, lid=0.0, inside=True, name="ring", cable=True):
        s.root = empty(); fz = .50; a = np.linspace(0, 2 * pi, 129); prof = [(1.0, -.05), (1.0, .10), (1.0, .72), (.995, .80)]; v, f, uv = [], [], []
        for i, (r, z) in enumerate(prof): v += [(r * math.cos(t), r * math.sin(t), z) for t in a]; uv += [(t / (2 * pi), z) for t in a]
        for i in range(len(prof) - 1): f += [(i * 129 + j, i * 129 + j + 1, (i + 1) * 129 + j + 1, (i + 1) * 129 + j) for j in range(128)]
        mesh("side", v, f, fabric(), s.root, uv=uv)
        lathe([(.985, .78), (1.012, .79), (1.018, .81), (1.018, .90), (1.005, .925), (.975, .93), (.93, .93), (.915, .915), (.90, .86), (.90, fz), (0, fz)], dark(), seg=128, parent=s.root)   # rim and inner wall
        if inside: s.guts(fz)
        s.hinge = empty((0, 1.0, .93), s.root); L_ = s.hinge; s.hinge.rotation_euler = (-lid, 0, 0); c = (0, -1.0, 0)
        lathe([(.93, .0), (.93, .070), (.92, .085), (.86, .088), (0, .088)], lid_mat(), c, seg=128, parent=L_)
        s.rm = ring_mat(ring, power, 1.0, name); lathe([(.935, .012), (1.004, .012), (1.012, .024), (1.012, .062), (1.000, .078), (.935, .080)], s.rm, c, seg=160, parent=L_); lathe([(1.0, 0), (1.02, .004), (1.02, .012), (.93, .012)], dark(), c, seg=128, parent=L_)
        n = 96; rr = .925; v = [(0, -1, .001)] + [(rr * math.cos(t), rr * math.sin(t) - 1, .001) for t in np.linspace(0, 2 * pi, n, endpoint=False)]; mesh("under", v, [(0, (i + 1) % n + 1, i + 1) for i in range(n)], pcb(), L_, uv=[(.5 + x / 2, .5 + (y + 1) / 2) for x, y, _ in v])
        for t in range(6): q = t * pi / 3 + .3; p = (.62 * math.cos(q), .62 * math.sin(q) - 1, 0); lathe([(0, -.03), (.085, -.03), (.085, 0)], steel(), p, parent=L_, seg=24); lathe([(0, -.034), (.03, -.034)], rubber(), p, parent=L_, seg=16)
        for x, y, g in ((.02, -.30, "+"), (0, -1.70, "-"), (-.70, -1.0, "o"), (.70, -1.0, "x")): lathe([(.135, .086), (.128, .094), (0, .096)], P("btn", (.010, .011, .013), .36, spec=.30), (x, y, 0), seg=40, parent=L_); s.icon(g, x, y, L_)
        for i in range(84): t = i * 2 * pi / 84; lathe([(0, .0885), (.0085, .0885)], P("hole", (0, 0, 0), .9), (.885 * math.cos(t), .885 * math.sin(t) - 1, 0), seg=8, parent=L_)
        if lid > .1 and cable:   # the ribbon cable that still holds it
            e = L_.matrix_basis @ V((.0, -.42, -.01)); tube([(.10, .55, fz + .03), (.10, .80, .80), (.10, e.y - .10, e.z - .05), (.10, e.y, e.z)], .02, copper(), s.root)
            for x in (-.02, .03, .08): tube([(x + .16, .55, fz + .03), (x + .18, .74, .92), (x + .16, e.y - .16, e.z + .05), (x + .16, e.y, e.z + .1)], .012, P("w%d" % int(x * 100), [(.6, .02, .02), (.8, .6, .05), (.05, .2, .6)][int(round((x + .02) / .05))], .4), s.root)

    def icon(s, g, x, y, p):
        m = glow("icon", (.75, .85, .95), .7)
        if g in "+-":
            box((.085, .013, .003), m, (x, y, .0965), bev=0, parent=p)
            if g == "+": box((.013, .085, .003), m, (x, y, .0965), bev=0, parent=p)
        elif g == "o": lathe([(.012, .0965), (.024, .0965)], m, (x, y, 0), seg=20, parent=p)
        else: lathe([(.030, .0965), (.041, .0965)], m, (x, y, 0), seg=24, parent=p)

    def guts(s, fz):
        n = 96; v = [(0, 0, fz + .012)] + [(.895 * math.cos(t), .895 * math.sin(t), fz + .012) for t in np.linspace(0, 2 * pi, n, endpoint=False)]; mesh("board", v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], pcb(), s.root, uv=[(.5 + x / 2, .5 + y / 2) for x, y, _ in v])
        lathe([(.50, .0), (.50, .10), (.485, .125), (.45, .13), (.43, .115), (.42, .07), (.30, .02), (0, .01)], gold(), (0, 0, fz + .01), seg=96, parent=s.root); lathe([(.53, .0), (.56, .01), (.56, .045), (.53, .055)], steel(), (0, 0, fz + .01), seg=96, parent=s.root)
        for k in range(7): lathe([(.585 + .0, .012 + k * .016), (.600, .020 + k * .016), (.585, .028 + k * .016)], copper(), (0, 0, fz + .01), seg=80, parent=s.root)   # coil
        for i in range(24): t = i * 2 * pi / 24; lathe([(0, 0), (.012, 0), (.012, .085), (.006, .10), (0, .10)], gold(), (.455 * math.cos(t), .455 * math.sin(t), fz + .10), seg=10, parent=s.root)   # contact pins
        r = random.Random(5)
        for i in range(34):
            t = i * 2 * pi / 34 + r.uniform(-.05, .05); q = r.uniform(.68, .84); p = (q * math.cos(t), q * math.sin(t), fz + .012); k = i % 5
            if k == 0: h = r.uniform(.14, .24); lathe([(0, 0), (.045, 0), (.047, .02), (.044, .03), (.047, .04), (.047, h - .01), (.042, h), (0, h)], P("cap", (.02, .03, .07), .3, coat=.4), p, seg=22, parent=s.root); lathe([(0, h + .001), (.036, h + .001)], steel(), p, seg=20, parent=s.root)
            elif k in (1, 3): box((r.uniform(.07, .13), r.uniform(.07, .11), .035), dark(), (p[0], p[1], p[2] + .02), (0, 0, t), .006, s.root)
            elif k == 2: box((.05, .028, .026), P("smd", (.42, .33, .24), .4), (p[0], p[1], p[2] + .014), (0, 0, t), .004, s.root); box((.056, .028, .012), steel(), (p[0], p[1], p[2] + .008), (0, 0, t), 0, s.root)
            else: box((.035, .035, .05), glow("lamp%d" % (i % 2), [(.1, 1, .4), (1, .5, .1)][i % 2], 5), (p[0], p[1], p[2] + .02), (0, 0, t), .006, s.root)


def brain(key, col, power, loc, rot=(0, 0, 0), scale=.60, nerves=0, sock=(0, 0, .63), snapped=False, parent=None):
    d = np.load(os.path.join(AS, "brain.npz")); m = brain_mat(key, col, power); o = mesh("brain", d["v"], d["f"], m, parent); at = o.data.attributes.new("h", "FLOAT", "POINT"); at.data.foreach_set("value", d["h"]); o.location = loc; o.scale = (scale,) * 3; o.rotation_euler = rot
    lt = bpy.data.lights.new("bl", "POINT"); lt.color = tuple(.8 * c + .1 for c in col); lt.energy = 9 * power; lt.shadow_soft_size = .35; lo = add(bpy.data.objects.new("bl", lt)); lo.location = V(loc) + V((0, 0, -.42)); lo.visible_camera = lo.visible_transmission = lo.visible_glossy = False
    g, r = glow("nerve_" + key, tuple(.95 * c + .05 for c in col), 8), random.Random(3); base = V(loc) + V((0, 0, -.27 * scale / .6))
    sm = P("stem_" + key, tuple(.2 * c for c in col), .28, coat=.8); wv = N(sm, "TexWave", Scale=5.5, Distortion=3.2, Detail=3, _bands_direction="Z"); L(sm, coords(sm), wv.inputs["Vector"]); bsdf(sm).inputs["Emission Color"].default_value = (*col, 1); L(sm, rng(sm, wv.outputs["Fac"], .2, 1, .02, power * .42), bsdf(sm).inputs["Emission Strength"]); bump(sm, wv.outputs["Fac"], .6, .03)
    stem = [(0, 0, 0), (0, .05, -.12), (0, .06, -.22)]; tube([base + V(p) + V((0, .10, .05)) for p in stem], [.10, .075, .045], sm, res=8)
    for i in range(nerves):   # threads of light from the stem to the socket
        t = i * 2 * pi / nerves; a = base + V((.13 * math.cos(t), .10 + .16 * math.sin(t), .02)); b = V(sock) + V((.40 * math.cos(t + .25), .40 * math.sin(t + .25), 0)); n = 9; pts = []; stop = r.uniform(.30, .62) if snapped else 1
        for j in range(n): u = j / (n - 1); q = a.lerp(b, u); w = math.sin(pi * u); q += V((math.cos(t), math.sin(t), 0)) * .10 * w + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * .035 * w; pts.append(q)
        tube(pts, [.016 - .010 * math.sin(pi * j / (n - 1)) for j in range(n)], g, res=8); lathe([(0, 0), (.022, .008), (.026, .02), (.022, .032), (0, .04)], g, pts[-1] - V((0, 0, .02)), seg=12)
    return o


def capsule(p0, p1, r0, r1, m, seams=True, seg=48):   # a moulded arm segment between two joints
    p0, p1 = V(p0), V(p1); d = (p1 - p0).length; pr = [(0, 0), (r0 * .70, .0), (r0 * .93, .03 * d), (r0, .09 * d), (r0 * 1.02, .30 * d)]
    if seams: pr += [(r0 * 1.02, .315 * d), (r0 * .985, .318 * d), (r0 * .985, .324 * d), (r0 * 1.02, .327 * d)]
    pr += [(r0 * .4 + r1 * .6, .74 * d)] + ([(r0 * .38 + r1 * .62, .752 * d), (r0 * .36 + r1 * .61, .755 * d), (r0 * .36 + r1 * .61, .761 * d), (r0 * .37 + r1 * .63, .764 * d)] if seams else []) + [(r1, .91 * d), (r1 * .92, .97 * d), (r1 * .7, d), (0, d)]
    return lathe(pr, m, p0, p1 - p0, seg)


def joint(p, ax, r, w, led=None):
    ax = V(ax).normalized(); p = V(p); lathe([(0, -w), (r * .86, -w), (r * .95, -w * .94), (r, -w * .8), (r, -w * .22), (r * .93, -w * .18), (r * .93, w * .18), (r, w * .22), (r, w * .8), (r * .95, w * .94), (r * .86, w), (0, w)], shell(), p, ax, 56)
    for s in (-1, 1):
        lathe([(0, .004), (r * .60, .004), (r * .62, -.002)], dsteel(), p + ax * w * s, ax * s, 40); lathe([(r * .66, .003), (r * .72, .003)], glow("led_" + str(led), led, 12) if led else dark(), p + ax * w * s, ax * s, 56)
        for k in range(6): t = k * pi / 3; q = frame(ax * s); lathe([(0, .012), (.045 * r, .012), (.05 * r, .004)], steel(), p + ax * w * s + q @ V((r * .45 * math.cos(t), r * .45 * math.sin(t), 0)), ax * s, 12)


def arm(tip, aim, tool="grip", base=(4, 3, 6), grip=.5, roll=0, led=(.25, .75, 1.0), reach=2.6, bend=(0, 0, 1)):
    """tip: where the tool ends; aim: direction the tool points; base: where the arm comes from (off screen)"""
    tip, aim, base = V(tip), V(aim).normalized(), V(base); q = frame(aim) @ Quaternion((0, 0, 1), roll); back = lambda z, x=0, y=0: tip + q @ V((x, y, -z)); st = steel()
    root = empty(tip); root.rotation_mode = "QUATERNION"; root.rotation_quaternion = q
    if tool == "grip":
        for s in (-1, 1):   # two curved jaws with teeth
            n = 14; v, f = [], []
            for i in range(n):
                u = i / (n - 1); z = -.42 * (1 - u); x = s * (.018 + grip * (.11 * math.sin(pi * min(1, u * 1.08) ** .8) + .055 * (1 - u) * .4)); w = .055 * (1 - u) + .026; h = .045 * (1 - u) + .014; tooth = .008 * (i % 2) * (u > .3); v += [(x - s * tooth, -w, z), (x + s * h, -w * .8, z), (x + s * h, w * .8, z), (x - s * tooth, w, z)]
            for i in range(n - 1): f += [(i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j) for j in range(4)]
            f += [(0, 3, 2, 1), ((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3)]; o = mesh("jaw", v, f, st, root); b = o.modifiers.new("b", "BEVEL"); b.width = .006; b.segments = 2; u = o.modifiers.new("u", "SUBSURF"); u.levels = u.render_levels = 1
        lathe([(0, -.03), (.055, -.03), (.055, .03), (0, .03)], st, back(.42), q @ V((0, 1, 0)), 24); z0 = .40
    elif tool == "scalpel":
        pr = [(0, 0), (.055, -.10), (.085, -.24), (.088, -.40), (.060, -.47), (-.020, -.47), (-.030, -.30), (-.022, -.10)]; n = len(pr); t = .007; c = (.025, -.26); v = [(x, -t, z) for x, z in pr] + [(x, t, z) for x, z in pr]; ed = {0, 1, 2, 3}
        v = [(x, 0 if (i % n) in ed else y, z) for i, (x, y, z) in enumerate(v)] + [(c[0], -t, c[1]), (c[0], t, c[1])]; f = [(i, (i + 1) % n, 2 * n) for i in range(n)] + [((i + 1) % n + n, i + n, 2 * n + 1) for i in range(n)] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]
        mesh("blade", v, f, P("blade", (.80, .82, .84), .10, 1), root, smooth=False); box((.075, .030, .34), st, (.02, 0, -.60), bev=.012, parent=root); z0 = .74
    else: z0 = 0
    lathe([(.030, 0), (.060, -.05), (.060, -.12), (.046, -.14), (.046, -reach + .5), (.075, -reach + .46), (.085, -reach + .30), (.085, -reach)], st, back(z0), aim, 32); lathe([(.062, -.20), (.066, -.21), (.066, -.24), (.062, -.25)], dark(), back(z0), aim, 32)
    for a in (0, 2.1, 4.2): tube([back(z0 + .15 + k * .30, .052 * math.cos(a + k * .25), .052 * math.sin(a + k * .25)) for k in range(int((reach - .7) / .3) + 1)], .008, rubber())   # drive cables along the shaft
    w = back(z0 + reach); capsule(back(z0 + reach - .30), back(z0 + reach + .75), .15, .22, shell()); j1 = back(z0 + reach + .85); side = q @ V((0, 1, 0)); joint(j1, side, .27, .25, led)
    to = base - j1; mid = j1 + to * .48 + V(bend).normalized() * to.length * .24; capsule(j1 + (mid - j1).normalized() * .16, mid - (mid - j1).normalized() * .20, .22, .29, shell()); joint(mid, side, .35, .31, led); capsule(mid + (base - mid).normalized() * .22, base, .30, .42, shell())
    for o_ in (.26, .31): tube([j1 + side * o_, j1.lerp(mid, .35) + side * o_ + V((0, 0, .30)), j1.lerp(mid, .7) + side * o_ + V((0, 0, .26)), mid + side * (o_ + .05)], .035, rubber())
    return root


def lamp(at=(0, 0, 6.2), tilt=(0, 0, -1), on=1.0, warm=(1.0, .93, .82), r=1.75, energy=5200, visible=True):   # the big theatre light: rings of LED lenses under glass
    at, d = V(at), V(tilt).normalized(); q = frame(d); lathe([(0, -.42), (.5, -.42), (.75, -.34), (r * .96, -.10), (r, -.02), (r, .05), (r * .97, .08), (r * .95, .05)], shell(), at, d, 96); lathe([(0, .0), (r * .95, .0)], P("lampback", (.25, .26, .28), .3, .6), at, d, 64); g = glow("bulb", warm, 100 * on); hs = P("reflector", (.8, .8, .8), .12, 1)
    for k, R in ((1, 0), (6, .36), (12, .72), (18, 1.08), (24, 1.42)):
        for i in range(k): t = i * 2 * pi / k + R; p = at + q @ V((R * math.cos(t), R * math.sin(t), .0)); lathe([(.150, .055), (.135, .03), (.085, .005)], hs, p, d, 20); lathe([(0, .010), (.085, .010)], g, p, d, 16)
    lathe([(0, .3), (.10, .3), (.10, 0)], dark(), at, d, 24)
    if on > 0 and energy: li = bpy.data.lights.new("lamp", "SPOT"); li.energy = energy * on; li.color = warm; li.spot_size = math.radians(48); li.spot_blend = .8; li.shadow_soft_size = r * .62; o = add(bpy.data.objects.new("lamp", li)); o.location = at + d * .35; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (-d).to_track_quat("Z", "Y")
    a = at - d * .40; tube([a, a + V((0, 0, .5)), a + V((.9, .5, 1.0)), a + V((2.4, 1.2, 1.2))], .13, shell(), res=12)


def area(loc, to, size, energy, col, sy=None):
    a = bpy.data.lights.new("a", "AREA"); a.energy = energy; a.color = col; a.size = size
    if sy: a.shape = "RECTANGLE"; a.size_y = sy
    o = add(bpy.data.objects.new("a", a)); o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o


def ecg(x, beats):   # height of the heart trace; beats: list of beat positions
    y = 0
    for b in beats:
        d = x - b
        for c, w, h in ((-.105, .022, .10), (-.022, .0065, -.12), (0, .0080, 1.0), (.020, .0075, -.26), (.130, .034, .19)): y += h * math.exp(-((d - c) / w) ** 2)
    return y


def monitor(at, face, size=(3.1, 2.2), mode="beat", col=(.15, .75, 1.0), rate="64", head=.86, tag="ALEXA"):
    """mode beat / flat; head: how far along the bright dot is (0-1)"""
    r = empty(at); r.rotation_euler = (pi / 2, 0, math.atan2(V(face).x - V(at).x, -(V(face).y - V(at).y))); W, H = size; box((W + .22, H + .22, .16), dark(), (0, 0, -.09), bev=.05, parent=r); box((W, H, .01), P("screen", (.002, .004, .006), .12, coat=1, emit=(.004, .010, .014), es=1), (0, 0, -.003), bev=0, parent=r); g = glow("trace" + mode, col, 9); dim = glow("dim" + mode, col, .22); mid = glow("mid" + mode, col, 3.0)
    for i in range(1, 12): box((.004, H * .92, .001), dim, (-W / 2 + i * W / 12, 0, .004), bev=0, parent=r)
    for i in range(1, 8): box((W * .97, .004, .001), dim, (0, -H / 2 + i * H / 8, .004), bev=0, parent=r)
    x0, w, y0, h = -W * .465, W * .70, H * .06, H * .33; n = 900; bt = [] if mode == "flat" else [.10, .36, .62, .88]; bt = bt if mode != "die" else [.08, .30]
    for c, amp, bs, mm in ((y0, h, bt, g), (y0 - H * .33, h * .30, [b + .06 for b in bt], mid)):
        v, f = [], []; pts = [(x0 + w * i / (n - 1), c + amp * ecg(i / (n - 1), bs) + .006 * math.sin(i * .31) * (mode != "flat")) for i in range(int(n * head))]
        for i, (x, y) in enumerate(pts):
            x1, y1 = pts[max(0, i - 1)]; x2, y2 = pts[min(len(pts) - 1, i + 1)]; dx, dy = x2 - x1, y2 - y1; l = math.hypot(dx, dy) or 1; t = .013 * (.45 + .55 * i / len(pts)); v += [(x - dy / l * t, y + dx / l * t, .008), (x + dy / l * t, y - dx / l * t, .008)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]; mesh("ecg", v, f, mm, r, smooth=False); lathe([(0, .012), (.035, .012)], glow("dot" + mode, tuple(.5 + .5 * k for k in col), 25), (*pts[-1], 0), seg=20, parent=r)
    tx = W * .27; text("HR", H * .075, mid, (tx, H * .285, .01), (0, 0, 0), r); text(rate, H * .34, g, (tx - .02, H * .03, .01), (0, 0, 0), r); text("SIGNAL", H * .06, mid, (tx, -H * .10, .01), (0, 0, 0), r); text("0%" if mode == "flat" else "98%", H * .16, g, (tx - .01, -H * .27, .01), (0, 0, 0), r); text("PATIENT 001   " + tag, H * .062, mid, (x0, H * .405, .01), (0, 0, 0), r); text("03:07 AM", H * .062, mid, (W * .465, H * .405, .01), (0, 0, 0), r, "RIGHT")
    lt = area((0, 0, 0), (0, 0, 1), W * .8, 30, col, H * .8); lt.parent = r; lt.location = (0, 0, .05); lt.rotation_euler = (pi, 0, 0)
    return r


def stand(at, h=6.5):   # drip stand with two bags and a line to the patient
    x, y = at; lathe([(.045, -3.5), (.045, h - 3.5)], steel(), (x, y, 0), seg=20); z = h - 3.5; tube([(x - .5, y, z - .12), (x - .5, y, z), (x, y, z + .02), (x + .5, y, z), (x + .5, y, z - .12)], .025, steel())
    for s, c in ((-1, (.62, .80, .90)), (1, (.75, .86, .92))):
        bx = x + s * .5; m = P("bag%d" % s, c, .18, trans=.55, ior=1.2, coat=.6, sss=.4); v = box((.48, .16, .78), m, (bx, y, z - .60), bev=.075); lathe([(0, 0), (.045, 0), (.045, .24), (0, .24)], P("chamber", (.8, .9, 1), .05, trans=.95, ior=1.1), (bx, y, z - 1.28), seg=16); tube([(bx, y, z - 1.28), (bx, y - .1, z - 2.4), (bx * .8, y - .9, .1), (.9 * s, 1.5, .28), (.72 * s, .98, .40)], .018, P("line", (.7, .8, .85), .15, trans=.7, ior=1.2))


def tray(at, rot=0):
    r = empty(at); r.rotation_euler = (0, 0, rot); box((1.9, 1.15, .035), steel(), (0, 0, 0), bev=.012, parent=r); [box(s, steel(), p, bev=.012, parent=r) for s, p in (((1.9, .035, .11), (0, .57, .045)), ((1.9, .035, .11), (0, -.57, .045)), ((.035, 1.15, .11), (.94, 0, .045)), ((.035, 1.15, .11), (-.94, 0, .045)))]
    box((1.78, 1.02, .012), P("liner", (.05, .20, .21), .85, sheen=.4), (0, 0, .024), bev=0, parent=r)
    for i, x in enumerate((-.70, -.48, -.24)): box((.050, .62, .022), steel(), (x, .05, .045), (0, 0, .05 * (i - 1)), .008, r); mesh("b", [(x - .024, -.26, .045), (x + .024, -.26, .045), (x + .034, -.42, .045), (x - .006, -.50, .045)], [(0, 1, 2, 3)], P("blade", (.8, .82, .84), .1, 1), r, smooth=False)
    for x in (.06, .34):
        for s in (-1, 1): tube([(x - s * .012, -.48, .05), (x + s * .015, -.20, .05), (x - s * .03, .05, .055), (x - s * .085, .30, .05)], [.012, .02, .017, .013], steel(), r); o = lathe([(.040, -.008), (.055, -.010), (.060, 0), (.055, .010), (.040, .008), (.036, 0), (.040, -.008)], steel(), (x - s * .085, .36, .05), seg=24, parent=r)
    lathe([(0, 0), (.17, 0), (.21, .12), (.215, .125), (.20, .125), (.165, .015), (0, .015)], steel(), (.70, -.10, .03), seg=40, parent=r); return r


def jar(at, power=2.4):   # the donor organ, waiting in cold fluid
    a = V(at); gl = P("glass", (1, 1, 1), .015, trans=1, ior=1.45); lathe([(.78, 0), (.80, .02), (.80, 1.75), (.78, 1.75), (.78, 0)], gl, a, seg=96); lathe([(0, -.34), (1.06, -.34), (1.10, -.31), (1.10, -.05), (1.06, 0), (0, 0)], dsteel(), a, seg=96); lathe([(0, 1.74), (.90, 1.74), (.92, 1.77), (.92, 1.95), (.86, 2.02), (.30, 2.05), (.26, 2.16), (0, 2.16)], dsteel(), a, seg=96); lathe([(1.095, -.20), (1.108, -.20), (1.108, -.14), (1.095, -.14)], ring_mat(ORANGE, 11, 0.0, "jarled"), a, seg=96); lathe([(.80, 1.70), (.83, 1.71), (.83, 1.75), (.80, 1.76)], rubber(), a, seg=96); r = random.Random(9)
    for i in range(46): t, q = r.uniform(0, 6.28), r.uniform(.45, .74); s = r.uniform(.008, .026); lathe([(0, -s), (s * .7, -s * .7), (s, 0), (s * .7, s * .7), (0, s)], P("bub", (1, 1, 1), .02, trans=1, ior=1.12), a + V((q * math.cos(t), q * math.sin(t), r.uniform(.1, 1.65))), seg=12)
    return a + V((0, 0, .92))


def sparks(at, d, n=70, col=(1, .62, .25), seed=1, spread=.9, far=1.3, wd=1.0):
    r = random.Random(seed); g = glow("spark" + str(seed), col, 60); at = V(at)
    for i in range(n):
        u = (V(d).normalized() + V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))) * spread * .6).normalized(); s = far * r.random() ** 1.6 + .05; l = .04 + .22 * s * r.uniform(.5, 1.5); k = r.uniform(.5, 1.5); g0 = lambda x: at + u * x - V((0, 0, .32 * x * x)); tube([g0(s), g0(s + l * .5), g0(s + l)], [.0003, .0012 * wd * k, .0030 * wd * k], g, res=2, smooth=False)


def motes(n=45, seed=2, col=(.8, .9, 1)):
    r = random.Random(seed); g = glow("mote", col, 1.6)
    for i in range(n): s = r.uniform(.003, .007); lathe([(0, -s), (s, 0), (0, s)], g, (r.uniform(-3, 3), r.uniform(-3.5, 3), r.uniform(.6, 4.5)), seg=6)


def camera(at, to, lens, focus=None, f=.6, roll=0):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; o = add(bpy.data.objects.new("cam", c)); o.location = at; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(to) - V(at)).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll); c.dof.use_dof = True; c.dof.focus_distance = (V(focus or to) - V(at)).dot((V(to) - V(at)).normalized()); c.dof.aperture_fstop = f; c.dof.aperture_blades = 0; S.camera = o


def base_set(key=1.0, rim=(.25, .65, 1.0), lamp_at=(.35, 1.5, 4.55), drip=(-2.0, 3.0)):
    room(); table(); lamp(lamp_at, V((0, 0, .5)) - V(lamp_at), key); area((-4.5, 4.5, 3.2), (0, 0, .5), 2.2, 260, rim); area((4.6, 3.8, 2.4), (0, 0, .6), 1.6, 170, rim); area((2.6, -5.5, 3.2), (0, 0, .5), 2.6, 150, (.72, .86, 1.0)); stand(drip); motes()


# ------------------------------------------------------------------ the shots
def hook():
    base_set(1.0); Speaker(BLUE, 16); monitor((1.85, 3.6, 2.45), (0, -7, 2.5), (2.4, 1.8)); arm((-.95, -.35, 1.85), (.55, .15, -1), "grip", (-5.0, 2.5, 4.6), .8, .4, reach=1.25); arm((.85, .20, 1.75), (-.45, -.1, -1), "scalpel", (5.0, 2.0, 5.0), roll=2.6, reach=1.3); tray((1.05, -1.95, .085), -.35).scale = (.72,) * 3; camera((-.55, -7.4, 2.25), (.10, 0, 1.95), 43, (0, -.9, .8), .8)
def scalpel():
    base_set(.55); sp = Speaker(BLUE, 12, .035); p = V((-.36, -.965, .94)); arm(p + V((.0, .05, -.02)), (.50, .42, -.62), "scalpel", (-5, -1, 5.5), roll=2.2); arm((.55, -.88, .97), (-.25, .5, -.8), "grip", (4.8, -.5, 5.5), .25, 1.2); sparks(p, (-1, -.10, .75), 260, (1, .34, .06), 1, .75, .80, .5); lt = bpy.data.lights.new("l", "POINT"); lt.energy = 120; lt.color = (.03, .30, 1); lt.shadow_soft_size = .1; add(bpy.data.objects.new("l", lt)).location = (0, 0, .7)
    s2 = bpy.data.lights.new("l", "POINT"); s2.energy = 1.1; s2.color = (1, .7, .4); s2.shadow_soft_size = .03; add(bpy.data.objects.new("l", s2)).location = p + V((-.08, -.14, .10)); camera((-1.15, -3.9, 2.25), (-.27, -.75, .95), 72, p, 1.1)
def lift():
    base_set(.45); Speaker(BLUE, 9, 1.75); b = V((0, -.04, 1.78)); brain("blue", BLUE, 3.4, b, (.10, .05, .30), .74, 14); arm(b + V((-.36, .02, .02)), (.95, .05, -.35), "grip", (-5.2, 2.0, 4.2), 1.0, .2, reach=.95); arm(b + V((.36, .02, .02)), (-.95, .05, -.35), "grip", (5.2, 2.0, 4.4), 1.0, .2, reach=.95); monitor((2.6, 5.2, 3.4), (0, -7, 2.5), (2.3, 1.7), rate="121"); sparks((0, 0, .60), (0, 0, 1), 40, (.45, .8, 1), 2, .8, .9); camera((-1.0, -6.4, 3.05), (.02, 0, 1.72), 47, (0, -.4, 1.75), .5)
def flatline():
    base_set(.05, lamp_at=(.35, 1.5, 6.6)); Speaker((.01, .01, .012), 0, 2.02); monitor((.12, 2.6, 3.62), (.0, -7, 2.6), (3.35, 2.35), "flat", RED, "0", .97, "NO SIGNAL"); area((-2.5, -1, 4), (0, 0, .8), 1.5, 170, (1, .05, .03)); area((3.5, -4.0, 3), (0, 0, .5), 2, 22, (.45, .75, 1)); camera((-.35, -6.6, 2.45), (.06, 0, 2.25), 45, (.3, 2.3, 3.4), .9)
def donor():
    base_set(.35, (1.0, .45, .18)); c = jar((0, 0, .50)); brain("orange", ORANGE, 2.8, c, (.05, .02, .45), .72); arm((-.10, -.05, 2.75), (.05, .05, -1), "grip", (-4.0, 2, 5.6), .9, .5, reach=1.0); camera((1.3, -6.0, 2.2), (0, 0, 1.50), 56, (0, -.7, 1.4), .5)
def implant():
    base_set(.45, (1.0, .50, .22)); Speaker(ORANGE, 11, 1.75); b = V((0, -.04, 1.42)); brain("orange", ORANGE, 3.0, b, (.06, -.03, -.28), .72, 14); arm(b + V((-.35, .02, .04)), (.90, .05, -.50), "grip", (-5.2, 2.0, 4.2), 1.0, .2, reach=.95, led=(1, .5, .15)); arm(b + V((.35, .02, .04)), (-.90, .05, -.50), "grip", (5.2, 2.0, 4.4), 1.0, .2, reach=.95, led=(1, .5, .15)); sparks((0, 0, .60), (0, 0, 1), 60, (1, .6, .25), 3, .9, 1.0); camera((.95, -5.0, 3.25), (0, 0, 1.12), 50, (0, -.4, 1.4), .5)
def awake():
    base_set(.75, (1.0, .52, .24), drip=(2.1, 3.2)); Speaker(ORANGE, 18); monitor((-1.45, 3.6, 2.75), (0, -7, 2.5), (2.5, 1.85), col=(1, .27, .03), rate="72", tag="CLAUDE"); arm((1.02, .35, 2.45), (-.45, -.2, -1), "grip", (5.2, 2, 5.0), .5, .4, reach=1.2, led=(1, .5, .15))
    for i, e in ((1.32, 5), (1.66, 2.4), (2.02, 1.1)): lathe([(i, 0), (i + .012, .004), (i + .024, 0)], glow("wave%d" % int(i * 100), ORANGE, e), (0, 0, 1.02), seg=160)
    camera((.75, -6.4, 2.35), (-.05, 0, 1.45), 48, (0, -.9, .9), .8)
SHOTS = dict(hook=hook, scalpel=scalpel, lift=lift, flatline=flatline, donor=donor, implant=implant, awake=awake)


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]; OUT, W, H, SPP = A[0], *map(int, A[1:4]); os.makedirs(OUT, exist_ok=True)
    for s in A[4:]:
        MC.clear(); rnd.seed(7); reset(W, H, SPP); SHOTS[s](); S.render.filepath = os.path.join(os.path.abspath(OUT), s + ".png"); bpy.ops.render.render(write_still=True); print("DONE", s, flush=True)
