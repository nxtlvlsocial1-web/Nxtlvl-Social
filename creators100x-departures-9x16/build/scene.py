"""DEPARTURES reel (Creators 100X, keyword HOOKS): the photoreal 3D picture, Blender Cycles. Hooks are flights on a split-flap board.
  blender -b --factory-startup -P build/scene.py -- --out frames --device OPTIX [--frames 1-930] [--step 1] [--scale 1] [--samples 128]
Every frame is a pure function of its time, frames that already exist are skipped, so a stopped render carries on where it was.
Everything is modelled here. Font: Barlow Condensed (SIL OFL). World light: Blender's bundled interior.exr."""
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Vector, Matrix

ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--frames", default="1-930"); ap.add_argument("--step", type=int, default=1); ap.add_argument("--scale", type=float, default=1.); ap.add_argument("--samples", type=int, default=128); ap.add_argument("--thr", type=float, default=.012); ap.add_argument("--device", default="CPU"); ap.add_argument("--fast", action="store_true"); ap.add_argument("--cover", action="store_true"); ap.add_argument("--check", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:]); P0 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); random.seed(4); FPS, DUR = 30, 31.0
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
clamp = lambda x, a=0., b=1.: min(b, max(a, x)); lerp = lambda a, b, t: a + (b - a) * t; pr = lambda t, a, d: clamp((t - a) / d); io = lambda x: x * x * (3 - 2 * x); out3 = lambda x: 1 - (1 - x) ** 3

# ================================================================ materials
def mat(name, base, rough=.4, metal=0., emit=0., bump=0., scale=60., rvar=0., coat=0., dist=.0006, trans=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08; b.inputs["Transmission Weight"].default_value = trans
    if emit: b.inputs["Emission Color"].default_value = (*base, 1); b.inputs["Emission Strength"].default_value = emit
    if bump or rvar:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        if bump: n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8; nt.links.new(geo.outputs["Position"], n.inputs["Vector"]); bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = dist; nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        if rvar:      # smudges: roughness drifts across the surface
            n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 9; n2.inputs["Detail"].default_value = 6; n2.inputs["Distortion"].default_value = 1.2; nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = .35; mr.inputs["From Max"].default_value = .7; mr.inputs["To Min"].default_value = max(.02, rough - rvar); mr.inputs["To Max"].default_value = rough + rvar; nt.links.new(n2.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    return m
# flaps move, so their smudges must not swim: plain material, the texture lives on the still parts
FLAP = mat("flap", (.013, .013, .015), .40); SLOT = mat("slot", (.004, .004, .005), .7); HOUSE = mat("house", (.05, .053, .058), .36, .85, bump=.25, scale=500, rvar=.12); PIN = mat("pin", (.6, .6, .62), .25, 1.); RUB = mat("rubber", (.012, .012, .013), .55); STEEL = mat("steel", (.55, .56, .58), .28, 1., rvar=.08)
INK = {"w": mat("ink_w", (.92, .90, .84), .5), "r": mat("ink_r", (.90, .055, .02), .5), "y": mat("ink_y", (.98, .56, .03), .5), "g": mat("ink_g", (.09, .78, .24), .5)}
RGB = {"r": (1., .045, .015), "y": (1., .45, .02), "g": (.04, 1., .22)}

def newmesh(name, bm, m, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); [setattr(p, "use_smooth", smooth) for p in me.polygons]; return me
def boxmesh(name, size, m, bev=0., seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, profile=.5, affect="EDGES")
    return newmesh(name, bm, m, bool(bev))
def ringmesh(name, w, d, h, rad, m, n=10):      # rounded-rectangle band that follows the case's own corners
    bm = bmesh.new(); pts = []
    for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1): q = math.radians(a0 + 90 * k / n); pts.append((cx * (w / 2 - rad) + rad * math.cos(q), cz * (h / 2 - rad) + rad * math.sin(q)))
    A = [bm.verts.new((x, -d / 2, z)) for x, z in pts]; Bv = [bm.verts.new((x, d / 2, z)) for x, z in pts]; N = len(pts); bm.faces.new(A); bm.faces.new(Bv[::-1])
    for k in range(N): bm.faces.new((A[k], Bv[k], Bv[(k + 1) % N], A[(k + 1) % N]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return newmesh(name, bm, m, False)
def put(me, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), grp=None):
    o = bpy.data.objects.new("i", me); o.parent = parent; o.location = loc; o.rotation_euler = rot; col.objects.link(o)
    if grp is not None: grp.append(o)
    return o
box = lambda name, size, loc, m, bev=0., seg=3, rot=(0, 0, 0), parent=None, grp=None: put(boxmesh(name, size, m, bev, seg), parent, loc, rot, grp)
def cyl(r, d, m, loc, rot=(0, 0, 0), seg=40, r2=None, parent=None, grp=None, bev=0.):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=d)
    if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1], offset=bev, segments=3, profile=.5, affect="EDGES")
    me = newmesh("cyl", bm, m, True); [setattr(p, "use_smooth", len(p.vertices) < 8) for p in me.polygons]; return put(me, parent, loc, rot, grp)
