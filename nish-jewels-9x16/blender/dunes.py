"""Liquid Gold's world: moonlit dunes raked with fine flowing lines, the two rings, and window light. python dunes.py out.png w h samples [shot]"""
import sys, os, math, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; from mathutils import Matrix; from common import *
s = None
N = lambda x, y, m, sx, sy, a: a * np.exp(-(((x - m[0]) / sx) ** 2 + ((y - m[1]) / sy) ** 2))  # noqa: E731


def height(x, y):
    z = .10 * np.sin(.55 * x + .35 * y) + .08 * np.sin(-.38 * x + .8 * y + 1)
    for m, sx, sy, a in (((-3.2, 4.2), 3.6, 1.5, 1.25), ((4.6, 6.0), 2.4, 1.6, 1.9), ((-1.5, 13), 3.2, 2, 2.0), ((-7.5, 15), 4, 2.5, 3.2),
                         ((8, 14), 4, 2, 2.6), ((3.6, -5.6), 2.6, .8, 1.75), ((-3.4, -4.4), 2.4, .8, .75), ((2, 22), 6, 3, 2.2)):
        z = z + N(x, y, m, sx, sy, a)
    return z


def ground():
    u = np.linspace(-1, 1, 620); v = np.linspace(0, 1, 820)
    X = np.sign(u) * np.abs(u) ** 1.7 * 26; Y = -6 + 40 * v ** 1.9
    X, Y = np.meshgrid(X, Y); Z = height(X, Y); r = np.hypot(X, Y - .45)
    z0 = height(np.array(0.), np.array(0.)); k = np.exp(-(r / 1.5) ** 2); Z = Z * (1 - k) + z0 * k  # a level bed for the ring
    flow = (Y * 1.0 + .55 * np.sin(.7 * X + .4) + .9 * Z + .28 * np.sin(1.3 * X - .6 * Y)) ; c = np.exp(-(r / 2.1) ** 2)
    ph = flow * (1 - c) + r * 1.15 * c
    m, k_ = X.shape; idx = np.arange(m * k_).reshape(m, k_)
    F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new("g"); me.from_pydata(np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [], F.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); at = me.attributes.new("ph", "FLOAT", "POINT"); at.data.foreach_set("value", ph.ravel().astype(np.float32))
    o = bpy.data.objects.new("g", me); bpy.context.collection.objects.link(o); return o, float(z0)


def ground_mat():
    m = bpy.data.materials.new("sand"); m.use_nodes = True; t = m.node_tree; N_, L = t.nodes, t.links; b = N_["Principled BSDF"]
    b.inputs["Base Color"].default_value = (.050, .056, .068, 1); b.inputs["Roughness"].default_value = .62; b.inputs["Sheen Weight"].default_value = .25
    a = N_.new("ShaderNodeAttribute"); a.attribute_name = "ph"
    mu = N_.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 2 * math.pi / .135; L.new(a.outputs["Fac"], mu.inputs[0])
    si = N_.new("ShaderNodeMath"); si.operation = "SINE"; L.new(mu.outputs[0], si.inputs[0])
    ge = N_.new("ShaderNodeNewGeometry"); no = N_.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 55; no.inputs["Detail"].default_value = 6; L.new(ge.outputs["Position"], no.inputs["Vector"])
    b1 = N_.new("ShaderNodeBump"); b1.inputs["Distance"].default_value = .020; b1.inputs["Strength"].default_value = .75; L.new(si.outputs[0], b1.inputs["Height"])
    b2 = N_.new("ShaderNodeBump"); b2.inputs["Distance"].default_value = .012; b2.inputs["Strength"].default_value = .55; L.new(no.outputs[0], b2.inputs["Height"]); L.new(b1.outputs[0], b2.inputs["Normal"]); L.new(b2.outputs[0], b.inputs["Normal"])
    cd = N_.new("ShaderNodeCameraData"); mr = N_.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 13; mr.inputs["From Max"].default_value = 40; mr.interpolation_type = "SMOOTHSTEP"; L.new(cd.outputs["View Distance"], mr.inputs[0])
    em = N_.new("ShaderNodeEmission"); em.inputs[0].default_value = (.040, .062, .082, 1); em.inputs[1].default_value = 1
    fd = N_.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value = 11; fd.inputs["From Max"].default_value = 19; fd.inputs["To Min"].default_value = .75; fd.inputs["To Max"].default_value = .0; L.new(cd.outputs["View Distance"], fd.inputs[0]); L.new(fd.outputs[0], b1.inputs["Strength"])
    mx = N_.new("ShaderNodeMixShader"); L.new(mr.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N_["Material Output"].inputs[0]); return m


