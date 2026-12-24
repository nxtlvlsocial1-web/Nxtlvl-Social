"""Photoreal test: a split-flap departures board where hooks are the flights (Creators 100X, creators funnel).
blender -b --factory-startup -P board.py -- --out test.png [--w 1080 --h 1920 --samples 256]
Everything is modelled here. Font: Barlow Condensed (SIL OFL). World light: Blender's bundled interior.exr."""
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920); ap.add_argument("--samples", type=int, default=256)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]); HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection

# ---------------------------------------------------------------- materials
def mat(name, base, rough=.4, metal=0., emit=0., bump=0., scale=60., rvar=0., coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    if emit: b.inputs["Emission Color"].default_value = (*base, 1); b.inputs["Emission Strength"].default_value = emit
    if bump or rvar:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8; geo = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(geo.outputs["Position"], n.inputs["Vector"])
        if bump: bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .0006; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        if rvar:      # smudges: roughness drifts across the surface
            n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; n2.inputs["Detail"].default_value = 6; n2.inputs["Distortion"].default_value = 1.2; nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .35; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = rough - rvar; mr.inputs["To Max"].default_value = rough + rvar; nt.links.new(n2.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m
FLAP = mat("flap", (.012, .012, .014), .42, bump=.35, scale=900, rvar=.13); SLOT = mat("slot", (.004, .004, .005), .7); HOUSE = mat("house", (.05, .053, .058), .36, .85, bump=.25, scale=500, rvar=.12); PIN = mat("pin", (.6, .6, .62), .25, 1.)
INK = {"w": mat("ink_w", (.86, .84, .78), .5, rvar=.08), "r": mat("ink_r", (.85, .06, .02), .5), "y": mat("ink_y", (.95, .55, .03), .5), "g": mat("ink_g", (.10, .72, .22), .5)}

def box(name, size, loc, m, bev=0., seg=3, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))) for v in bm.verts]
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect="EDGES")
    bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(p, "use_smooth", bool(bev)) for p in me.polygons]; o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot; col.objects.link(o); return o

# ---------------------------------------------------------------- letters, cut at the hinge
font = bpy.data.fonts.load(os.path.join(HERE, "BarlowCondensed-SemiBold.ttf")); CW, CH, PX, PZ, GAP = .070, .112, .0765, .137, .0022; cache = {}
def half(ch, top, ink):
    k = (ch, top, ink)
    if k in cache: return cache[k]
    c = bpy.data.curves.new("t", "FONT"); c.font = font; c.body = ch; c.size = .125; c.align_x = "CENTER"; c.extrude = .00025; o = bpy.data.objects.new("t", c); col.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me); cap = .0875
    for v in bm.verts: v.co = Vector((v.co.x, -v.co.z, v.co.y - cap / 2))      # stand it up, centred on the hinge
    s = 1 if top else -1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, s * GAP / 2), plane_no=(0, 0, s), clear_inner=True); bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(INK[ink]); cache[k] = me; return me
def put(me, parent, loc=(0, 0, 0), rot=(0, 0, 0)): o = bpy.data.objects.new("i", me); o.parent = parent; o.location = loc; o.rotation_euler = rot; col.objects.link(o); return o
def flapmesh(top):
    o = box("fl", (CW, .0016, CH / 2 - GAP / 2), (0, 0, 0), FLAP, .0007, 2); me = o.data; bpy.data.objects.remove(o); s = 1 if top else -1
    for v in me.vertices: v.co.z += s * (CH / 4 + GAP / 4)
    return me
FT, FB = flapmesh(True), flapmesh(False)
def cell(x, z, ch, ink="w", nxt=None, ang=0.):
    e = bpy.data.objects.new("cell", None); e.location = (x, 0, z); col.objects.link(e); j = lambda k: math.radians(random.gauss(0, k))
    showtop = nxt if nxt else ch
    a1 = put(FT, e, rot=(j(.5) + .012, 0, 0)); a2 = put(FB, e, rot=(j(.7) - .014, 0, 0))
    if showtop != " ": put(half(showtop, True, ink), a1, (0, -.0010, 0))
    if ch != " ": put(half(ch, False, ink), a2, (0, -.0010, 0))
    for k in range(3): put(FT, e, (0, .0022 * (k + 1), 0), (.012, 0, 0)); put(FB, e, (0, .0022 * (k + 1), 0), (-.014, 0, 0))      # the stack behind
    if ang:      # a flap caught in the air: the old top half falls towards us
        f = put(FT, e, (0, -.002, 0), (ang, 0, 0))
        if ch != " " and ang < 1.5: put(half(ch, True, ink), f, (0, -.0010, 0))
    for s in (-1, 1): p = put(PINM, e, (s * (CW / 2 + .0012), -.0012, 0))
o = box("pin", (.0022, .006, .010), (0, 0, 0), PIN, .0006, 2); PINM = o.data; bpy.data.objects.remove(o)

ROWS = [("HI GUYS", "w", 0), ("CANCELLED", "r", 1), ("SO TODAY", "w", 0), ("CANCELLED", "r", 1), ("WAIT FOR IT", "w", 0), ("DELAYED", "y", 1), ("3 MISTAKES I", "w", 0), ("MADE EARLY", "w", 0), ("BOARDING", "g", 1), (None, "w", 0), ("", "w", 0)]
NC = 13; NR = len(ROWS); X0 = -(NC - 1) / 2 * PX; Z0 = (NR - 1) / 2 * PZ
for r, (tx, ink, right) in enumerate(ROWS):
    z = Z0 - r * PZ
    if tx is None:
        tgt = "STOP WATCHING"
        for c in range(NC): cell(X0 + c * PX, z, random.choice("ABCDEFGHKLMNPRSTUWXY247"), "w", tgt[c] if tgt[c] != " " else "E", random.choice([.35, .8, 1.2, 1.7, 2.3, 0]))
    else:
        t = (tx.rjust(NC) if right else tx.ljust(NC))
        for c in range(NC): cell(X0 + c * PX, z, t[c], ink)