font = bpy.data.fonts.load(os.path.join(P0, "assets/fonts/BarlowCondensed-SemiBold.ttf"))
def textmesh(tx, size, m, align="LEFT", ext=.0003, spacing=1.):
    c = bpy.data.curves.new("t", "FONT"); c.font = font; c.body = tx; c.size = size; c.align_x = align; c.extrude = ext; c.space_character = spacing; o = bpy.data.objects.new("t", c); col.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    for v in me.vertices: v.co = Vector((v.co.x, -v.co.z, v.co.y))
    me.materials.clear(); me.materials.append(m); return me

# ================================================================ the board: letters cut at the hinge, flaps that really fall
CW, CH, PX, PZ, GAP, NC, NR = .070, .112, .0765, .137, .0022, 13, 11; X0 = -(NC - 1) / 2 * PX; Z0 = (NR - 1) / 2 * PZ; rowz = lambda r: Z0 - r * PZ
EMPTY = bpy.data.meshes.new("empty"); cache = {}
def half(ch, top, ink):
    if ch == " ": return EMPTY
    k = (ch, top, ink)
    if k in cache: return cache[k]
    me = textmesh(ch, .125, INK[ink], "CENTER", .00025); bm = bmesh.new(); bm.from_mesh(me)
    for v in bm.verts: v.co.z -= .0875 / 2
    s = 1 if top else -1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, s * GAP / 2), plane_no=(0, 0, s), clear_inner=True); bm.to_mesh(me); bm.free(); cache[k] = me; return me
def flapmesh(s):
    me = boxmesh("fl", (CW, .0014, CH / 2 - GAP / 2), FLAP, .0006, 2)
    for v in me.vertices: v.co.z += s * (CH / 4 + GAP / 4)
    return me
FT, FB, PINM = flapmesh(1), flapmesh(-1), boxmesh("pin", (.0022, .006, .010), PIN, .0006, 2); BOARD = []
class Cell:
    def __init__(s, r, c):
        s.r, s.c, s.key = r, c, None; e = bpy.data.objects.new("cell", None); e.location = (X0 + c * PX, 0, rowz(r)); col.objects.link(e); j = lambda k: math.radians(random.gauss(0, k))
        s.t = put(FT, e, rot=(j(.5) + .012, 0, 0)); s.b = put(FB, e, rot=(j(.7) - .014, 0, 0)); s.tl = put(EMPTY, s.t, (0, -.0009, 0)); s.bl = put(EMPTY, s.b, (0, -.0009, 0))
        for k in range(3): put(FT, e, (0, .0022 * (k + 1), 0), (.012, 0, 0)); put(FB, e, (0, .0022 * (k + 1), 0), (-.014, 0, 0))
        s.m = put(FT, e, (0, -.0021, 0)); s.mf = put(EMPTY, s.m, (0, -.0009, 0)); s.mb = put(EMPTY, s.m, (0, .0009, 0), (math.pi, 0, 0))
        for q in (-1, 1): put(PINM, e, (q * (CW / 2 + .0012), -.0012, 0))
        for k in (-1, 1): s.m.keyframe_insert("rotation_euler", index=0, frame=k)
        s.fc = s.m.animation_data.action.fcurves[0]; [setattr(p, "interpolation", "LINEAR") for p in s.fc.keyframe_points]; s.base = (" ", "w"); s.ev = []; s.fl = []
    def bake(s):
        cur, tp = s.base, -9
        for tl, ch, ink, n in sorted(s.ev):
            if (ch, ink) == cur and n == 0: continue
            if n < 0: s.fl.append((tl, cur, (ch, ink), 0.)); cur = (ch, ink); tp = tl; continue
            n = max(1, min(n, int((tl - tp) / FD))); rnd = random.Random(s.r * 97 + s.c * 13 + int(tl * 100)); seq = [(rnd.choice("ABCDEFGHJKLMNPRSTUVWXYZ0123456789"), rnd.choice("wwwwy")) for _ in range(n - 1)] + [(ch, ink)]
            for k, to in enumerate(seq): s.fl.append((tl - (n - k) * FD, cur, to, FD)); cur = to
            tp = tl
    def at(s, t, f):
        act = None; cur = s.base
        for ts, a0, b0, du in s.fl:
            if ts > t: break
            cur = b0; act = (ts, a0, b0) if t < ts + du else None
        if act: ts, a0, b0 = act; top, bot, front, back = b0, a0, a0, b0
        else: top = bot = cur; front = back = (" ", "w")
        key = (top, bot, front, back, bool(act))
        if key != s.key:
            s.key = key; s.tl.data = half(top[0], True, top[1]); s.bl.data = half(bot[0], False, bot[1]); s.mf.data = half(front[0], True, front[1]); s.mb.data = half(back[0], False, back[1])
            for o in (s.m, s.mf, s.mb): o.hide_render = not act
        if act:
            for k, d in enumerate((-.3, .3)): q = clamp((t + d / FPS - ts) / FD); s.fc.keyframe_points[k].co = (f + d, math.pi * q ** 1.45)
            s.fc.update()
