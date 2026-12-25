"""The storm: towers of cloud, a cloud floor, dusk light on the horizon, lightning, rain."""
from kit import *
import kit
CL = os.path.join(AS, "clouds")


def vol_mat(name="cloudm", k=.06, col=(.955, .97, 1.0), g=.35, lift=0.0):
    if name in MC: return MC[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumePrincipled"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "density"; q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = k; 
    ge = nt.nodes.new("ShaderNodeNewGeometry"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .06; no.inputs["Detail"].default_value = 1.0; no.inputs["Roughness"].default_value = .65; nt.links.new(ge.outputs["Position"], no.inputs["Vector"]); r1 = nt.nodes.new("ShaderNodeMapRange"); r1.inputs[1].default_value, r1.inputs[2].default_value, r1.inputs[3].default_value, r1.inputs[4].default_value = .34, .66, 0, .5; nt.links.new(no.outputs["Fac"], r1.inputs[0]); su = nt.nodes.new("ShaderNodeMath"); su.operation = "SUBTRACT"; su.use_clamp = True; nt.links.new(a.outputs["Fac"], su.inputs[0]); nt.links.new(r1.outputs[0], su.inputs[1]); nt.links.new(su.outputs[0], q.inputs[0]);  nt.links.new(q.outputs[0], v.inputs["Density"]); v.inputs["Density Attribute"].default_value = ""; v.inputs["Color"].default_value = (*col, 1); v.inputs["Anisotropy"].default_value = g
    if lift: v.inputs["Emission Strength"].default_value = 0
    nt.links.new(v.outputs[0], o.inputs["Volume"]); MC[name] = m; return m


VD = {}
def cloud(kind, p, size, rot=0, zs=1.0, m=None, step=None):
    m = m or vol_mat(); step = step or max(5, size / 130); key = (kind, m, round(step / 4)) 
    if key not in VD: d = bpy.data.volumes.new(kind); d.filepath = os.path.join(CL, kind + ".vdb"); d.materials.append(m); d.render.space = "WORLD"; d.render.step_size = step; VD[key] = d
    o = bpy.data.objects.new(kind, VD[key]); kit.S.collection.objects.link(o); c, s = math.cos(rot), math.sin(rot); h = .5 * size; o.location = (p[0] - (c * h - s * h), p[1] - (s * h + c * h), p[2]); o.scale = (size, size, size * zs); o.rotation_euler = (0, 0, rot); return o


def sky(sun_dir=(-.9, .45, .10), glow_=1.0, amb=1.0, part=None):   # part: 'sun' only the sun's own light, 'sky' everything else
       # a slit of dusk under a heavy lid of cloud
    w = kit.S.world; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(bg.outputs[0], o.inputs[0]); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.35; mr.inputs[2].default_value = .65; nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    st = [(0, (.004, .007, .012)), (.30, (.012, .020, .032)), (.36, (.075, .095, .125)), (.41, (.11, .135, .17)), (.50, (.050, .070, .100)), (.72, (.016, .025, .040)), (1, (.006, .010, .017))]
    while len(e) < len(st): e.new(.5)
    for q, (x, c) in zip(e, st): q.position = x; q.color = (*c, 1)
    # dusk: a thin burning band on the horizon round the sun, broken into streaks
    M_ = lambda op, a, b=None: _m(nt, op, a, b); sd = V((sun_dir[0], sun_dir[1], 0)).normalized(); d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = sd; nt.links.new(tc.outputs["Generated"], d.inputs[0]); dot = M_("MAXIMUM", d.outputs["Value"], 0.0); z = M_("ABSOLUTE", M_("SUBTRACT", sp.outputs[2], .015)); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, 26); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.5; n.inputs["Detail"].default_value = 6; nt.links.new(mp.outputs[0], n.inputs["Vector"]); st_ = nt.nodes.new("ShaderNodeMapRange"); st_.inputs[1].default_value, st_.inputs[2].default_value, st_.inputs[3].default_value = .38, .66, .12; nt.links.new(n.outputs["Fac"], st_.inputs[0])
    wide = M_("MULTIPLY", M_("MULTIPLY", M_("POWER", dot, 5.0), M_("EXPONENT", M_("MULTIPLY", z, -10.0))), st_.outputs[0]); core = M_("MULTIPLY", M_("POWER", dot, 60.0), M_("EXPONENT", M_("MULTIPLY", z, -24.0))); out = r.outputs[0]
    for f, c in ((wide, (1.25, .44, .17)), (core, (3.2, 1.75, .85))):
        sc = nt.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = [k * glow_ for k in c]; nt.links.new(f, sc.inputs[3]); ad = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(out, ad.inputs[0]); nt.links.new(sc.outputs[0], ad.inputs[1]); out = ad.outputs[0]
    nt.links.new(out, bg.inputs[0]); bg.inputs[1].default_value = 0 if part == 'sky' else 2.2 if part == 'sun' else amb
    l = bpy.data.lights.new("sun", "SUN"); l.energy = 0 if part == 'sky' else 2.3 * glow_; l.color = (1, .60, .36); l.angle = .03; s = bpy.data.objects.new("sun", l); kit.S.collection.objects.link(s); s.rotation_euler = V(sun_dir).to_track_quat("Z", "Y").to_euler()
    l = bpy.data.lights.new("fill", "SUN"); l.energy = 0 if part == 'sun' else 1.5 * amb; l.color = (.42, .60, 1); l.angle = 2.4; f = bpy.data.objects.new("fill", l); kit.S.collection.objects.link(f); f.rotation_euler = (.35, -.2, 0); return s, bg   # cold light from above: shadows go blue, not black


def _m(nt, op, a, b=None):
    q = nt.nodes.new("ShaderNodeMath"); q.operation = op
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): q.inputs[i].default_value = x
        else: nt.links.new(x, q.inputs[i])
    return q.outputs[0]