def sky():
    t = s.world.node_tree; N_, L = t.nodes, t.links; g = N_.new("ShaderNodeTexCoord"); sp = N_.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Generated"], sp.inputs[0])
    r = N_.new("ShaderNodeValToRGB"); mr = N_.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = .6; L.new(sp.outputs["X"], mr.inputs[0]); L.new(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].color = (.006, .008, .010, 1); e[1].color = (.050, .076, .096, 1); q = e.new(.55); q.color = (.020, .029, .039, 1)
    gd = N_.new("ShaderNodeVectorMath"); gd.operation = "DOT_PRODUCT"; gd.inputs[1].default_value = Vector((.17, 1, .045)).normalized(); L.new(g.outputs["Generated"], gd.inputs[0])
    gm = N_.new("ShaderNodeMapRange"); gm.interpolation_type = "SMOOTHERSTEP"; gm.inputs["From Min"].default_value = .90; gm.inputs["To Max"].default_value = 1; L.new(gd.outputs["Value"], gm.inputs[0])
    gx = N_.new("ShaderNodeMixRGB"); gx.blend_type = "ADD"; gx.inputs[2].default_value = (.020, .032, .041, 1); L.new(gm.outputs[0], gx.inputs[0]); L.new(r.outputs[0], gx.inputs[1])
    L.new(gx.outputs[0], N_["Background"].inputs[0]); N_["Background"].inputs[1].default_value = 1
    # what the gold sees instead of the blue sky: a warm studio gradient, bright overhead, dark at the horizon
    b2 = N_.new("ShaderNodeBackground"); r2 = N_.new("ShaderNodeValToRGB"); m2 = N_.new("ShaderNodeMapRange"); m2.inputs["From Min"].default_value = -1; L.new(sp.outputs["Z"], m2.inputs[0]); L.new(m2.outputs[0], r2.inputs[0])
    e = r2.color_ramp.elements; e[0].color = (.02, .013, .009, 1); e[1].color = (.62, .54, .45, 1)
    for p_, c_ in ((.50, (.035, .025, .02, 1)), (.60, (.13, .10, .08, 1)), (.72, (.46, .39, .32, 1)), (.84, (.32, .27, .22, 1))):
        e.new(p_).color = c_
    L.new(r2.outputs[0], b2.inputs[0]); lp = N_.new("ShaderNodeLightPath"); mx = N_.new("ShaderNodeMixShader")
    L.new(lp.outputs["Is Glossy Ray"], mx.inputs[0]); L.new(N_["Background"].outputs[0], mx.inputs[1]); L.new(b2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N_["World Output"].inputs[0])


MUSE, DUO = ("sculpt_muse", 1.0, 21.5, 40), ("duo_dore", 1.12, -3, 32)  # piece, size, and the angle its photo was taken from
V = dict(hero=(MUSE, (0, -11.5, 2.7), (0, 0, 1.3), 74, 3.2), macro=(MUSE, (-1.6, -4.8, 1.9), (-.05, 0, 1.05), 80, 2.4),
         duo=(DUO, (.6, -11.5, 2.9), (0, 0, 1.2), 74, 3.2), duo_macro=(DUO, (1.5, -5.2, 2.6), (.05, 0, 1.45), 80, 2.4))