FD = .078; CELLS = [[Cell(r, c) for c in range(NC)] for r in range(NR)]; LAMPEV = {r: [] for r in range(NR)}
def line(r, tx, ink="w", t=None, right=False, n=6, center=False, lag=.016):
    s = tx.center(NC) if center else tx.rjust(NC) if right else tx.ljust(NC); assert len(s) == NC, tx
    for c in range(NC):
        if t is None: CELLS[r][c].base = (s[c], ink if s[c] != " " else "w")
        else: CELLS[r][c].ev.append((t + c * lag, s[c], ink if s[c] != " " else "w", (n + (c * 7 + r * 3) % 3) if n > 0 and not (center and s[c] == " " and t > 26) else n if n < 0 else 0))
    LAMPEV[r].append((-1 if t is None else t + .10, ink if (right and tx) else None))
def yl(r, tx, t, n=5):      # number in yellow, the words in white
    line(r, tx, "w", t, n=n); x = CELLS[r][0].ev.pop(); CELLS[r][0].ev.append((x[0], x[1], "y", x[3]))

# the whole show, timed to the words (plan/heard.json)
line(0, "YOUR HOOK"); line(1, "ON TIME", "g", right=True); line(2, "SO TODAY"); line(3, "ON TIME", "g", right=True); line(4, "WAIT FOR IT"); line(5, "ON TIME", "g", right=True)
line(1, "CANCELLED", "r", .92, True, 9); line(0, "HI GUYS", "w", 2.02, n=3); line(1, "ON TIME", "g", 1.96, True, 2); line(1, "CANCELLED", "r", 2.84, True, 7); line(3, "CANCELLED", "r", 4.42, True, 8); line(5, "DELAYED", "y", 6.0, True, 8)
for r in range(NR): line(r, "", "w", 8.72 + r * .03, n=5 if r < 6 else 3)
line(4, "START WITH", "w", 9.10, n=3, center=True); line(5, "THE POINT", "y", 9.34, n=4, center=True)
for r in range(NR): line(r, "", "w", 9.98, n=-1, lag=0)
for i, r in enumerate((0, 4, 8)): yl(r, str(i + 1), 10.32 + i * .1, 4); line(r + 2, "BOARDING", "g", 10.72 + i * .17, True, 5)
[line(r, "", "w", 11.98, n=-1, lag=0) for r in (2, 6, 10)]; yl(0, "1 THE MISTAKE", 12.84); line(0, "3 MISTAKES I", "w", 13.92, n=5); line(1, "MADE EARLY", "w", 14.42, n=6); line(2, "BOARDING", "g", 14.82, True, 4)
yl(4, "2 THE VIEWER", 16.28); line(4, "IF YOU FILM", "w", 17.28, n=5); line(5, "ALONE DO THIS", "w", 18.02, n=6); line(6, "BOARDING", "g", 18.42, True, 4)
yl(8, "3 THE RESULT", 19.92); line(8, "THIS TOOK ME", "w", 21.16, n=5); line(9, "10 MINUTES", "w", 21.62, n=6); line(10, "BOARDING", "g", 22.02, True, 4)
for r in (0, 1, 2, 3, 7, 8, 9, 10): line(r, "", "w", 22.72 + (r % 4) * .02, n=2, lag=.006)
line(4, "YOUR FIRST", "w", 23.02, n=4); line(5, "LINE", "w", 23.36, n=7); line(6, "ON TIME", "g", 23.10, True, 4)
line(4, "ANY VIDEO", "y", 24.66, n=6); line(5, "", "w", 24.62, n=5); line(6, "CANCELLED", "r", 25.12, True, 7); line(4, "YOUR NEW", "w", 25.82, n=7); line(5, "FIRST LINE", "w", 25.96, n=11); line(6, "BOARDING", "g", 26.12, True, 6)
for r in range(NR): line(r, "", "w", 26.40, n=-1, lag=0)
line(4, "COMMENT", "w", 26.74, n=4, center=True); line(5, "HOOKS", "y", 27.18, n=8, center=True)
if a.cover:
    for R_ in CELLS:
        for c in R_: c.ev, c.base = [], (" ", "w")
    for r, tx, k in ((1, "YOUR HOOK", "w"), (2, "CANCELLED", "r"), (4, "TRY THESE 3", "g")): line(r, tx, k, center=True)
    LAMPEV = {r: [(-9, {2: "r", 4: "g"}.get(r))] for r in range(NR)}
[c.bake() for R_ in CELLS for c in R_]

BW, BH = NC * PX + .012, NR * PZ + .004; box("back", (BW, .01, BH), (0, .03, 0), SLOT)
for r in range(NR + 1): box("bar", (BW, .030, PZ - CH - .003), (0, -.002, Z0 + PZ / 2 - r * PZ), HOUSE, .003)
for s in (-1, 1): box("side", (.075, .13, BH + .34), (s * (BW / 2 + .0375), .02, .105), HOUSE, .008)
box("foot", (BW + .15, .13, .07), (0, .02, -BH / 2 - .035), HOUSE, .008); box("sign", (BW, .06, .235), (0, .01, BH / 2 + .118), mat("sign", (.86, .40, .006), .55, emit=.05), .006); box("lid", (BW + .15, .16, .05), (0, .01, BH / 2 + .262), HOUSE, .008); box("rear", (BW + .1, .14, BH + .3), (0, .11, .1), HOUSE, .01)
SIGNINK = mat("signink", (.004, .004, .004), .95); SIGNINK.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .1
for tx, x, al in (("HOOKS", -BW / 2 + .045, "LEFT"), ("STATUS", BW / 2 - .045, "RIGHT")): put(textmesh(tx, .175, SIGNINK, al, .0006), None, (x, -.0212, BH / 2 + .118 - .061))
for s in (-1, 1): box("rod", (.022, .022, 2.2), (s * .36, .03, BH / 2 + 1.38), HOUSE, .004)
for z in (-.62, .72):
    for s in (-1, 1): cyl(.0085, .006, PIN, (s * (BW / 2 + .0375), -.047, z), (math.pi / 2, 0, 0), 24, bev=.0015)
