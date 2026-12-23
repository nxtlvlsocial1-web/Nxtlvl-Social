"""In Bloom, 9 seconds at 30 fps. python bloom.py outdir w h samples frames...
A gold bud opens as the morning light reaches it (Fleur Doree Ring); two butterflies settle (Papillon Studs); the bud again, so it loops."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "_lib")]
if "--" in sys.argv:
    sys.argv = sys.argv[sys.argv.index("--"):]
import numpy as np, bpy
from mathutils import Matrix, Vector
from common import *
import gem
FPS, DUR = 30, 9.0
CUT = dict(open=(0, 3.7), macro=(3.7, 4.8), studs=(4.8, 6.6), studs_macro=(6.6, 7.6), end=(7.6, 9.0))
soft = lambda x, a=0., b=1.: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(1, max(0, (x - a) / (b - a))))  # noqa: E731
WARM = (1.0, .705, .215); rx, ry, rz = (lambda a, k=k: Matrix.Rotation(math.radians(a), 4, k) for k in "XYZ")


def obj(m, mat, name="o"):
    v, f, n = m; me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(n.tolist()); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def plaster(col, scale=3.0, bump=.06, rough=.85):
    m = bpy.data.materials.new("plaster"); m.use_nodes = True; nd, L = m.node_tree.nodes, m.node_tree.links; b = nd["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = nd.new("ShaderNodeTexCoord"); a, c = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = scale; a.inputs["Detail"].default_value = 8; c.inputs["Scale"].default_value = scale * 26; c.inputs["Detail"].default_value = 4
    r = nd.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*[x * .90 for x in col], 1), (*[min(1, x * 1.05) for x in col], 1)
    ad = nd.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .25; bp = nd.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump * 5; bp.inputs["Distance"].default_value = bump
    for n in (a, c):
        L.new(tc.outputs["Object"], n.inputs["Vector"])
    L.new(a.outputs["Fac"], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); L.new(c.outputs["Fac"], ad.inputs[0]); L.new(a.outputs["Fac"], ad.inputs[2]); L.new(ad.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); return m


def flat(col, rough=.6, trans=0.):
    m = bpy.data.materials.new("flat"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if trans:
        b.inputs["Subsurface Weight"].default_value = trans; b.inputs["Subsurface Radius"].default_value = (.08, .04, .03)
    return m


def rounded(R, h, e=.09):
    """A disc with soft edges, its top at z = 0."""
    t = np.linspace(0, np.pi / 2, 10); return gem.lathe([(1e-4, 0), (R * .5, 0), (R - e * 1.5, 0)] + [(R - e + e * math.sin(a), -e + e * math.cos(a)) for a in t] + [(R, -h * .5), (R, -h)], 160)


def blossom(rng, mat, core):
    """A small five-petalled blossom with a dot of pollen, joined into one mesh."""
    V, F, k = [], [], 0; u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(-1, 1, 9), indexing="ij")
    for i in range(5):
        w = .36 * np.sin(np.pi * u ** .72 * .93 + .06) ** .8; x = u * (1 - .10 * (1 - np.abs(v)) * (u > .9)); y = v * w; z = .42 * u ** 1.8 + .16 * v ** 2 * u + .03 * np.sin(5 * v + i); a = i * 2 * np.pi / 5 + rng.normal(0, .08)
        V.append(np.stack([x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), z + rng.normal(0, .03)], 2).reshape(-1, 3)); F.append(gem.quads(9, 9) + k); k += 81
    v, f = np.concatenate(V), np.concatenate(F); me = bpy.data.meshes.new("blossom"); b = gem.ball(.10, 10); me.from_pydata(np.concatenate([v, b[0] + [0, 0, .08]]).tolist(), [], np.concatenate([f, b[1] + len(v)]).tolist()); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.materials.append(mat); me.materials.append(core); me.polygons.foreach_set("material_index", np.r_[np.zeros(len(f), int), np.ones(len(b[1]), int)]); return me


def sprig(rng, root, height, lean, meshes, stem, size=.17, n=26):
    """A thin branch with blossoms and buds, all under one empty so it can sway."""
    e = bpy.data.objects.new("sprig", None); bpy.context.collection.objects.link(e); e.location = root; cu = bpy.data.curves.new("stem", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .016; cu.bevel_resolution = 2; cu.materials.append(stem)
    t = np.linspace(0, 1, 12); ph = rng.uniform(0, 6.3); C = np.stack([lean[0] * t ** 1.7 + .10 * np.sin(4 * t + ph) * t, lean[1] * t ** 1.7 + .08 * np.cos(3 * t + ph) * t, height * t], 1)
    def line(P, r0=1., r1=.4):
        s = cu.splines.new("NURBS"); s.points.add(len(P) - 1); s.use_endpoint_u = True; s.order_u = 4
        for q, p, r in zip(s.points, P, np.linspace(r0, r1, len(P))):
            q.co = (*p, 1); q.radius = r
    line(C)
    for k in range(n):
        a = rng.uniform(.38, 1) ** .8; b = np.array([np.interp(a, t, C[:, i]) for i in range(3)]); th = rng.uniform(0, 6.3); l = rng.uniform(.10, .34) * (1.25 - a * .6) * height / 3; d = np.array([math.cos(th), math.sin(th), rng.uniform(.3, 1.1)]); d /= np.linalg.norm(d); tip = b + d * l; line(np.stack([b, b + d * l * .4 + [0, 0, .02], b + d * l * .75 + [0, 0, .02], tip]), .5, .35)
        o = bpy.data.objects.new("b", meshes[rng.integers(len(meshes))]); bpy.context.collection.objects.link(o); o.parent = e; o.location = tip; o.scale = [size * rng.uniform(.55, 1.15) * (1.15 - .5 * a)] * 3; o.rotation_euler = (Vector(d) + Vector(rng.normal(0, .5, 3))).to_track_quat("Z", "Y").to_euler()
    c = bpy.data.objects.new("stem", cu); bpy.context.collection.objects.link(c); c.parent = e; return e


def world(w, h, n):
    s = reset(w, h, n); s.cycles.max_bounces = 14; s.cycles.transmission_bounces = 12; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 8; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .35
    nd, L = s.world.node_tree.nodes, s.world.node_tree.links; tc = nd.new("ShaderNodeTexCoord"); sp = nd.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; L.new(sp.outputs["Y"], mr.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], nd["Background"].inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = 0, (.80, .66, .60, 1); e[1].position, e[1].color = 1, (.95, .70, .58, 1); e.new(.10).color = (.14, .07, .055, 1); e.new(.20).color = (.70, .55, .48, 1); e.new(.32).color = (.10, .045, .035, 1); e.new(.46).color = (.75, .50, .40, 1); nd["Background"].inputs[1].default_value = .42
    wall, base = plaster((.72, .49, .42), 1.1, .035), plaster((.80, .62, .55), 1.6, .03)
    f = np.linspace(0, np.pi / 2, 9); prof = [(14, 0), (4, 0)] + [(3.05 + .12 - .12 * math.sin(a), -.12 + .12 * math.cos(a)) for a in f] + [(3.05, -.7), (3.05, -1.3)] + [(2.9 + .15 * math.cos(a), -1.35 - .15 * math.sin(a)) for a in f] + [(1.5, -1.5), (1e-3, -1.5)]
    o = obj(gem.lathe(prof, 200), wall, "wall"); o.matrix_world = Matrix.Translation((.25, 4.2, 2.35)) @ rx(90); fl = obj((np.array([[-14, -14, 0], [14, -14, 0], [14, 4.2, 0], [-14, 4.2, 0.]]), np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0., 0, 1], (4, 1))), base, "floor")
    for (x, y, z), R in (((0, .15, .62), 2.15), ((0, .1, .98), 1.45)):
        obj(gem.lathe(np.array([(a, b) for a, b in [(1e-4, 0), (R * .6, 0)] + [(R - .08 + .08 * math.sin(q), -.08 + .08 * math.cos(q)) for q in f] + [(R, -.5), (R, -1)]]), 200), base, "step").location = (x, y, z)
    rng = np.random.default_rng(11); petal, core, stem = flat((.93, .70, .68), .55, .35), flat((.75, .42, .12)), flat((.30, .24, .13), .7); ms = [blossom(rng, petal, core) for _ in range(5)]; S = []
    for x, y, hh, lx in ((-2.3, 3.4, 3.9, .3), (-1.75, 3.9, 4.5, .1), (-1.2, 3.6, 3.3, .35), (2.3, 3.6, 4.2, -.35), (2.9, 3.9, 4.9, -.5), (1.75, 4.1, 3.4, -.1)):
        S.append(sprig(rng, (x, y, 0), hh, (lx, -.2), ms, stem, .25, 30))
    S.append(sprig(rng, (-2.35, -2.6, -.9), 2.7, (.55, .1), ms, stem, .20, 20)); S.append(sprig(rng, (2.25, -3.0, -1.0), 2.4, (-.5, .1), ms, stem, .20, 18))  # soft foreground
    # the sun, through a branch just out of frame, so the light arrives dappled
    sun = bpy.data.lights.new("sun", "SUN"); sun.angle = math.radians(1.1); sun.color = (1, .80, .60); so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so); D = Vector((.62, -.55, .72)).normalized(); so.rotation_euler = D.to_track_quat("Z", "Y").to_euler()
    gob = []
    for k in range(4):
        g = sprig(rng, (0, 0, 0), 5.5, (.8 * (-1) ** k, .3), ms, stem, .55, 34); g.location = D * 9 + Vector((-2.8 + 2.1 * k, .3 * k, -1.2 - .5 * (k % 2))); gob.append((g, g.location.copy()))
    key = area((-4.2, -4.6, 5.2), (0, 0, 2.2), 1.5, 260, (1, .93, .88), sy=4.2); rim = area((3.8, 2.2, 5.0), (0, 0, 2.2), 1.2, 130, (1, .86, .72), sy=2.4); strip = area((3.2, -5.5, 2.6), (0, 0, 2.2), .5, 150, (1, .95, .92), sy=4)
    for a in (key, rim, strip):
        a.visible_camera = False
    return s, sun, gob, S


class Fleur:
    HINGE = dict(top=(.36, .93), right=(.985, -.17), bottom=(-.42, -.91), left=(-.955, .30))

    def __init__(self, M):
        self.root = bpy.data.objects.new("fleur", None); bpy.context.collection.objects.link(self.root); self.P = {}; self.all = []
        for n, m in (("fleur_gold", "gold"), ("fleur_stone", "crystal")):
            o = load(n, M[m]); o.parent = self.root; self.all.append(o)
        for k in self.HINGE:
            self.P[k] = [load("fleur_field_" + k, M["vein"]), load("fleur_rim_" + k, M["gold"])]
            for o in self.P[k]:
                o.parent = self.root; self.all.append(o)

    def pose(self, M, bloom):
        """bloom: seconds since the bud began to open; None = fully open."""
        self.root.matrix_world = M
        for i, k in enumerate(("bottom", "left", "right", "top")):
            u = 1 if bloom is None else soft(bloom, .13 * i, 1.75 + .16 * i); a = (1 - u) * (18, 50, 54, 58)[i] - (0 if bloom is None else 4.5 * math.exp(-2.2 * max(0, bloom - 1.5)) * math.sin(5.5 * max(0, bloom - 1.5))); d = Vector((*self.HINGE[k], 0)); p = d * .14; ax = Vector((d.y, -d.x, 0))
            B = Matrix.Translation(p) @ Matrix.Rotation(math.radians(-a), 4, -ax) @ Matrix.Rotation(math.radians(16 * (1 - u)), 4, d) @ Matrix.Translation(-p)
            for o in self.P[k]:
                o.matrix_local = B


def aim(C, loc, to, lens, focus, f):
    loc, to = Vector(loc), Vector(to); C.location = loc; C.rotation_euler = (to - loc).to_track_quat("-Z", "Y").to_euler(); C.data.lens = lens; C.data.dof.use_dof = True; C.data.dof.focus_distance = (Vector(focus) - loc).length; C.data.dof.aperture_fstop = f


def frames(a):
    for x in a:
        if "-" in x:
            r, _, st = x.partition(":"); b, e = map(int, r.split("-")); yield from range(b, e + 1, int(st or 1))
        else:
            yield int(x)


def main():
    out, w, h, n = sys.argv[1], *map(int, sys.argv[2:5]); os.makedirs(out, exist_ok=True); s, sun, gob, S = world(w, h, n); s.render.use_persistent_data = True
    M = dict(gold=gold(.05, WARM), vein=gold(.13, WARM), crystal=crystal()); C = cam((0, -9, 2), (0, 0, 1), 74); fl = Fleur(M); st = []
    for i in range(2):
        r = bpy.data.objects.new("stud", None); bpy.context.collection.objects.link(r)
        if i == 0:
            a, b = load("papillon_gold", M["gold"]), load("papillon_stones", M["crystal"])
        else:
            a, b = (bpy.data.objects.new("c", x.data) for x in st[0][1:]); [bpy.context.collection.objects.link(x) for x in (a, b)]
        a.parent = b.parent = r; st.append((r, a, b))
    mix = lambda a, b, u: Vector(a).lerp(Vector(b), u)  # noqa: E731
    ring = Matrix.Translation((.04, .10, .98)) @ rz(-7) @ rx(34) @ Matrix.Scale(.70, 4)
    seat = lambda R, V: -min((R.to_3x3() @ Vector(v)).z for v in V)  # noqa: E731  how high a leaning piece must be to stand on its lowest point
    z_ = np.load(os.path.join(HERE, "meshes", "fleur_gold.npz"))["v"][::7]; ring = Matrix.Translation((0, 0, seat(ring, z_) - .02)) @ ring; heart = ring @ Vector((0, 0, .15)); zs = np.load(os.path.join(HERE, "meshes", "papillon_gold.npz"))["v"][::7]; rest = []
    for x0, y0, yaw, roll in ((-.50, -.45, 14, 8), (.58, .10, -16, -10)):
        R = rz(yaw) @ rx(62) @ rz(roll) @ Matrix.Scale(.37, 4); rest.append((x0, y0, .98 + seat(R, zs) - .01, yaw, roll))
    for i in frames(sys.argv[5:]):
        dst = os.path.join(out, f"{i:04d}.png")
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:
            continue
        t = i / FPS; name = next(k for k, (a, b) in CUT.items() if a <= t < b); a, b = CUT[name]; p = (t - a) / (b - a); stud = name.startswith("studs"); tl = t - DUR if name == "end" else t
        fl.pose(ring, None if name in ("macro",) else tl - .25)
        for o in fl.all:
            o.hide_render = stud
        for r in st:
            for o in r[1:]:
                o.hide_render = not stud
        for k, g in enumerate(S):
            g.rotation_euler = (.018 * math.sin(2 * math.pi * t / DUR * 2 + k), .025 * math.sin(2 * math.pi * t / DUR * 2 + 1.7 * k), 0)
        for k, (g, l) in enumerate(gob):
            g.location = l + Vector((.35 * math.sin(2 * math.pi * t / DUR + k), 0, .2 * math.cos(2 * math.pi * t / DUR + k))); g.rotation_euler = (0, .06 * math.sin(2 * math.pi * t / DUR * 2 + k), 0)
        lit = soft(tl, .1, 2.2) if name in ("open", "end") else 1; sun.energy = 1.1 + 3.6 * lit
        if name == "end":  # wider, with clear wall above the bud for the logo
            aim(C, mix((-.75, -13.2, 4.1), (-.45, -12.7, 4.0), p), (0, .2, 3.18), 74, heart + Vector((0, -.2, 0)), 1.6)
        elif name == "open":
            u = soft(tl, -1.4, 3.7); aim(C, mix((-1.0, -9.6, 3.3), (.30, -9.0, 4.4), u), mix((0, 0, 2.25), (0, -.3, 2.45), u), 74, heart + Vector((0, -.2, 0)), 2.0)
        elif name == "macro":
            aim(C, mix((-1.7, -3.1, 5.0), (-.8, -3.2, 5.3), p), heart + mix((.10, 0, -.05), (.0, 0, 0), p), 85, heart + Vector((0, -.05, .08)), 2.2)
        else:
            for k, r in enumerate(st):
                x0, y0, z0, yaw, roll = rest[k]; q = t - CUT["studs"][0]; u = soft(q, -.5 + .15 * k, 1.15 + .15 * k); fly = 1 - u
                r[0].matrix_world = Matrix.Translation((x0 + (.9 - 1.8 * k) * -fly * .35, y0 + .5 * fly, z0 + 1.35 * fly + .10 * fly * math.sin(9 * q))) @ rz(yaw + 55 * fly * math.sin(13 * q + k)) @ rx(62 + 20 * fly) @ rz(roll + 16 * fly * math.sin(7 * q)) @ Matrix.Scale(.37, 4)
            if name == "studs":
                aim(C, mix((-.9, -9.0, 3.5), (.15, -8.3, 3.3), soft(p)), (.05, 0, 1.62), 65, (-.2, -.4, 1.45), 2.2)
            else:
                aim(C, mix((-1.35, -3.2, 2.75), (-.55, -3.3, 2.85), p), mix((-.42, -.4, 1.43), (-.30, -.4, 1.45), p), 85, (-.50, -.52, 1.45), 2.8)
        s.render.filepath = dst + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(dst + ".part.png", dst); print("FRAME", i, flush=True)


if __name__ == "__main__":
    main()
