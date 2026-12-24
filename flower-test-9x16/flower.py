"""A dahlia opens in 2 seconds (60 frames, 30 fps).  blender -b --factory-startup --python flower.py -- OUT W H SAMPLES FRAMES...   (FRAMES: 0-59 or 0 30 59)"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT, W, H, SPP = A[0], *map(int, A[1:4]); FR = [i for x in A[4:] for i in (range(int(x.split("-")[0]), int(x.split("-")[1]) + 1) if "-" in x else [int(x)])]
N, FPS, NP, NU, NV = 60, 30, 118, 26, 13
rng = np.random.default_rng(4); GA = math.pi * (3 - 5 ** .5)
sm = lambda x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(np.clip(x, 0, 1)); mix = lambda a, b, k: a + (b - a) * k

bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = "CYCLES"; S.render.resolution_x, S.render.resolution_y = W, H; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.render.fps = FPS; S.cycles.max_bounces = 10; S.cycles.transmission_bounces = 8; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; S.cycles.sample_clamp_indirect = 6; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .25; S.render.image_settings.file_format = "PNG"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    if any(d.use for d in pr.devices): S.cycles.device = "GPU"; S.cycles.denoising_use_gpu = True; print("GPU")
except Exception as e: print("CPU:", e)
S.world = bpy.data.worlds.new("w"); S.world.use_nodes = True; S.world.node_tree.nodes["Background"].inputs[0].default_value = (.010, .022, .018, 1); S.world.node_tree.nodes["Background"].inputs[1].default_value = 1
n, L = S.world.node_tree.nodes, S.world.node_tree.links; tc, vm, g, lp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeVectorMath"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeLightPath")   # what the camera sees far away: a warm glow in deep green
vm.operation = "DISTANCE"; vm.inputs[1].default_value = (.74, 1.42, 0); sc = n.new("ShaderNodeVectorMath"); sc.operation = "MULTIPLY"; sc.inputs[1].default_value = (1, H / W, 0); L.new(tc.outputs["Window"], sc.inputs[0]); L.new(sc.outputs[0], vm.inputs[0]); L.new(vm.outputs["Value"], g.inputs[0]); e = g.color_ramp.elements; e[0].position, e[0].color = 0, (.150, .125, .040, 1); e[1].position, e[1].color = 1.0, (.004, .012, .010, 1); e.new(.55).color = (.028, .060, .030, 1)
bg = n.new("ShaderNodeBackground"); L.new(g.outputs[0], bg.inputs[0]); mx = n.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(n["Background"].outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], n["World Output"].inputs[0])
link = bpy.context.collection.objects.link


def mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]
def grid(nu, nv, k=0): i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij"); a = (i * nv + j).ravel() + k; return np.stack([a, a + nv, a + nv + 1, a + 1], 1)
def mesh(name, v, f, m, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v.reshape(-1, 3).tolist(), [], f.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.materials.append(m)
    if uv is not None: l = me.uv_layers.new(name="uv"); l.data.foreach_set("uv", uv[f.ravel()].ravel().astype(np.float32))
    me.update(); o = bpy.data.objects.new(name, me); link(o); return o


def petal_mat():   # deep heart to pale tip, fine long veins, and light passing through
    m, n, L, b = mat("petal"); uv = n.new("ShaderNodeUVMap"); sp = n.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0]); r = n.new("ShaderNodeValToRGB"); L.new(sp.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position, e[0].color = .12, (.32, .006, .040, 1); e[1].position, e[1].color = 1, (.98, .55, .46, 1); e.new(.48).color = (.78, .032, .115, 1); e.new(.80).color = (.93, .17, .21, 1)
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 34, 1); L.new(uv.outputs[0], mp.inputs[0]); no = n.new("ShaderNodeTexNoise"); no.inputs["Detail"].default_value = 5; no.inputs["Scale"].default_value = 1; L.new(mp.outputs[0], no.inputs["Vector"])
    v = n.new("ShaderNodeMapRange"); v.inputs["From Min"].default_value, v.inputs["From Max"].default_value, v.inputs["To Min"].default_value, v.inputs["To Max"].default_value = .32, .68, .70, 1.10; L.new(no.outputs["Fac"], v.inputs[0])
    mu = n.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; L.new(r.outputs[0], mu.inputs[0]); L.new(v.outputs[0], mu.inputs["Scale"]); L.new(mu.outputs[0], b.inputs["Base Color"])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35; bp.inputs["Distance"].default_value = .012; L.new(no.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .46; b.inputs["Sheen Weight"].default_value = .25; b.inputs["Specular IOR Level"].default_value = .35
    t = n.new("ShaderNodeBsdfTranslucent"); L.new(mu.outputs[0], t.inputs[0]); L.new(bp.outputs[0], t.inputs[1]); x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = .40; L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], n["Material Output"].inputs[0]); return m


def green(c, rough=.45, tr=.25):
    m, n, L, b = mat("green"); no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 9; r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*[x * .55 for x in c], 1); r.color_ramp.elements[1].color = (*[x * 1.4 for x in c], 1); L.new(no.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    t = n.new("ShaderNodeBsdfTranslucent"); L.new(r.outputs[0], t.inputs[0]); x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = tr; L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], n["Material Output"].inputs[0]); return m


# --- petals: i = 0 is the outermost. Each is a strip that leaves the heart at an angle and curls; opening changes only angle and curl.
u, v = np.linspace(0, 1, NU), np.linspace(-1, 1, NV); UU, VV = np.meshgrid(u, v, indexing="ij"); q = np.arange(NP) / (NP - 1); az = np.arange(NP) * GA + rng.normal(0, .035, NP)
LEN = mix(1.42, .34, q ** 1.15) * rng.normal(1, .035, NP); WID = mix(.250, .105, q ** 1.1) * rng.normal(1, .05, NP); R0 = mix(.20, .015, q ** .8); Z0 = mix(-.10, .16, q ** .8); PH = rng.uniform(0, 6.3, NP); TW = rng.normal(0, .10, NP)
WU = np.sin(np.pi * np.clip(u, 0, 1) ** .78 * .965 + .035) ** .66 * (1 - .22 * u ** 8); WU = np.maximum(WU, .02)


def petals(t):   # t seconds; the outer rows lead, the heart follows and stays half shut
    a = sm((t + .30 - .95 * q ** 1.0) / 1.30); wob = .030 * np.exp(-1.6 * max(0, t - 1.1)) * np.sin(5 * t + PH)
    o0, o1 = mix(74, 14, q ** .95), mix(104, 4, q ** .85); c0, c1 = mix(40, 16, q), mix(-46, -26, q)   # angle from straight up at base and tip, open and shut, degrees
    P0, P1 = np.radians(mix(c0, o0, a)) + wob, np.radians(mix(c1, o1, a)) + wob; g = mix(.9, 1, a) * LEN
    ph = P0[:, None] + (P1 - P0)[:, None] * u[None] ** 1.25; ds = g[:, None] / (NU - 1); r = R0[:, None] + np.cumsum(np.sin(ph) * ds, 1) - np.sin(ph[:, :1]) * ds; z = Z0[:, None] + np.cumsum(np.cos(ph) * ds, 1)
    w = WID[:, None] * WU[None]; cup = mix(1.15, .62, a)[:, None] * (1 - .35 * u[None]); y = w[..., None] * VV[None]; off = cup[..., None] * w[..., None] * VV[None] ** 2 + .010 * np.sin(9 * UU[None] + PH[:, None, None]) * VV[None] ** 2 * UU[None] - .012 * np.exp(-(VV[None] / .10) ** 2) * (1 - UU[None])
    y = y * (1 - .18 * VV[None] ** 2 * cup[..., None]); nr, nz = -np.cos(ph)[..., None], np.sin(ph)[..., None]; X, Z = r[..., None] + nr * off, z[..., None] + nz * off + TW[:, None, None] * y * UU[None]
    ca, sa = np.cos(az)[:, None, None], np.sin(az)[:, None, None]; return np.stack([X * ca - y * sa, X * sa + y * ca, Z], -1)


P = petals(0.); F = np.concatenate([grid(NU, NV, k * NU * NV) for k in range(NP)]); fl = mesh("petals", P, F, petal_mat(), np.tile(np.stack([UU, VV * .5 + .5], -1).reshape(-1, 2) , (NP, 1)) + np.repeat(np.stack([np.zeros(NP), np.arange(NP) * 1.7], 1), NU * NV, 0)); sd = fl.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = 1; root = bpy.data.objects.new("root", None); link(root); fl.parent = root

# --- dew: drops that ride on the petals (hidden: at this size they read as dark specks)
gm, n_, L_, gb = mat("dew"); gb.inputs["Transmission Weight"].default_value = 1; gb.inputs["Roughness"].default_value = 0; gb.inputs["IOR"].default_value = 1.33; lp, tr, mx = n_.new("ShaderNodeLightPath"), n_.new("ShaderNodeBsdfTransparent"), n_.new("ShaderNodeMixShader"); L_.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L_.new(gb.outputs[0], mx.inputs[1]); L_.new(tr.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], n_["Material Output"].inputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16); ball = bpy.context.object; ball.hide_render = True; ball.data.materials.append(gm); ball.data.polygons.foreach_set("use_smooth", np.ones(len(ball.data.polygons), bool)); DEW = []
for _ in range(120):
    k, i, j = rng.integers(0, 80), rng.integers(9, NU - 3), rng.integers(2, NV - 2); o = bpy.data.objects.new("d", ball.data); link(o); o.hide_render = True; o.parent = root; DEW.append((o, k, i, j, .006 + .020 * rng.random() ** 3))

# --- stem, sepals, leaves
stem = green((.075, .16, .045)); leaf = green((.040, .125, .035), .38, .3); cu = bpy.data.curves.new("stem", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .062; cu.bevel_resolution = 6; sp = cu.splines.new("NURBS"); sp.points.add(4); sp.use_endpoint_u = True
for a, b in zip(sp.points, ((0, 0, -.10), (.02, .02, -.6), (.10, .05, -1.4), (.12, .0, -2.6), (.0, .0, -4.2))): a.co = (*b, 1)
so = bpy.data.objects.new("stem", cu); link(so); cu.materials.append(stem); so.parent = root; bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=.21, location=(0, 0, -.10)); cal = bpy.context.object; cal.scale = (1, 1, .72); cal.data.materials.append(stem); cal.data.polygons.foreach_set("use_smooth", np.ones(len(cal.data.polygons), bool)); cal.parent = root


def blade(L, w, bend, m, loc, rot):
    x = L * u; z = bend * u ** 2; ww = w * np.sin(np.pi * u ** .8 * .97 + .03) ** .9 * (1 + .05 * np.sin(38 * u)); V = np.stack([np.repeat(x[:, None], NV, 1), ww[:, None] * v[None], z[:, None] + .35 * ww[:, None] * np.abs(v)[None] + .02 * np.sin(30 * u)[:, None] * np.abs(v)[None]], -1); o = mesh("leaf", V, grid(NU, NV), m); o.location = loc; o.rotation_euler = rot; o.modifiers.new("s", "SUBSURF").render_levels = 1; return o
for k in range(8): blade(.46, .10, -.10, stem, (0, 0, -.16), (0, math.radians(14), k * math.pi / 4 + .2)).parent = root
for L, w, b, loc, rot in ((1.9, .46, -.7, (.08, 0, -1.35), (.2, -.45, .35)), (1.8, .44, -.6, (.10, 0, -1.75), (-.2, -.5, 2.75)), (1.6, .40, -.5, (.12, 0, -2.1), (.1, -.6, -1.3))): blade(L, w, b, leaf, loc, rot).parent = root
for k in range(26):   # soft foliage far behind
    a = rng.uniform(-1, 1); blade(2.4, .5, -.8, leaf, (a * 6.5, rng.uniform(6, 11), rng.uniform(-8, -1.2)), (rng.uniform(-1, 1), rng.uniform(-1.4, -.4), rng.uniform(0, 6.3)))
for k in range(34):   # out-of-focus points of light through the leaves
    m = bpy.data.materials.new("bokeh"); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new("ShaderNodeEmission"); o_ = n.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o_.inputs[0]); e.inputs[0].default_value = (*[(1, .52, .16), (.62, .85, .20), (1, .30, .22)][k % 3], 1); e.inputs[1].default_value = rng.uniform(.5, 1.9)
    o = bpy.data.objects.new("b", ball.data.copy()); link(o); o.data.materials.clear(); o.data.materials.append(m); o.location = ((lambda d: (rng.uniform(-.34, .34) * d, d - 8, rng.uniform(-.70, .42) * d))(rng.uniform(24, 36))); o.scale = [rng.uniform(.10, .26)] * 3
mo, n, L, b = mat("mote"); b.inputs["Emission Color"].default_value = (1, .62, .25, 1); b.inputs["Emission Strength"].default_value = 1.8; MOTE = []
for k in range(34): o = bpy.data.objects.new("m", ball.data.copy()); link(o); o.data.materials.clear(); o.data.materials.append(mo); o.scale = [rng.uniform(.003, .008)] * 3; MOTE.append((o, Vector((rng.uniform(-2.2, 2.2), rng.uniform(-.8, 2.5), rng.uniform(-2.4, 2.8))), rng.uniform(0, 6.3)))


def area(loc, to, size, power, col):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.color, l.size = power, col, size; o = bpy.data.objects.new("a", l); link(o); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
SUN = area((2.6, 3.6, 3.6), (0, 0, .2), 1.0, 900, (1, .80, .56)); area((-3.4, -2.6, 3.4), (0, 0, .2), 2.2, 210, (1, .93, .90)); area((-3.6, 2.6, .6), (0, 0, 0), 1.6, 230, (.62, .80, 1)); area((2.5, -4.5, -.5), (0, 0, 0), 2.5, 45, (1, .75, .70))
c = bpy.data.cameras.new("c"); C = bpy.data.objects.new("c", c); link(C); S.camera = C; c.lens = 70; c.dof.use_dof = True; c.dof.aperture_fstop = .42
os.makedirs(OUT, exist_ok=True); S.render.use_persistent_data = True
for i in FR:
    dst = os.path.join(OUT, f"{i:04d}.png")
    if os.path.exists(dst): continue
    t = i / FPS; k = sm(t / 2.1 + .02); kc = sm(t / 1.55 + .10); P = petals(t); fl.data.vertices.foreach_set("co", P.astype(np.float32).ravel()); fl.data.update(); root.rotation_euler = (math.radians(mix(16, 38, k)), math.radians(2.0 * math.sin(2 * t)), math.radians(mix(-26, 6, k)))
    for o, p, a, b, r in DEW:
        A0 = P[p, a, b]; nn = np.cross(P[p, a + 1, b] - A0, P[p, a, b + 1] - A0); nn = nn / np.linalg.norm(nn); inward = np.array([-A0[0], -A0[1], 1.2]); nn = nn if nn @ inward > 0 else -nn; o.location = A0 + nn * r * .45; o.rotation_euler = Vector(nn).to_track_quat("Z", "Y").to_euler(); o.scale = (r, r, r * .72)
    for o, p, a in MOTE: o.location = p + Vector((.10 * math.sin(.9 * t + a), .06 * math.cos(t + a), .16 * t + .04 * math.sin(2 * t + a)))
    C.location = Vector((mix(-.55, .10, k), mix(-6.4, -10.7, kc), mix(1.35, 2.95, kc))); to = Vector((0, 0, mix(.22, -.02, k))); C.rotation_euler = (to - C.location).to_track_quat("-Z", "Y").to_euler(); c.dof.focus_distance = (Vector((0, -.45, .35)) - C.location).length
    S.render.filepath = dst + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(dst + ".part.png", dst); print("FRAME", i, flush=True)