LAMP = {}
for r in range(1, NR):      # a status lamp at the end of every row, dead glass until it has something to say
    m = mat(f"lamp{r}", (.03, .03, .035), .12, emit=.0001, coat=1.); cyl(.0165, .010, PIN, (BW / 2 + .0375, -.048, rowz(r)), (math.pi / 2, 0, 0), 32, bev=.002); cyl(.0125, .016, m, (BW / 2 + .0375, -.052, rowz(r)), (math.pi / 2, 0, 0), 32, bev=.005); LAMP[r] = m.node_tree.nodes["Principled BSDF"]
def lamps(t):
    for r, b in LAMP.items():
        cur = (-9, None)
        for e in sorted(LAMPEV[r], key=lambda e: e[0]):
            if e[0] <= t: cur = e
        k = cur[1]; age = t - cur[0]; on = 0 if k in (None, "w") else (1 if (age * 5) % 1 < .55 or age > 1.2 and k != "y" else .06); c = RGB.get(k, (0, 0, 0)); b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 14 * on; b.inputs["Base Color"].default_value = (*[lerp(.03, x * .5, on) for x in c], 1)

# ================================================================ the hall: real, but out of focus
FZ = -3.0; box("wall", (34, .1, 14), (0, 17, 2), mat("wall", (.040, .050, .068), .5)); box("ceil", (34, 40, .1), (0, 6, 4.6), mat("ceil", (.055, .057, .064), .55)); floor = box("floor", (34, 40, .1), (0, 6, FZ - .05), mat("floor", (.07, .073, .080), .13, bump=.05, scale=30, rvar=.05))
L1, L2, L3 = mat("tube", (1., .93, .82), emit=16), mat("shop", (1., .60, .28), emit=26), mat("cool", (.42, .66, 1.), emit=26); L4 = mat("day", (1., .90, .76), emit=30)
for i in range(8):
    for s in (-1, 1): box("tube", (.10, 1.5, .03), (s * 2.2, 1.4 + i * 2.2, 4.4), L1)
# dusk through the terminal windows: one sky gradient, real mullions; ceiling downlights in rows
SKY = bpy.data.materials.new("sky"); SKY.use_nodes = True; nt = SKY.node_tree; nt.nodes.clear(); geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -2.6; mr.inputs["From Max"].default_value = 3.6; ramp = nt.nodes.new("ShaderNodeValToRGB"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = .85; mo = nt.nodes.new("ShaderNodeOutputMaterial")
for (pos, c) in ((0, (.012, .014, .022)), (.10, (.03, .03, .04)), (.13, (1., .40, .13)), (.24, (.85, .30, .20)), (.45, (.20, .16, .32)), (1, (.018, .045, .15))):
    e_ = ramp.color_ramp.elements[0] if pos == 0 else ramp.color_ramp.elements[-1] if pos == 1 else ramp.color_ramp.elements.new(pos); e_.color = (*c, 1)
nt.links.new(geo.outputs["Position"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], mo.inputs["Surface"])
box("sky", (30, .02, 6.2), (0, 16.7, .5), SKY)
for i in range(17): box("mull", (.13, .30, 6.4), (-14 + i * 1.75, 16.5, .5), HOUSE)
for z in (-1.2, 1.9): box("mullh", (30, .24, .12), (0, 16.5, z), HOUSE)
DOWN = []
for i in range(7):
    for k in range(4): cyl(.085, .02, L1 if (i + k) % 3 else L2, (-6 + i * 2, 8.6 + k * 2.1, 4.52), seg=20, grp=DOWN)
PAD = mat("pad", (.018, .020, .026), .38)
for k, y in enumerate((3.6, 6.4)):      # beam seating
    box("beam", (6.2, .06, .06), (0, y, FZ + .36), STEEL, .008)
    for i in range(9):
        x = -2.6 + i * .65; box("seat", (.56, .50, .06), (x, y - .05, FZ + .43), PAD, .025, rot=(.06, 0, 0)); box("seatb", (.56, .06, .52), (x, y + .24, FZ + .72), PAD, .025, rot=(-.2, 0, 0)); 
        if i % 3 == 0: box("arm", (.04, .42, .03), (x - .325, y - .02, FZ + .62), STEEL, .008); box("leg", (.05, .5, .04), (x, y, FZ + .02), STEEL, .008); box("post", (.05, .05, .34), (x, y, FZ + .19), STEEL, .006)
for x in (-4.6, 4.6): cyl(.32, 7.6, mat("col", (.32, .33, .35), .35, rvar=.06), (x, 7.5, .8), seg=64)

def area(loc, look, w, sx, sy, c, grp=None):
    d = bpy.data.lights.new("a", "AREA"); d.shape = "RECTANGLE"; d.size = sx; d.size_y = sy; d.energy = w; d.color = c; o = bpy.data.objects.new("a", d); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); col.objects.link(o)
    if grp is not None: grp.append(o)