# housing: one plate behind, bars between the rows, a deep frame and the header sign
BW, BH = NC * PX + .012, NR * PZ + .004; box("back", (BW, .01, BH), (0, .03, 0), SLOT)
for r in range(NR + 1): box("bar", (BW, .030, PZ - CH - .003), (0, -.002, Z0 + PZ / 2 - r * PZ), HOUSE, .003)
for s in (-1, 1): box("side", (.075, .13, BH + .34), (s * (BW / 2 + .0375), .02, .105), HOUSE, .008)
box("foot", (BW + .15, .13, .07), (0, .02, -BH / 2 - .035), HOUSE, .008); box("sign", (BW, .06, .235), (0, .01, BH / 2 + .118), mat("sign", (.92, .56, .02), .3, emit=.18), .006); box("lid", (BW + .15, .16, .05), (0, .01, BH / 2 + .262), HOUSE, .008)
for tx, x, al, sz in (("HOOKS", -BW / 2 + .045, "LEFT", .175), ("STATUS", BW / 2 - .045, "RIGHT", .175)):
    c = bpy.data.curves.new("h", "FONT"); c.font = font; c.body = tx; c.size = sz; c.align_x = al; c.extrude = .0006; o = bpy.data.objects.new("h", c); o.location = (x, -.0212, BH / 2 + .118 - sz * .35); o.rotation_euler = (math.pi / 2, 0, 0); o.data.materials.append(mat("hk" + tx, (.01, .01, .01), .45)); col.objects.link(o)
for s in (-1, 1):
    for z in (-.55, 0, .55):
        o = box("bolt", (.018, .006, .018), (s * (BW / 2 + .0375), -.047, z), PIN, .0025)
for s in (-1, 1): box("rod", (.022, .022, 2.2), (s * .36, .03, BH / 2 + 1.38), HOUSE, .004)

# ---------------------------------------------------------------- the hall: dark, out of focus
box("wall", (30, .1, 14), (0, 16, 2), mat("wall", (.035, .042, .055), .5)); box("ceil", (30, 34, .1), (0, 8, 4.6), mat("ceil", (.05, .052, .058), .55)); box("floor", (30, 34, .1), (0, 8, -3.0), mat("floor", (.05, .052, .058), .10, rvar=.05))
L1, L2 = mat("tube", (1., .93, .82), emit=16), mat("shop", (1., .62, .30), emit=7); L3 = mat("cool", (.45, .68, 1.), emit=8)
for i in range(7):
    for s in (-1, 1): box("tube", (.10, 1.5, .03), (s * 2.2, 2 + i * 2.2, 4.4), L1)
for i in range(70): x = random.uniform(-5, 9); box("shop", (random.uniform(.08, .35), .05, random.uniform(.08, .3)), (x, random.uniform(9, 15.5), random.uniform(-1.6, 4.0)), random.choice([L2, L2, L3, L1]))

def area(loc, look, w, size, size_y, c): d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size = size; d.size_y = size_y; d.energy = w; d.color = c; o = bpy.data.objects.new("a", d); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); col.objects.link(o)
area((-1.5, -1.9, 2.6), (0, 0, .1), 95, 1.6, .5, (1., .95, .87)); area((2.4, -1.2, .4), (.2, 0, -.2), 14, .4, 1.8, (.62, .78, 1.)); area((0, -.30, BH / 2 + .42), (0, .02, -.2), 5, 1.0, .05, (1., .93, .82))
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; nt = w.node_tree; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", "interior.exr")); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .12

cd = bpy.data.cameras.new("C"); cd.lens = 58; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cam = bpy.data.objects.new("C", cd); col.objects.link(cam); sc.camera = cam
loc, look = Vector((-1.05, -3.75, -.66)), Vector((.05, 0, .20)); cam.location = loc; cam.rotation_euler = (look - loc).to_track_quat("-Z", "Y").to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((-.1, 0, .1)) - loc).length; cd.dof.aperture_fstop = 1.2; cd.dof.aperture_blades = 7

# ---------------------------------------------------------------- render
R = sc.render; R.engine = "CYCLES"; R.resolution_x, R.resolution_y = a.w, a.h; R.image_settings.file_format = "PNG"; R.filepath = os.path.abspath(a.out); C = sc.cycles; C.samples = a.samples; C.use_adaptive_sampling = True; C.adaptive_threshold = .02; C.use_denoising = True; C.max_bounces = 6; C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 6
P = bpy.context.preferences.addons["cycles"].preferences; C.device = "CPU"; C.denoiser = "OPENIMAGEDENOISE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.use_nodes = True; nt = sc.node_tree; rl = nt.nodes["Render Layers"]; g = nt.nodes.new("CompositorNodeGlare"); g.glare_type = "BLOOM"
for k, v in (("Threshold", 1.2), ("Strength", .22), ("Size", .5)):
    if k in g.inputs: g.inputs[k].default_value = v
nt.links.new(rl.outputs["Image"], g.inputs["Image"]); nt.links.new(g.outputs["Image"], nt.nodes["Composite"].inputs["Image"])
t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDER_SECONDS", round(time.time() - t0, 1))
