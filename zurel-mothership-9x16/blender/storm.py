"""The storm: towers of cloud, a cloud floor, dusk light on the horizon, lightning, rain."""
from kit import *
import kit
CL = os.path.join(AS, "clouds")


def vol_mat(name="cloudm", k=.11, col=(.93, .95, 1.0), g=.45, lift=0.0):
    if name in MC: return MC[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); v = nt.nodes.new("ShaderNodeVolumePrincipled"); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "density"; q = nt.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = k; nt.links.new(a.outputs["Fac"], q.inputs[0]); 
    ge = nt.nodes.new("ShaderNodeNewGeometry"); of = nt.nodes.new("ShaderNodeVectorMath"); of.operation = "ADD"; of.name = "drift"; nt.links.new(ge.outputs["Position"], of.inputs[0]); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .055; no.inputs["Detail"].default_value = 3; no.inputs["Roughness"].default_value = .62; nt.links.new(of.outputs[0], no.inputs["Vector"]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .30; mr.inputs[2].default_value = .72; mr.inputs[3].default_value = 0; mr.inputs[4].default_value = .62; nt.links.new(no.outputs["Fac"], mr.inputs[0]); su = nt.nodes.new("ShaderNodeMath"); su.operation = "SUBTRACT"; nt.links.new(a.outputs["Fac"], su.inputs[0]); nt.links.new(mr.outputs[0], su.inputs[1]); mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 0; nt.links.new(su.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[0], q.inputs[0]); nt.links.new(q.outputs[0], v.inputs["Density"]); v.inputs["Density Attribute"].default_value = ""; v.inputs["Color"].default_value = (*col, 1); v.inputs["Anisotropy"].default_value = g
    if lift: v.inputs["Emission Strength"].default_value = 0
    nt.links.new(v.outputs[0], o.inputs["Volume"]); MC[name] = m; return m


VD = {}
def cloud(kind, p, size, rot=0, zs=1.0, m=None):
    if (kind, m) not in VD: d = bpy.data.volumes.new(kind); d.filepath = os.path.join(CL, kind + ".vdb"); d.materials.append(m or vol_mat()); d.render.space = "WORLD"; VD[kind, m] = d
    o = bpy.data.objects.new(kind, VD[kind, m]); kit.S.collection.objects.link(o); c, s = math.cos(rot), math.sin(rot); h = .5 * size; o.location = (p[0] - (c * h - s * h), p[1] - (s * h + c * h), p[2]); o.scale = (size, size, size * zs); o.rotation_euler = (0, 0, rot); return o


def sky(sun_dir=(-.9, .45, .10), glow_=1.0, amb=1.0):   # a slit of dusk under a heavy lid of cloud
    w = kit.S.world; nt = w.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground"); nt.links.new(bg.outputs[0], o.inputs[0]); tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -.35; mr.inputs[2].default_value = .65; nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    st = [(0, (.004, .007, .012)), (.30, (.012, .020, .032)), (.36, (.075, .095, .125)), (.41, (.11, .135, .17)), (.50, (.050, .070, .100)), (.72, (.016, .025, .040)), (1, (.006, .010, .017))]
    while len(e) < len(st): e.new(.5)
    for q, (x, c) in zip(e, st): q.position = x; q.color = (*c, 1)
    # warm patch round the sun
    d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = V(sun_dir).normalized(); nt.links.new(tc.outputs["Generated"], d.inputs[0]); m1 = nt.nodes.new("ShaderNodeMapRange"); m1.inputs[1].default_value = .55; m1.inputs[2].default_value = 1; m1.interpolation_type = "SMOOTHERSTEP"; nt.links.new(d.outputs["Value"], m1.inputs[0]); band = nt.nodes.new("ShaderNodeMapRange"); band.inputs[1].default_value = .26; band.inputs[2].default_value = .02; band.interpolation_type = "SMOOTHERSTEP"; ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sp.outputs[2], ab.inputs[0]); nt.links.new(ab.outputs[0], band.inputs[0]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(m1.outputs[0], mu.inputs[0]); nt.links.new(band.outputs[0], mu.inputs[1]); ad = nt.nodes.new("ShaderNodeMixRGB"); ad.blend_type = "ADD"; nt.links.new(mu.outputs[0], ad.inputs[0]); nt.links.new(r.outputs[0], ad.inputs[1]); ad.inputs[2].default_value = (1.5 * glow_, .60 * glow_, .22 * glow_, 1); nt.links.new(ad.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = amb
    l = bpy.data.lights.new("sun", "SUN"); l.energy = 2.6 * glow_; l.color = (1, .55, .28); l.angle = .03; s = bpy.data.objects.new("sun", l); kit.S.collection.objects.link(s); s.rotation_euler = V(sun_dir).to_track_quat("Z", "Y").to_euler(); return s, bg


def flash(p, power, r=30, col=(.62, .76, 1)):   # lightning glowing inside a cloud
    l = bpy.data.lights.new("fl", "POINT"); l.energy = power; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new("fl", l); kit.S.collection.objects.link(o); o.location = p; return o


def bolt(a, b, seed=1, w=1.2, es=60, parent=None):   # a forked bolt
    r = random.Random(seed); m = glow("bolt", (.62, .78, 1), es); out = []
    def path(a, b, w, depth):
        pts = [V(a), V(b)]; j = (V(b) - V(a)).length * .16
        for _ in range(6): pts = [q for i in range(len(pts) - 1) for q in (pts[i], (pts[i] + pts[i + 1]) / 2 + V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .5))) * j * .5)] + [pts[-1]]; j *= .52
        n = len(pts); out.append(tube(pts, [w * (1 - .7 * i / n) for i in range(n)], m, parent, smooth=False))
        if depth: [path(pts[k], pts[k] + (V(b) - V(a)).length * r.uniform(.15, .38) * (V(b) - V(a) + V((r.gauss(0, 1), r.gauss(0, 1), 0)) * (V(b) - V(a)).length * .6).normalized(), w * .45, depth - 1) for k in r.sample(range(6, n - 8), 4 if depth > 1 else 2)]
    path(a, b, w, 2); return out


def field(seed=4, near=140, n=16, floor=-260, clear=lambda p, s: True):   # the cloudscape round the flight path (which runs along +x at y = z = 0)
    r = random.Random(seed); out = []
    for i in range(-1, 3):
        for j in range(-1, 2): out.append(cloud("deck", (i * 1150 + 300 * (j % 2), j * 1150, floor - 120), 1400, r.choice([0, pi / 2, pi, -pi / 2]) + r.uniform(-.2, .2), 1.3))
    for i in range(n):
        a = r.uniform(0, 2 * pi); d = r.uniform(420, 1700); s = r.uniform(420, 820) * (.7 + d / 1600); k = r.choice(["tower", "heapA", "heapB", "heapA", "tower"]); p = (d * math.cos(a), d * math.sin(a), floor - r.uniform(20, 120)); near_ = abs(p[1]) < s * .55 + near
        if not near_ and clear(p, s): out.append(cloud(k, p, s, r.uniform(0, 6.28), r.uniform(.8, 1.15)))
    return out