area((-1.5, -1.9, 2.6), (0, 0, .1), 135, 1.6, .5, (1., .95, .87)); area((2.4, -1.2, .4), (.2, 0, -.2), 20, .4, 1.8, (.55, .74, 1.)); area((0, -.30, BH / 2 + .42), (0, .02, -.2), 5, 1.0, .05, (1., .93, .82)); area((-1.2, -2.4, -1.9), (0, 0, -.5), 16, 1.2, .4, (1., .80, .60))

# ---------------------------------------------------------------- the suitcase that waits
CASE = []; root = bpy.data.objects.new("case", None); root.location = (.03, -3.3, FZ); root.rotation_euler = (0, 0, .50); col.objects.link(root); POLY = mat("poly", (.93, .47, .012), .24, coat=.6, bump=.10, scale=260, dist=.0012, rvar=.05)
kw = dict(parent=root, grp=CASE); W_, D_, H_, zb = .40, .25, .56, .07
box("shell", (W_, D_, H_), (0, 0, zb + H_ / 2), POLY, .052, 8, **kw)
for s in (-1, 1):
    for i in range(7): box("rib", (.026, .012, H_ - .13), (-.138 + i * .046, s * (D_ / 2 + .001), zb + H_ / 2), POLY, .0058, 4, **kw)
put(ringmesh("zip", W_ + .003, .016, H_ + .003, .0535, RUB), root, (0, 0, zb + H_ / 2), grp=CASE); put(ringmesh("zip2", W_ + .0046, .004, H_ + .0046, .0543, PIN), root, (0, 0, zb + H_ / 2), grp=CASE)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * (W_ / 2 - .055), sy * (D_ / 2 - .045); box("fork", (.034, .040, .034), (x, y, .062), RUB, .008, **kw)
        for q in (-1, 1): cyl(.026, .012, RUB, (x + q * .010, y, .0265), (0, math.pi / 2, .3 * sx), 36, bev=.003, **kw); cyl(.010, .0128, PIN, (x + q * .010, y, .0265), (0, math.pi / 2, .3 * sx), 24, **kw)
for sx in (-1, 1): cyl(.0085, .44, STEEL, (sx * .085, D_ / 2 - .055, zb + H_ + .20), seg=24, **kw); box("cup", (.034, .030, .016), (sx * .085, D_ / 2 - .055, zb + H_ + .004), RUB, .005, **kw)
box("grip", (.215, .034, .030), (0, D_ / 2 - .055, zb + H_ + .425), RUB, .013, 5, **kw); box("top", (.15, .026, .012), (0, -.02, zb + H_ + .026), RUB, .005, **kw); [box("tp", (.018, .026, .03), (s * .066, -.02, zb + H_ + .012), RUB, .005, **kw) for s in (-1, 1)]
box("side", (.012, .15, .026), (-W_ / 2 - .022, 0, zb + H_ * .55), RUB, .005, rot=(math.pi / 2, 0, 0), **kw)
box("lock", (.016, .044, .10), (-W_ / 2 - .002, 0, zb + H_ * .80), RUB, .006, **kw); box("lock2", (.004, .026, .020), (-W_ / 2 - .011, 0, zb + H_ * .80 + .02), PIN, .001, **kw)
TAGP = mat("tagp", (.94, .93, .90), .55); tag = bpy.data.objects.new("tag", None); tag.parent = root; tag.location = (.052, -.040, zb + H_ + .022); tag.rotation_euler = (-.10, .10, 0); TAG = tag; col.objects.link(tag)
box("strap", (.018, .0012, .12), (0, -.092, -.045), TAGP, 0, parent=tag, grp=CASE); box("tagc", (.062, .0014, .150), (0, -.095, -.165), TAGP, .0006, 2, parent=tag, grp=CASE); put(textmesh("WAIT", .040, SIGNINK, "CENTER", .0002), tag, (0, -.0965, -.135), grp=CASE)
for i in range(20): box("bc", (random.uniform(.0008, .0022), .0004, .045), (-.024 + i * .0025, -.0960, -.195), SIGNINK, 0, parent=tag, grp=CASE)
area((-1.7, -4.9, -1.2), (0, -3.3, -2.6), 34, .9, .5, (1., .93, .82), CASE); area((1.7, -2.4, -1.6), (0, -3.3, -2.5), 30, .3, 1.2, (.55, .74, 1.), CASE); area((.2, -2.2, -1.5), (0, -3.3, -2.5), 12, .8, .3, (1., .75, .5), CASE)

