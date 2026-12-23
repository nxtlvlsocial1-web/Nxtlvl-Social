"""Tide, 9 seconds at 30 fps. python tide.py outdir w h samples frames...
The Gold Conch Shell Ring sinks through clear water onto rippled sand; two Ocean Muse Studs drift down like starfish; then all three together."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "_lib")]
if "--" in sys.argv:
    sys.argv = sys.argv[sys.argv.index("--"):]
import numpy as np, bpy
from mathutils import Matrix, Vector
from common import *
import gem
from bloom import obj, flat, aim, frames, soft, rx, ry, rz, FPS, DUR
CUT = dict(open=(0, 3.6), macro=(3.6, 4.7), studs=(4.7, 6.6), studs_macro=(6.6, 7.6), end=(7.6, 9.0))
WARM = (1.0, .67, .19); LAND = 1.45
HAZE = (.022, .155, .185)


def nodes(m):
    m.use_nodes = True; return m.node_tree.nodes, m.node_tree.links


def caustics(nd, L, vec, scale, out_ramp=(.0, .30)):
    """The bright net that moving water throws: two warped cell patterns, added; it moves as the pattern is cut at another depth. Returns (socket, the time inputs)."""
    no = nd.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = scale * .55; no.inputs["Detail"].default_value = 2; L.new(vec, no.inputs["Vector"]); ad = nd.new("ShaderNodeVectorMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = (.55 / scale,) * 3; L.new(no.outputs["Color"], ad.inputs[0]); L.new(vec, ad.inputs[2]); W, V = [], []
    for k in (1.0, 1.43):
        of = nd.new("ShaderNodeCombineXYZ"); mv = nd.new("ShaderNodeVectorMath"); mv.operation = "MULTIPLY_ADD"; mv.inputs[1].default_value = (scale * k,) * 3; L.new(ad.outputs[0], mv.inputs[0]); L.new(of.outputs[0], mv.inputs[2]); v = nd.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 1; L.new(mv.outputs[0], v.inputs["Vector"]); e = nd.new("ShaderNodeMapRange"); e.inputs["From Min"].default_value, e.inputs["From Max"].default_value, e.inputs["To Min"].default_value, e.inputs["To Max"].default_value = 0, .30, 1, 0; L.new(v.outputs["Distance"], e.inputs[0]); p = nd.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 3.4; L.new(e.outputs[0], p.inputs[0]); V.append(p); W.append(of.inputs["Z"])
    a = nd.new("ShaderNodeMath"); a.operation = "ADD"; L.new(V[0].outputs[0], a.inputs[0]); L.new(V[1].outputs[0], a.inputs[1]); m = nd.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = out_ramp; m.clamp = False; L.new(a.outputs[0], m.inputs[0]); return m.outputs[0], W


def haze(m, surf):
    """Everything fades into blue-green with distance, as it does under water."""
    nd, L = m.node_tree.nodes, m.node_tree.links; cd = nd.new("ShaderNodeCameraData"); mr = nd.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 9.5, 24; L.new(cd.outputs["View Distance"], mr.inputs[0]); em = nd.new("ShaderNodeEmission"); em.inputs[0].default_value = (*HAZE, 1); em.inputs[1].default_value = .85; mx = nd.new("ShaderNodeMixShader"); L.new(mr.outputs[0], mx.inputs[0]); L.new(surf, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], nd["Material Output"].inputs[0])


def bed(x, y):
    """The sand: long soft ripples, calmer where the pieces rest."""
    w = y + .30 * np.sin(.9 * x + .4) + .10 * np.sin(2.3 * x + 1.1 * y); a = .062 * (1 - .60 * np.exp(-((x / 1.5) ** 2 + ((y - .4) / 1.6) ** 2))); s = np.sin(2 * np.pi * w / .62); return a * (s + .28 * np.cos(4 * np.pi * w / .62)) + .22 * np.sin(.35 * x + .8) * np.sin(.28 * y + .3) * np.clip(y / 5, 0, 1) + .06 * np.clip(y - 5, 0, 20)


def world(w, h, n):
    s = reset(w, h, n); s.cycles.max_bounces = 14; s.cycles.transmission_bounces = 10; s.cycles.transparent_max_bounces = 16; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 8; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .1; clock = []
    nd, L = s.world.node_tree.nodes, s.world.node_tree.links; tc = nd.new("ShaderNodeTexCoord"); sp = nd.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; L.new(sp.outputs["Z"], mr.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position, e[0].color = 0, (.30, .24, .18, 1); e[1].position, e[1].color = 1, (1.0, .96, .88, 1); e.new(.42).color = (.24, .18, .135, 1); e.new(.50).color = (.075, .060, .050, 1); e.new(.58).color = (.20, .175, .15, 1); e.new(.74).color = (.75, .66, .54, 1)  # only the metal sees this (the water is a backdrop), so the gold keeps its own colour
    c, W = caustics(nd, L, tc.outputs["Generated"], 2.0, (.1, 1.1)); clock += [(x, 3.7) for x in W]; g = nd.new("ShaderNodeMapRange"); g.inputs["From Min"].default_value, g.inputs["From Max"].default_value = .15, .75; L.new(sp.outputs["Z"], g.inputs[0]); mu = nd.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(c, mu.inputs[0]); L.new(g.outputs[0], mu.inputs[1]); a2 = nd.new("ShaderNodeMath"); a2.operation = "MULTIPLY_ADD"; a2.inputs[1].default_value = .14; a2.inputs[2].default_value = .50; L.new(mu.outputs[0], a2.inputs[0]); L.new(r.outputs[0], nd["Background"].inputs[0]); L.new(a2.outputs[0], nd["Background"].inputs[1])
    # sand
    x, y = np.linspace(-9, 9, 420), -6 + 30 * np.linspace(0, 1, 900) ** 1.7; X, Y = np.meshgrid(x, y, indexing="ij"); v = np.stack([X, Y, bed(X, Y)], 2).reshape(-1, 3); m = bpy.data.materials.new("sand"); nd, L = nodes(m); b = nd["Principled BSDF"]; b.inputs["Roughness"].default_value = .9; ge = nd.new("ShaderNodeNewGeometry")
    no = nd.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 160; no.inputs["Detail"].default_value = 3; L.new(ge.outputs["Position"], no.inputs["Vector"]); cr = nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .32, .66; cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (.19, .15, .105, 1), (.47, .395, .30, 1); L.new(no.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"]); bp = nd.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .012; bp.inputs["Strength"].default_value = .7; L.new(no.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); haze(m, b.outputs[0]); obj(gem.shade(v, gem.quads(420, 900), np.array([0, 0, -99.])), m, "sand")
    # open water behind, with slanting shafts of light
    m = bpy.data.materials.new("water"); nd, L = nodes(m); ge = nd.new("ShaderNodeNewGeometry"); mp = nd.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, math.radians(17), 0); mp.inputs["Scale"].default_value = (.62, .0, .018); L.new(ge.outputs["Position"], mp.inputs["Vector"]); no = nd.new("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 3; L.new(mp.outputs[0], no.inputs["Vector"]); clock.append((no.inputs["W"], .22))
    sp = nd.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0]); mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0, 13; L.new(sp.outputs["Z"], mr.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (*HAZE, 1); e[1].color = (.10, .40, .45, 1); e.new(.35).color = (.012, .105, .140, 1)
    st = nd.new("ShaderNodeMapRange"); st.interpolation_type = "SMOOTHSTEP"; st.inputs["From Min"].default_value, st.inputs["From Max"].default_value, st.inputs["To Min"].default_value, st.inputs["To Max"].default_value = .44, .70, 0, 1; L.new(no.outputs[0], st.inputs[0]); q = nd.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; q.inputs[2].default_value = .85; L.new(st.outputs[0], q.inputs[0]); L.new(mr.outputs[0], q.inputs[1]); em = nd.new("ShaderNodeEmission"); L.new(r.outputs[0], em.inputs[0]); L.new(q.outputs[0], em.inputs[1]); L.new(em.outputs[0], nd["Material Output"].inputs[0]); w_ = obj((np.array([[-30, 23, -3], [30, 23, -3], [30, 23, 30], [-30, 23, 30.]]), np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0., -1, 0], (4, 1))), m, "water"); w_.visible_diffuse = w_.visible_glossy = False
    # the sun through the moving surface
    l = bpy.data.lights.new("sun", "SPOT"); l.energy = 15500; l.spot_size = math.radians(62); l.spot_blend = .6; l.shadow_soft_size = .035; l.color = (1, .95, .84); so = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(so); so.location = (-8.0, 1.5, 9.5); so.rotation_euler = (Vector((0, .8, 0)) - so.location).to_track_quat("-Z", "Y").to_euler(); nd, L = nodes(l); tc = nd.new("ShaderNodeTexCoord"); c, W = caustics(nd, L, tc.outputs["Normal"], 19.0, (.08, .75)); clock += [(x, 1.15) for x in W]; q = nd.new("ShaderNodeMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = 1.7; q.inputs[2].default_value = .24; L.new(c, q.inputs[0]); mx = nd.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = .16; L.new(q.outputs[0], mx.inputs[0]); L.new(mx.outputs[0], nd["Emission"].inputs["Strength"])
    for a in (area((-3.6, -5.4, 4.6), (0, 0, 1), .9, 190, (1, .95, .88), sy=4.2), area((4.4, 1.6, 4.2), (0, 0, 1), 1.0, 150, (.70, .95, 1), sy=3.2), area((3.0, -6.5, 1.8), (0, 0, 1), .35, 45, (1, .97, .92), sy=3.6)):
        a.visible_camera = False
    return s, clock


def coral(rng, root, size, mat):
    """Branching coral, for the soft shapes behind."""
    cu = bpy.data.curves.new("coral", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .075 * size; cu.bevel_resolution = 3; cu.use_fill_caps = True; cu.materials.append(mat)
    def grow(p, d, l, r, k):
        q = [p]
        for _ in range(4):
            d = d + rng.normal(0, .16, 3) + [0, 0, .10]; d /= np.linalg.norm(d); q.append(q[-1] + d * l / 4)
        s = cu.splines.new("NURBS"); s.points.add(4); s.use_endpoint_u = True; s.order_u = 4
        for a, b, u in zip(s.points, q, np.linspace(1, .78, 5)):
            a.co = (*b, 1); a.radius = r * u
        if k:
            for _ in range(2 + (rng.random() < .55)):
                grow(q[-1], d + rng.normal(0, .55, 3) * [1, .7, .5], l * rng.uniform(.66, .9), r * .76, k - 1)
    for _ in range(3):
        grow(np.zeros(3), np.array([rng.normal(0, .5), rng.normal(0, .3), 1.]), .62 * size, 1., 4)
    o = bpy.data.objects.new("coral", cu); bpy.context.collection.objects.link(o); o.location = root; return o


def bubble_mat():
    m = bpy.data.materials.new("bubble"); nd, L = nodes(m); lw = nd.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .22; g = nd.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = 0; g.inputs[0].default_value = (.95, 1, 1, 1); t = nd.new("ShaderNodeBsdfTransparent"); mx = nd.new("ShaderNodeMixShader"); ad = nd.new("ShaderNodeMath"); ad.operation = "MAXIMUM"; ad.inputs[1].default_value = .07; L.new(lw.outputs["Fresnel"], ad.inputs[0]); L.new(ad.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], nd["Material Output"].inputs[0]); return m


class Swarm:
    """Many little spheres that share one mesh: bubbles, sand grains, drifting specks."""
    def __init__(self, n, mat, seg=14):
        o = obj(gem.ball(1, seg), mat, "sw"); self.o = [o] + [bpy.data.objects.new("sw", o.data) for _ in range(n - 1)]; [bpy.context.collection.objects.link(x) for x in self.o[1:]]

    def put(self, P, r):
        for o, p, k in zip(self.o, P, r):
            o.hide_render = bool(k < 1e-4); o.location = p; o.scale = (k, k, k)


def main():
    out, w, h, n = sys.argv[1], *map(int, sys.argv[2:5]); os.makedirs(out, exist_ok=True); s, clock = world(w, h, n); s.render.use_persistent_data = True; rng = np.random.default_rng(5)
    G, X = gold(.05, WARM), crystal(); C = cam((0, -9, 2), (0, 0, 1), 74); conch = load("conch_gold", G); st = []
    for i in range(2):
        r = bpy.data.objects.new("stud", None); bpy.context.collection.objects.link(r)
        if i == 0:
            a, b = load("ocean_gold", G), load("ocean_stones", X)
        else:
            a, b = (bpy.data.objects.new("c", q.data) for q in st[0][1:]); [bpy.context.collection.objects.link(q) for q in (a, b)]
        a.parent = b.parent = r; st.append((r, a, b))
    cm = [flat(c, .75, .2) for c in ((.90, .52, .46), (.92, .80, .70), (.80, .40, .42))]
    for m in cm:
        haze(m, m.node_tree.nodes["Principled BSDF"].outputs[0])
    for x, y, k, j in ((-3.4, 6.2, 1.3, 0), (-2.5, 7.6, 1.05, 1), (3.7, 6.4, 1.22, 1), (3.0, 8.4, 1.0, 2), (-4.6, 9.5, 2.2, 2), (5.6, 10, 2.0, 0)):
        coral(rng, (x, y, float(bed(x, y)) - .05), k, cm[j])
    bub, gr, spk = Swarm(46, bubble_mat(), 20), Swarm(900, flat((.50, .42, .315), .95), 10), Swarm(90, flat((.75, .95, .95), .5), 6)
    for o in bub.o + spk.o + gr.o:
        o.visible_glossy = o.visible_shadow = False  # mirrored in the gold they look like scratches
    U = rng.uniform(0, 1, (46, 6)); rng.uniform(0, 1, (260, 5)); V = np.random.default_rng(21).uniform(0, 1, (900, 5)); Q = rng.uniform(0, 1, (90, 5)); mix = lambda a, b, u: Vector(a).lerp(Vector(b), u)  # noqa: E731
    seat = lambda R, v: -min((R.to_3x3() @ Vector(a)).z for a in v)  # noqa: E731
    zc = np.load(os.path.join(HERE, "meshes", "conch_gold.npz"))["v"][::11]; zs = np.load(os.path.join(HERE, "meshes", "ocean_gold.npz"))["v"][::11]; lie = rz(-10) @ rx(71) @ Matrix.Scale(.92, 4); zr = seat(lie, zc) - .10; pose = {}
    for nm, L_ in (("studs", ((-.52, -.45, 12, 4), (.62, .20, -15, -8))), ("end", ((-.88, -1.0, 16, 4), (.88, -.95, -16, -8)))):
        k = .36 if nm == "studs" else .27
        pose[nm] = [(x, y, float(bed(x, y)) + seat(rz(yaw) @ rx(60) @ rz(roll) @ Matrix.Scale(k, 4), zs) - .05, yaw, roll, k) for x, y, yaw, roll in L_]
    for i in frames(sys.argv[5:]):
        dst = os.path.join(out, f"{i:04d}.png")
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:
            continue
        t = i / FPS; name = next(k for k, (a, b) in CUT.items() if a <= t < b); a, b = CUT[name]; p = (t - a) / (b - a); stud = name.startswith("studs")
        for c, sp in clock:
            c.default_value = 7 + sp * t
        conch.hide_render = stud
        for r in st:
            for o in r[1:]:
                o.hide_render = name in ("open", "macro")
        # the ring sinks, sways, and settles
        fall = 1 - min(1, t / LAND) if name == "open" else 0; off = 1.30 * fall ** 1.12; q = max(0, t - LAND); rock = 2.4 * math.exp(-2.6 * q) * math.sin(7 * q) if name == "open" and q else 0; rx0 = .20
        conch.matrix_world = Matrix.Translation((rx0 + .14 * math.sin(2.6 * fall), .10, zr + off)) @ rz(20 * fall ** 1.3) @ ry(-15 * fall * math.cos(2.2 * fall) + rock) @ rx(20 * fall) @ lie
        # sand lifts where something lands
        hits = [(LAND - .06, (rx0 + .05, -.15), 1.0)] if name == "open" else ([(4.7 + 1.02, (-.52, -.60), .55), (4.7 + 1.16, (.62, .05), .55)] if name == "studs" else []); P, R = [], []
        for j, (u0, u1, u2, u3, u4) in enumerate(V):
            if not hits:
                P.append((0, 0, -9)); R.append(0); continue
            T, c, k = hits[j % len(hits)]; q = t - T
            if q <= 0 or q > 2.6:
                P.append((0, 0, -9)); R.append(0); continue
            an = u0 * 2 * math.pi; sp_ = k * (.12 + 1.15 * u1 ** 1.3); d = .12 * k + sp_ * .42 * (1 - math.exp(-2.4 * q)); z = k * (.75 + .9 * u2) * .55 * q * math.exp(-1.7 * q) * (1.35 - u1); x, y = c[0] + d * math.cos(an), c[1] + d * math.sin(an); P.append((x, y, float(bed(x, y)) + z)); R.append((.0022 + .0050 * u3 ** 2.2) * min(1, q / .08) * (1 - soft(q, 1.5, 2.6)))
        gr.put(P, R); P, R = [], []
        for u0, u1, u2, u3, u4, u5 in U:  # bubbles: a trail from the ring as it falls, then a few loose ones
            if name == "open" and u5 < .72:
                T = LAND * 1.12 * u0 - .75; q = t - T; f0 = 1 - min(1, max(0, T) / LAND); z0 = zr + 1.30 * max(0, 1 - T / LAND) ** 1.12 + .35 * (u3 - .3); z = z0 + 1.15 * q + .25 * q * q; on = 0 < q
                P.append((rx0 + (u1 - .5) * 1.3 + .05 * math.sin(6 * q + 9 * u4), .05 + (u2 - .5) * .9, z)); R.append((.014 + .042 * u4 ** 2.4) * min(1, q / .12) if on else 0)
            else:
                z = (u0 * 6 + .55 * t * (1 + u4)) % 6; P.append(((u1 - .5) * 5.2 + .06 * math.sin(3 * t + 9 * u2), -1.8 + 6 * u2, z)); R.append(.012 + .034 * u4 ** 2)
        bub.put(P, R); spk.put([((a - .5) * 6 + .15 * math.sin(.7 * t + 9 * c), -4 + 9 * b, .1 + 4.6 * ((c + .012 * t * (1 + d)) % 1)) for a, b, c, d, e in Q], [.003 + .006 * e ** 2 for *_, e in Q])
        for k, r in enumerate(st):
            x0, y0, z0, yaw, roll, sc = pose["end" if name == "end" else "studs"][k]; q = t - CUT["studs"][0]; fly = 0 if name == "end" else 1 - soft(q, -.75 + .14 * k, 1.12 + .14 * k)
            r[0].matrix_world = Matrix.Translation((x0 + (.20 - .40 * k) * fly * math.sin(3 * fly + k), y0 + .3 * fly, z0 + 1.55 * fly)) @ rz(yaw + 55 * fly * (1 - 2 * k)) @ rx(60 + 24 * fly) @ rz(roll + (46 - 92 * k) * fly) @ Matrix.Scale(sc, 4)
        if name == "open":
            u = soft(t, -1.2, 3.6); aim(C, mix((-1.1, -9.3, 1.75), (.35, -8.5, 2.55), u), mix((.05, 0, 1.22), (.03, 0, 1.06), u), 70, (rx0, -.35, zr + off + .1), 2.0)
        elif name == "macro":
            aim(C, mix((-1.7, -4.4, 1.75), (-.7, -4.5, 2.0), p), mix((.10, 0, .86), (.18, 0, .92), p), 84, (rx0, -.45, .95), 2.6)
        elif name == "studs":
            aim(C, mix((-.9, -8.8, 2.3), (.2, -8.1, 2.2), soft(p)), (.05, 0, .92), 66, (-.2, -.45, .7), 2.2)
        elif name == "studs_macro":
            aim(C, mix((-1.45, -3.5, 1.65), (-.65, -3.6, 1.75), p), mix((-.50, -.4, .60), (-.40, -.4, .62), p), 88, (-.52, -.58, .62), 3.2)
        else:
            aim(C, mix((-.7, -11.4, 2.6), (-.35, -10.9, 2.5), p), (.03, 0, 1.50), 70, (0, -.6, .7), 1.8)
        s.render.filepath = dst + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(dst + ".part.png", dst); print("FRAME", i, flush=True)


if __name__ == "__main__":
    main()