def world(w, h, n):
    """Dunes, sky and lights. Returns the bed's height and the slats' handle (slide it to sweep the light)."""
    global s
    s = reset(w, h, n); s.cycles.max_bounces = 8; s.cycles.caustics_reflective = True; s.cycles.blur_glossy = .3; s.cycles.sample_clamp_indirect = 6
    g, z0 = ground(); g.data.materials.append(ground_mat()); sky(); c = Vector((0, 0, z0 + .9))
    area((8, 10, 3.6), c, 2.2, 1900, (.66, .83, 1.0))                 # the moon, low and behind right: rims every ridge

    def card(loc, sx, sy, glow, color):
        """A soft panel only the gold sees, so the ring glows and the sand stays dark."""
        o = area(loc, c, sx, glow * math.pi * sx * sy, color, sy=sy); o.visible_diffuse = False; return o
    card((-1.0, -8.5, 9.5), 7, 5, .85, (1.0, .95, .88)); card((-8.5, -3.5, 3.2), 2.2, 7, 1.7, (1.0, .92, .82)); card((7.5, -5.0, 2.6), 1.0, 6, 1.3, (.80, .90, 1.0))
    card((0, -9.5, 1.4), 9, 1.3, .16, (.95, .85, .75))
    # window light: one hard warm lamp behind slats, thrown across the sand and the ring
    L0, T0 = Vector((-13, 4.5, 6.2)), Vector((.3, -.4, z0 + .5)); q = (T0 - L0).to_track_quat("-Z", "Y")
    l = bpy.data.lights.new("sun", "SPOT"); l.energy = 58000; l.color = (1.0, .80, .56); l.shadow_soft_size = .06; l.spot_size = math.radians(42); l.spot_blend = .3
    o = bpy.data.objects.new("sun", l); bpy.context.collection.objects.link(o); o.location = L0; o.rotation_euler = q.to_euler(); o.visible_glossy = False
    bk = bpy.data.materials.new("blk"); bk.use_nodes = True; bk.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
    M0 = L0 + (T0 - L0) * .30; ux, uy = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); vs, fs = [], []
    edges = [-6, -1.02, -.80, -.46, -.36, -.10, .16, .30, .40, .78, .92, 6]  # solid, gap, solid, gap ...
    for i in range(0, len(edges), 2):
        e0, e1 = edges[i], edges[i + 1]; ce = M0 + uy * (e0 + e1) / 2; hw = (e1 - e0) / 2; fs.append(tuple(range(len(vs), len(vs) + 4)))
        vs += [ce + ux * a_ * 4 + uy * b_ * hw for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me = bpy.data.meshes.new("slats"); me.from_pydata(vs, [], fs); k = bpy.data.objects.new("slats", me); me.materials.append(bk); bpy.context.collection.objects.link(k); k.visible_camera = False; k.visible_glossy = False
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .25
    return z0, lambda off: setattr(k, "location", uy * off)


def stand(shot, z0):
    """How a shot's ring stands on the sand: its photo's angle, turned to that shot's camera. Rotation, position, size."""
    (piece, size, az, el), loc, to, lens, fs = V[shot]; a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.sin(e), math.cos(a) * math.cos(e)))
    x = Vector((0, 1, 0)).cross(d).normalized(); A = Matrix((x, d.cross(x), d)).transposed()
    f = Vector((loc[0], loc[1], 0)).normalized(); f = (f + Vector((0, 0, .10))).normalized(); x2 = Vector((0, 0, 1)).cross(f).normalized(); B = Matrix((x2, f.cross(x2), f)).transposed()
    R = B @ A.transposed(); P = np.load(os.path.join(HERE, "meshes", piece + ".npz"))["v"] * size @ np.array(R).T
    foot = P[P[:, 2] < P[:, 2].min() + .12, 1].mean()  # what touches the sand sits on the middle of the bed
    return R, Vector((-(P[:, 0].min() + P[:, 0].max()) / 2, -.75 * foot, z0 - P[:, 2].min() - .11)), size


def view(shot, z0, move=(0, 0, 0)):
    """The shot's camera, moved by an offset."""
    _, loc, to, lens, fs = V[shot]; loc, to = Vector(loc) + Vector(move), Vector(to) + Vector((0, 0, z0)); return cam(loc, to, lens, focus=(loc - Vector((0, -.2, z0 + 1))).length, f=fs)


if __name__ == "__main__":
    out, w, h, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); shot = sys.argv[5] if len(sys.argv) > 5 else "hero"
    z0, sweep = world(w, h, n); R, T, size = stand(shot, z0); ring = load(V[shot][0][0], gold(.055)); ring.matrix_world = Matrix.Translation(T) @ R.to_4x4() @ Matrix.Scale(size, 4); view(shot, z0)
    s.render.filepath = out; bpy.ops.render.render(write_still=True)