# ---------------------------------------------------------------- the printer that hands over the list
KIOSK = []; kr = bpy.data.objects.new("kiosk", None); kr.location = (0, -5.2, -1.35); col.objects.link(kr); kw = dict(parent=kr, grp=KIOSK); BRUSH = mat("brush", (.36, .37, .39), .30, 1., bump=.12, scale=700, rvar=.10); DK = mat("dk", (.02, .021, .024), .30, coat=.4)
box("body1", (.46, .150, .40), (0, -.080, -.200), BRUSH, .010, 4, **kw); box("body2", (.46, .150, .40), (0, .0745, -.200), BRUSH, .010, 4, **kw); box("lipf", (.150, .016, .014), (0, -.0125, .003), DK, .005, 4, **kw); box("lipb", (.150, .016, .014), (0, .0085, .003), DK, .005, 4, **kw); [box("lipe", (.014, .036, .014), (s * .074, -.002, .003), DK, .005, 4, **kw) for s in (-1, 1)]
LED = mat("led", (.04, 1., .22), .3, emit=6); LEDB = LED.node_tree.nodes["Principled BSDF"]; box("led", (.128, .0035, .0035), (0, -.0228, .0065), LED, .0012, 2, **kw)
PAPER = mat("paper", (.95, .94, .90), .62, bump=.06, scale=900); INKP = mat("inkp", (.012, .012, .016), .5); YP = mat("yp", (.95, .50, .01), .5); PW, PL = .122, .232; card = bpy.data.objects.new("card", None); card.parent = kr; col.objects.link(card); ck = dict(parent=card, grp=KIOSK)
box("paper", (PW, .00045, PL), (0, 0, -PL / 2), PAPER, 0, **ck); box("band", (PW, .0002, .034), (0, -.00030, -.017), YP, 0, **ck)
def ptxt(tx, size, x, z, m=INKP, al="LEFT", sp=1.): put(textmesh(tx, size, m, al, .00004, sp), card, (x, -.00045, z), grp=KIOSK)
ptxt("BOARDING PASS", .0215, -.052, -.0245, INKP, "LEFT", 1.02); ptxt("HOOK", .066, -.053, -.088); ptxt("LIST", .066, -.053, -.140)
ptxt("FROM", .0100, -.052, -.1555); ptxt("FIRST LINE", .0165, -.052, -.1695); ptxt("TO", .0100, .0045, -.1555); ptxt("YOUR DMS", .0165, .0045, -.1695)
x = -.052; rb = random.Random(8)
while x < .050: w_ = rb.choice((.0008, .0014, .0022)); box("bar", (w_, .0001, .034), (x + w_ / 2, -.00030, -.198), INKP, 0, **ck); x += w_ + rb.choice((.0009, .0015))
area((-1.0, -6.3, -.35), (0, -5.2, -1.25), 27, .6, .4, (1., .95, .88), KIOSK); area((.9, -4.7, -.9), (0, -5.2, -1.25), 10, .25, .8, (.55, .74, 1.), KIOSK); area((.0, -4.4, -.7), (0, -5.2, -1.2), 5, .5, .2, (1., .72, .45), KIOSK)
def printer(t, f):
    z = 0.
    for k in range(9): z += out3(pr(t, 27.72 + k * .155, .125)) / 9      # paper comes out in motor steps
    card.location = (0, -.002, .004 + .222 * z); card.rotation_euler = (-.05 * z + .004 * math.sin(t * 5) * (1 - pr(t, 29.4, .6)), 0, .0); LEDB.inputs["Emission Strength"].default_value = 7 if (t * 6) % 1 < .5 and t < 29.2 or t >= 29.2 else .6

w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; nt = w.node_tree; env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", "interior.exr")); nt.links.new(env.outputs[0], nt.nodes["Background"].inputs[0]); nt.nodes["Background"].inputs[1].default_value = .14