def flash(p, power, r=30, col=(.62, .76, 1)):   # lightning glowing inside a cloud
    l = bpy.data.lights.new("fl", "POINT"); l.energy = power; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new("fl", l); kit.S.collection.objects.link(o); o.location = p; return o


def bolt(a, b, seed=1, w=1.2, es=60, parent=None):   # a forked bolt
    r = random.Random(seed); m = glow("bolt", (.62, .78, 1), es); out = []
    def path(a, b, w, depth):
        pts = [V(a), V(b)]; j = (V(b) - V(a)).length * .16
        for _ in range(6): pts = [q for i in range(len(pts) - 1) for q in (pts[i], (pts[i] + pts[i + 1]) / 2 + V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .5))) * j * .5)] + [pts[-1]]; j *= .52
        n = len(pts); out.append(tube(pts, [w * (1 - .75 * i / n) * (.8 + .4 * r.random()) for i in range(n)], m, parent, smooth=False))
        if depth: [path(pts[k], pts[k] + (V(b) - V(a)).length * r.uniform(.15, .38) * (V(b) - V(a) + V((r.gauss(0, 1), r.gauss(0, 1), 0)) * (V(b) - V(a)).length * .6).normalized(), w * .45, depth - 1) for k in r.sample(range(6, n - 8), 4 if depth > 1 else 2)]
    path(a, b, w, 2); return out


def field(seed=4, near=130, n=34, floor=-250, lid=False):   # the cloudscape round the flight path (along +x at y = z = 0)
    r = random.Random(seed); out = []
    for i in range(-1, 2):   # near tiles are small and crisp, the far floor is big and coarse
        for j in range(-1, 2): out.append(cloud("deck", (i * 760 + 200 * (j % 2), j * 760, floor - 160 + r.uniform(-25, 25)), 960, r.choice([0, pi / 2, pi, -pi / 2]) + r.uniform(-.2, .2), r.uniform(1.4, 1.8)))
    for i in range(-2, 3):
        for j in range(-2, 3):
            if max(abs(i), abs(j)) == 2 or (abs(i) + abs(j) == 2): out.append(cloud("deck", (i * 1700, j * 1700, floor - 420 + r.uniform(-50, 50)), 2150, r.choice([0, pi / 2, pi, -pi / 2]) + r.uniform(-.2, .2), 1.5, step=26))
    for i in range(n):
        a = (i + r.uniform(-.4, .4)) / n * 2 * pi * 3; d = (520, 1250, 2300)[i % 3] * r.uniform(.8, 1.25); s = (430, 900, 1700)[i % 3] * r.uniform(.75, 1.2); k = ("heapA", "heapB", "tower")[r.choice((0, 1, 1, 0) if i % 3 == 0 else (0, 1, 2, 2))]; p = (d * math.cos(a), d * math.sin(a), floor - s * .16)
        if abs(p[1]) > s * .5 + near or d > 1800: out.append(cloud(k, p, s, r.uniform(0, 6.28), r.uniform(.8, 1.05)))
    if lid:   # the underside of the storm, hanging overhead
        for i in range(-2, 3):
            for j in range(-2, 3): o = cloud("deck", (i * 2500 + 500 * (j % 2), j * 2500, 1650 + r.uniform(-60, 60)), 3200, r.choice([0, pi / 2, pi, -pi / 2]) + r.uniform(-.3, .3), -.8, m=vol_mat("lid", k=.045, col=(.36, .40, .47)), step=30); o.visible_shadow = False; out.append(o)
    return out