# ================================================================ camera: every shot frames a point P with a visible width, from an angle
LENS = 50; cd = bpy.data.cameras.new("C"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = LENS; cam = bpy.data.objects.new("C", cd); col.objects.link(cam); sc.camera = cam; cd.dof.use_dof = True; cd.dof.aperture_blades = 9; cd.clip_start = .02
B = lambda x, r: (x, 0., rowz(r)); mix = lambda u, v, e: tuple(lerp(p, q, e) for p, q in zip(u, v))
def key(t, ks):      # ks: [(time, (P, width, yaw, pitch, roll))], eased between
    if t <= ks[0][0]: return ks[0][1]
    for (t0, k0), (t1, k1) in zip(ks, ks[1:]):
        if t < t1: e = io((t - t0) / (t1 - t0)); return (mix(k0[0], k1[0], e),) + tuple(lerp(p, q, e) for p, q in zip(k0[1:], k1[1:]))
    return ks[-1][1]
SHOTS = [      # start, f-stop, keys (yaw + = from the right, pitch + = from above)
 (0.00, 1.6, [(0, (B(.02, 2.1), 1.30, -16, -13, -1.5)), (.72, (B(.02, 2.0), 1.25, -13, -11, -1.0)), (1.06, (B(.0, 2.0), 1.19, -8, -8, 0)), (1.72, (B(.0, 2.0), 1.17, -5, -7, 0))]),
 (1.72, 1.2, [(1.72, (B(-.215, .3), .71, 26, -5, 2)), (2.48, (B(-.215, .3), .69, 22, -6, 1.5)), (2.86, (B(.02, 1.2), 1.18, 13, -9, 0)), (3.46, (B(.02, 1.2), 1.15, 10, -9, 0))]),
 (3.46, 1.2, [(3.46, (B(-.19, 2.3), .80, -31, -4, -2)), (4.04, (B(-.19, 2.3), .78, -28, -5, -1.5)), (4.44, (B(.02, 2.9), 1.20, -17, -8, 0)), (5.08, (B(.02, 2.9), 1.16, -13, -8, 0))]),
 (5.08, 1.4, [(5.08, (B(.0, 4.3), 1.24, 8, -30, 2)), (5.80, (B(.0, 4.4), 1.21, 6, -27, 1.5)), (6.10, (B(.01, 4.6), 1.17, 2, -20, 0)), (6.74, (B(.01, 4.6), 1.14, 0, -18, 0))]),
 (6.74, 1.8, [(6.74, ((.10, -3.3, FZ + .38), 1.30, 16, -5.5, 0)), (8.40, ((.04, -3.3, FZ + .36), 1.04, 4, -7.0, 0))]),
 (8.40, 2.0, [(8.40, (B(0, 5.0), 1.95, 20, -13, 0)), (9.98, (B(0, 4.7), 1.22, 7, -8, 0))]),
 (9.98, 2.0, [(9.98, (B(0, 6.4), 1.62, -26, -24, -2)), (11.98, (B(.02, 6.0), 1.78, -13, -9, 0))]),
 (11.98, 1.2, [(11.98, (B(-.36, .3), .46, 34, -6, 2)), (12.50, (B(-.34, .3), .48, 31, -7, 2)), (12.95, (B(.01, .7), 1.20, 18, -10, 1)), (13.70, (B(.01, .9), 1.18, 12, -10, 0)), (15.28, (B(.02, 1.1), 1.15, 3, -11, 0))]),
 (15.28, 1.2, [(15.28, (B(-.36, 4.3), .46, -34, -10, -2)), (15.86, (B(-.34, 4.3), .48, -30, -10, -2)), (16.34, (B(.01, 4.7), 1.20, -20, -11, -1)), (17.10, (B(.01, 4.9), 1.18, -13, -10, 0)), (18.84, (B(.02, 5.1), 1.15, -4, -8, 0))]),
 (18.84, 1.2, [(18.84, (B(-.36, 8.3), .46, 28, 8, 2)), (19.46, (B(-.34, 8.3), .48, 25, 8, 2)), (19.98, (B(.01, 8.7), 1.20, 17, 9, 1)), (20.90, (B(.01, 8.9), 1.18, 10, 6, 0)), (22.44, (B(.02, 9.1), 1.15, 3, 2, 0))]),
 (22.44, 1.6, [(22.44, (B(0, 5.0), 1.60, -24, -14, -1)), (23.90, (B(0, 4.2), 1.26, -12, -9, 0)), (25.45, (B(.02, 4.2), 1.17, 2, -7, 0)), (26.40, (B(.02, 4.2), 1.20, 8, -8, 0))]),
 (26.40, 1.2, [(26.40, (B(0, 4.5), .84, -19, -10, -1)), (26.98, (B(0, 4.5), .76, -14, -9, 0)), (27.30, (B(0, 4.9), .55, -8, -6, 0)), (27.66, (B(0, 4.9), .53, -7, -6, 0))]),
 (27.66, 2.2, [(27.66, ((0, -5.202, -1.262), .30, -17, -7, 0)), (29.30, ((0, -5.202, -1.235), .225, -7, -4, 0)), (31.0, ((0, -5.202, -1.232), .208, -3, -3, 0))]),
]
if a.cover: SHOTS = [(0, 2.0, [(0, (B(0, 3.0), 1.10, -10, -8, -1.0))])]
n1 = lambda x, s: math.sin(x * 1.7 + s) * .5 + math.sin(x * 2.9 + s * 2.3) * .3 + math.sin(x * 5.3 + s * 4.1) * .12
def campose(t, i):
    P, wv, yaw, pit, roll = key(t, SHOTS[i][2]); P = Vector(P); dist = wv * LENS / 20.25; yaw += .35 * n1(t, 1); pit += .28 * n1(t, 5); y, p = math.radians(yaw), math.radians(pit)
    d = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))); loc = P + d * dist; q = (P - loc).to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(roll + .25 * n1(t, 9)), 3, "Z").to_quaternion(); return loc, q.to_euler(), dist
def fcs(idb, path, n):
    for i in range(n):
        for k in (-1, 0, 1): idb.keyframe_insert(path, index=i if n > 1 else -1, frame=k)
    L = [c for c in idb.animation_data.action.fcurves if c.data_path == path]; [setattr(p, "interpolation", "LINEAR") for c in L for p in c.keyframe_points]; return sorted(L, key=lambda c: c.array_index)
FL, FR = fcs(cam, "location", 3), fcs(cam, "rotation_euler", 3)
def setframe(f):
    t = (f - 1) / FPS; i = max(k for k, s in enumerate(SHOTS) if s[0] <= t + 1e-6); cd.dof.aperture_fstop = SHOTS[i][1]; cd.shift_y = [-.060, -.02, -.055][0 if i < 4 or 4 < i < 12 else 1 if i == 4 else 2]
    for k, d in enumerate((-.3, 0, .3)):
        L_, R_, D__ = campose(t + d / FPS, i)
        for q in range(3): FL[q].keyframe_points[k].co = (f + d, L_[q]); FR[q].keyframe_points[k].co = (f + d, R_[q])
        if d == 0: cd.dof.focus_distance = D__
    [c.update() for c in FL + FR]
    for row in CELLS:
        for c in row: c.at(t, f)
    lamps(t); printer(t, f); q = t - 6.74; TAG.rotation_euler = (-.10 + .05 * math.sin(q * 5.2), .10 + .20 * math.cos(q * 4.1) * math.exp(-max(q, 0) * .9), 0)
    for o in CASE: o.hide_render = i != 4
    for o in KIOSK: o.hide_render = i != 12
    for o in DOWN: o.hide_render = i == 12
    sc.frame_set(f)

# ================================================================ render
R = sc.render; R.engine = "CYCLES"; R.resolution_x, R.resolution_y = int(1080 * a.scale) // 2 * 2, int(1920 * a.scale) // 2 * 2; R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGB"; R.image_settings.compression = 30; R.fps = FPS; R.use_motion_blur = not a.fast; R.motion_blur_shutter = .45; R.use_persistent_data = True
C = sc.cycles; C.samples = a.samples; C.use_adaptive_sampling = True; C.adaptive_threshold = .03 if a.fast else a.thr; C.use_denoising = True; C.denoiser = "OPENIMAGEDENOISE"; C.max_bounces = 5; C.diffuse_bounces = 2; C.glossy_bounces = 4; C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 5; C.use_auto_tile = False
if a.device != "CPU":
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = a.device; P.get_devices(); [setattr(d, "use", d.type == a.device) for d in P.devices]; C.device = "GPU"; C.denoising_use_gpu = True; print("DEVICES", [(d.name, d.type) for d in P.devices if d.use], flush=True)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .12
sc.use_nodes = True; nt = sc.node_tree; rl = nt.nodes["Render Layers"]; g = nt.nodes.new("CompositorNodeGlare"); g.glare_type = "BLOOM"
for k, v in (("Threshold", 1.2), ("Strength", .20), ("Size", .5)):
    if k in g.inputs: g.inputs[k].default_value = v
nt.links.new(rl.outputs["Image"], g.inputs["Image"]); nt.links.new(g.outputs["Image"], nt.nodes["Composite"].inputs["Image"])
if a.check:      # where does every settled letter land on screen? prints the box per moment, flags anything outside the safe area
    from bpy_extras.object_utils import world_to_camera_view as wcv
    bad = 0
    for f in range(1, int(FPS * 27.66), 3):
        setframe(f); t = (f - 1) / FPS; i = max(k for k, s in enumerate(SHOTS) if s[0] <= t + 1e-6); xs, ys = [], []
        if i == 4: continue
        rows = {0: range(6), 1: (0,) if t < 2.8 else (0, 1), 2: (2,) if t < 4.4 else (2, 3), 3: (4, 5), 5: (4, 5), 6: range(11), 7: (0, 1, 2), 8: (4, 5, 6), 9: (8, 9, 10), 10: (4, 5, 6), 11: (4, 5) if t < 27.0 else (5,)}[i]
        settled = [c for r in rows for c in CELLS[r] if c.key and not c.key[4] and c.key[0][0] != " "]
        for c in settled:
            for dx in (-.026, .026):
                for dz in (-.045, .045): v = wcv(sc, cam, Vector((X0 + c.c * PX + dx, 0, rowz(c.r) + dz))); xs.append(v.x * 1080); ys.append((1 - v.y) * 1920)
        if xs:
            b = [round(q) for q in (min(xs), max(xs), min(ys), max(ys))]; off = b[0] < 56 or b[1] > 1024 or b[2] < 245 or b[3] > 1300; bad += off
            if off: print("OUT", f, round(t, 2), "shot", i, b, "".join(c.key[0][0] for c in settled))
    print("CHECK", bad, "moments outside"); sys.exit()
os.makedirs(a.out, exist_ok=True); todo = []
for part in a.frames.split(","): s, _, e = part.partition("-"); todo += list(range(int(s), int(e or s) + 1, a.step))
print("READY", len(todo), "frames", len(bpy.data.objects), "objects", flush=True)
def keep(src, dst):      # Windows can hold a fresh file for a moment (virus scan): wait, then try again
    for k in range(120):
        try: return os.replace(src, dst)
        except PermissionError: time.sleep(.5)
    print("LOCKED", dst, flush=True)
for f in todo:
    fp = os.path.abspath(os.path.join(a.out, f"f_{f:04d}.png"))
    if os.path.exists(fp): continue
    t0 = time.time(); setframe(f); R.filepath = fp[:-4] + ".part.png"; bpy.ops.render.render(write_still=True); keep(fp[:-4] + ".part.png", fp); print("FRAME", f, round(time.time() - t0, 1), flush=True)
print("ALLDONE", flush=True)
