"""Celestial, 9 seconds at 30 fps. python celestial.py outdir w h samples frames...
A sun climbs over a moonlit horizon and slips into the open heart of the Soleil Radiance Hoop; two Astra Hoops turn like moons past a planet; then all together."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "_lib")]
if "--" in sys.argv:
    sys.argv = sys.argv[sys.argv.index("--"):]
import numpy as np, bpy
from mathutils import Matrix, Vector
from scipy.ndimage import gaussian_filter
from common import *
import gem
from bloom import obj, flat, aim, frames, soft, rx, ry, rz, FPS, DUR
from tide import nodes, Swarm
CUT = dict(open=(0, 3.6), macro=(3.6, 4.7), astra=(4.7, 6.6), astra_macro=(6.6, 7.6), end=(7.6, 9.0))
WARM = (1.0, .68, .20); MEET = 1.9


def ground():
    """A small moon's surface: it curves away, with craters and fine dust. Returns the mesh and a height lookup."""
    n = 760; x = np.linspace(-9, 9, n); y = np.linspace(-7, 15, n); X, Y = np.meshgrid(x, y, indexing="ij"); rng = np.random.default_rng(11); z = -(X ** 2 + (Y - 1) ** 2) / 34
    for s, a in ((60, .26), (22, .085), (8, .022), (2.5, .0055)):
        q = gaussian_filter(rng.normal(0, 1, (n, n)), s, mode="wrap"); z += a * q / q.std() * .55
    for _ in range(230):
        r = .07 + .95 * rng.random() ** 5; c = rng.uniform((-8, -5), (8, 13)); d = np.hypot(X - c[0], Y - c[1]) / r; z += r * (np.where(d < 1, .30 * (d ** 2 - 1) + .0, 0) * .55 + .075 * np.exp(-((d - 1.02) / .22) ** 2))
    v = np.stack([X, Y, z], 2).reshape(-1, 3); return gem.shade(v, gem.quads(n, n), np.array([0, 0, -99.])), lambda a, b: float(z[int(np.clip((a + 9) / 18 * (n - 1), 0, n - 1)), int(np.clip((b + 7) / 22 * (n - 1), 0, n - 1))])


def emit(name, build):
    m = bpy.data.materials.new(name); nd, L = nodes(m); em = nd.new("ShaderNodeEmission"); build(nd, L, em, nd["Material Output"]); return m


def world(w, h, n):
    s = reset(w, h, n); s.cycles.max_bounces = 14; s.cycles.transmission_bounces = 10; s.cycles.transparent_max_bounces = 16; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 8; s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .1
    nd, L = s.world.node_tree.nodes, s.world.node_tree.links; tc = nd.new("ShaderNodeTexCoord"); sp = nd.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; L.new(sp.outputs["Z"], mr.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    e[0].position, e[0].color = 0, (.16, .11, .10, 1); e[1].position, e[1].color = 1, (.95, .86, .80, 1); e.new(.44).color = (.11, .070, .075, 1); e.new(.52).color = (.030, .018, .028, 1); e.new(.66).color = (.12, .075, .095, 1); e.new(.80).color = (.55, .44, .42, 1); L.new(r.outputs[0], nd["Background"].inputs[0]); nd["Background"].inputs[1].default_value = .62
    # the ground
    m = bpy.data.materials.new("dust"); nd, L = nodes(m); b = nd["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; ge = nd.new("ShaderNodeNewGeometry"); a, c = nd.new("ShaderNodeTexNoise"), nd.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 1.6; a.inputs["Detail"].default_value = 8; c.inputs["Scale"].default_value = 70; c.inputs["Detail"].default_value = 5; [L.new(ge.outputs["Position"], q.inputs["Vector"]) for q in (a, c)]
    cr = nd.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .34, .68; cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (.165, .115, .125, 1), (.38, .29, .29, 1); L.new(a.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs["Base Color"]); bp = nd.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .02; bp.inputs["Strength"].default_value = .75; L.new(c.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); g, hgt = ground(); obj(g, m, "ground")
    # the night, plum to indigo, with a faint drift of cloud
    def sky(nd, L, em, out):
        ge = nd.new("ShaderNodeNewGeometry"); sp = nd.new("ShaderNodeSeparateXYZ"); L.new(ge.outputs["Position"], sp.inputs[0]); mr = nd.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -3, 17; L.new(sp.outputs["Z"], mr.inputs[0]); r = nd.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.115, .030, .052, 1); e[1].color = (.010, .009, .030, 1); e.new(.28).color = (.060, .016, .040, 1); e.new(.60).color = (.022, .011, .036, 1)
        mp = nd.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, .6, 0); mp.inputs["Scale"].default_value = (.10, 1, .24); L.new(ge.outputs["Position"], mp.inputs[0]); no = nd.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 9; no.inputs["Roughness"].default_value = .58; no.inputs["Distortion"].default_value = .5; L.new(mp.outputs[0], no.inputs["Vector"]); q = nd.new("ShaderNodeMapRange"); q.interpolation_type = "SMOOTHSTEP"; q.inputs["From Min"].default_value, q.inputs["From Max"].default_value = .46, .78; L.new(no.outputs[0], q.inputs[0]); mx = nd.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(q.outputs[0], mx.inputs[0]); L.new(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.20, .075, .115, 1); L.new(mx.outputs[2], em.inputs[0]); em.inputs[1].default_value = 1.0; L.new(em.outputs[0], out.inputs[0])
    q = obj((np.array([[-30, 27, -9], [30, 27, -9], [30, 27, 30], [-30, 27, 30.]]), np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0., -1, 0], (4, 1))), emit("sky", sky), "sky"); q.visible_diffuse = q.visible_glossy = False
    # the sun: a soft disc with its glow, added over what is behind it
    def glow(nd, L, em, out):
        tc = nd.new("ShaderNodeTexCoord"); ln = nd.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(tc.outputs["Object"], ln.inputs[0]); d = nd.new("ShaderNodeMapRange"); d.interpolation_type = "SMOOTHSTEP"; d.inputs["From Min"].default_value, d.inputs["From Max"].default_value, d.inputs["To Min"].default_value, d.inputs["To Max"].default_value = .30, .93, 3.4, 0; L.new(ln.outputs["Value"], d.inputs[0])
        x = nd.new("ShaderNodeMath"); x.operation = "MULTIPLY"; x.inputs[1].default_value = -1.05; L.new(ln.outputs["Value"], x.inputs[0]); y = nd.new("ShaderNodeMath"); y.operation = "EXPONENT"; L.new(x.outputs[0], y.inputs[0]); f = nd.new("ShaderNodeMapRange"); f.inputs["From Min"].default_value, f.inputs["From Max"].default_value, f.inputs["To Min"].default_value, f.inputs["To Max"].default_value = 3.0, 6.8, 1, 0; f.interpolation_type = "SMOOTHSTEP"; L.new(ln.outputs["Value"], f.inputs[0]); z = nd.new("ShaderNodeMath"); z.operation = "MULTIPLY"; L.new(y.outputs[0], z.inputs[0]); L.new(f.outputs[0], z.inputs[1]); z2 = nd.new("ShaderNodeMath"); z2.name = "halo"; z2.operation = "MULTIPLY_ADD"; z2.inputs[1].default_value = 1.6; L.new(z.outputs[0], z2.inputs[0]); L.new(d.outputs[0], z2.inputs[2])
        em.inputs[0].default_value = (1, .56, .22, 1); L.new(z2.outputs[0], em.inputs[1]); t = nd.new("ShaderNodeBsdfTransparent"); ad = nd.new("ShaderNodeAddShader"); L.new(em.outputs[0], ad.inputs[0]); L.new(t.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs[0])
    sun = obj((np.array([[-7, 0, -7], [7, 0, -7], [7, 0, 7], [-7, 0, 7.]]), np.array([[0, 1, 2], [0, 2, 3]]), np.tile([0., -1, 0], (4, 1))), emit("glow", glow), "sunball"); sun.visible_shadow = False
    # a planet, softly banded
    m = bpy.data.materials.new("planet"); nd, L = nodes(m); b = nd["Principled BSDF"]; b.inputs["Roughness"].default_value = .8; tc = nd.new("ShaderNodeTexCoord"); mp = nd.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (.3, .42, 0); mp.inputs["Scale"].default_value = (.16, .16, 1.25); L.new(tc.outputs["Object"], mp.inputs[0]); no = nd.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.5; no.inputs["Detail"].default_value = 9; no.inputs["Distortion"].default_value = .7; L.new(mp.outputs[0], no.inputs["Vector"]); r = nd.new("ShaderNodeValToRGB"); L.new(no.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .30, (.16, .035, .055, 1); e[1].position, e[1].color = .72, (.86, .62, .56, 1); e.new(.46).color = (.42, .15, .16, 1); e.new(.58).color = (.70, .38, .33, 1); L.new(r.outputs[0], b.inputs["Base Color"]); planet = obj(gem.ball(3.3, 128), m, "planet"); planet.location = (2.3, 19, 1.9); planet.visible_shadow = False
    l = bpy.data.lights.new("side", "SPOT"); l.energy = 52000; l.spot_size = math.radians(40); l.color = (1, .86, .76); l.shadow_soft_size = .3; so = bpy.data.objects.new("side", l); bpy.context.collection.objects.link(so); so.location = (-17, 8, 14); so.rotation_euler = (Vector((2.2, 19, 6)) - so.location).to_track_quat("-Z", "Y").to_euler()
    # raking light for the ground, and strips for the metal
    l = bpy.data.lights.new("rake", "SPOT"); l.energy = 2600; l.spot_size = math.radians(75); l.spot_blend = .8; l.color = (1, .82, .70); l.shadow_soft_size = .12; so = bpy.data.objects.new("rake", l); bpy.context.collection.objects.link(so); so.location = (-9, 5, 4.6); so.rotation_euler = (Vector((0, 1.0, 0)) - so.location).to_track_quat("-Z", "Y").to_euler()
    strips = [area((-3.8, -5.2, 4.6), (0, 0, 2.2), .9, 230, (1, .95, .90), sy=4.4), area((4.6, 1.6, 4.6), (0, 0, 2.2), 1.0, 190, (.86, .80, 1), sy=3.4), area((3.0, -6.6, 2.4), (0, 0, 2), .35, 55, (1, .96, .92), sy=3.6), area((-1.5, -9.5, 7.5), (0, 0, 2), 3.6, 330, (1, .93, .88), sy=2.6)]; sweep = area((-6, -4.5, 3), (0, 0, 2.2), .30, 210, (1, .97, .93), sy=5); back = area((0, 5.5, 3.4), (0, 0, 2.4), 2.2, 200, (1, .66, .34), sy=2.2)
    for a in strips + [sweep, back]:
        a.visible_camera = False
    return s, hgt, sun, planet, sweep, back


def main():
    out, w, h, n = sys.argv[1], *map(int, sys.argv[2:5]); os.makedirs(out, exist_ok=True); s, hgt, sun, planet, sweep, back = world(w, h, n); s.render.use_persistent_data = True; rng = np.random.default_rng(5); mix = lambda a, b, u: Vector(a).lerp(Vector(b), u)  # noqa: E731
    G, X = gold(.05, WARM), crystal(); C = cam((0, -9, 2), (0, 0, 1), 74); link = bpy.context.collection.objects.link
    sol = [load("soleil_sun", G), load("soleil_hoop", G), load("soleil_ring", G), load("soleil_stones", X)]; A = [[load("astra_gold", G), load("astra_stones", X)]]; A.append([bpy.data.objects.new("a", q.data) for q in A[0]]); [link(q) for q in A[1]]
    def starry(nd, L, em, out):
        em.inputs[0].default_value = (1, .90, .80, 1); em.inputs[1].default_value = 9; L.new(em.outputs[0], out.inputs[0])
    st = Swarm(300, emit("star", starry), 8); Q = rng.uniform(0, 1, (300, 6)); P = [((a - .5) * 22, 15 + 10 * b, -2 + 17 * c) if e < .9 else ((a - .5) * 9, 4 + 5 * b, .8 + 7 * c) for a, b, c, d, e, f in Q]
    dust = Swarm(70, flat((.95, .80, .62), .5), 6); D = rng.uniform(0, 1, (70, 6))
    for o in st.o + dust.o:
        o.visible_glossy = o.visible_diffuse = o.visible_shadow = False
    for i in frames(sys.argv[5:]):
        dst = os.path.join(out, f"{i:04d}.png")
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:
            continue
        t = i / FPS; name = next(k for k, (a, b) in CUT.items() if a <= t < b); a, b = CUT[name]; p = (t - a) / (b - a); moons = name.startswith("astra"); first = name in ("open", "macro")
        for o in sol:
            o.hide_render = moons
        for q in A[0] + A[1]:
            q.hide_render = first
        sun.hide_render = moons; planet.hide_render = not moons; fly = 0.
        # the Soleil hoop turns to face us as the sun arrives, swinging a little from the top of the hoop
        if name == "end":
            c0, k, yaw, sw = Vector((0, .3, 1.32)), .58, -14 + 20 * p, 0
        else:
            c0, k = Vector((0, 0, 2.55)), 1.0; u = soft(t, -1.3, MEET + .5); yaw = -46 * (1 - u) + 9 * soft(t, MEET, 4.8); sw = 2.6 * math.exp(-.55 * t) * math.sin(2.6 * t + 1.1)
        M = Matrix.Translation(c0) @ Matrix.Translation((0, 0, 3.4 * k)) @ ry(sw) @ Matrix.Translation((0, 0, -3.4 * k)) @ rz(yaw) @ rx(90) @ Matrix.Scale(k, 4); heart = M.translation.copy()
        for o in sol:
            o.matrix_world = M
        # the Astra hoops drift round each other
        for j, q in enumerate(A):
            if name == "end":
                v = (Vector((-1.00, -.2, 2.42)), Vector((1.02, -.2, 2.34)))[j]; v.z += .05 * math.sin(2.1 * t + 2 * j); T = Matrix.Translation(v) @ rz((8 + 8 * p, -24 + 8 * p)[j]) @ ry((-7, 8)[j]) @ rx(90) @ Matrix.Scale(.29, 4)
            else:
                g = math.radians(202 + 180 * j + 40 * (t - 4.7) / 1.9) if name == "astra" else math.radians(222 + 180 * j + 6 * p); v = Vector((.90 * math.cos(g), .75 * math.sin(g), 1.55 + (.42 if j else -.30) + .06 * math.sin(1.7 * t + 2 * j))); T = Matrix.Translation(v) @ rz((-16, 62)[j] + (14, -40)[j] * (t - 4.7) / 1.9) @ ry((-10, 13)[j]) @ rx(90 + (4, -7)[j]) @ Matrix.Scale(.445, 4)
            for o in q:
                o.matrix_world = T
        if name == "open":
            u = soft(t, -1.2, 3.6); aim(C, mix((-1.1, -16.6, 2.2), (.25, -15.3, 2.9), u), mix((.0, 0, 4.12), (0, 0, 4.04), u), 70, heart, 2.0)
        elif name == "macro":
            aim(C, mix((-1.5, -4.9, 2.2), (-.5, -5.0, 2.5), p), mix((-.50, 0, 2.34), (-.36, 0, 2.44), p), 84, tuple(heart + Vector((-.6, -.12, -.1))), 2.8)
        elif name == "astra":
            aim(C, mix((-.9, -10.7, 2.0), (.3, -10.0, 2.3), soft(p)), (.0, 0, 2.05), 66, tuple(A[0][0].matrix_world.translation + Vector((0, -.8, 0))), 2.0)
        elif name == "astra_macro":
            f = A[0][0].matrix_world.translation; aim(C, mix(tuple(f + Vector((1.3, -4.5, -.25))), tuple(f + Vector((.45, -4.6, .25))), p), mix(tuple(f + Vector((.10, 0, -.12))), tuple(f + Vector((.05, 0, -.02))), p), 88, tuple(f + Vector((0, -.86, 0))), 3.4)
        else:
            aim(C, mix((-.6, -12.6, 2.6), (-.2, -12.0, 2.5), p), (0, 0, 2.80), 70, (0, -.1, 1.7), 2.4)
        # the sun keeps to the line from the lens through the heart of the charm
        e = C.matrix_world.translation if C.matrix_world.translation.length > 0 else C.location; e = Vector(C.location); f = 2.2; far = e + (heart - e) * f; rise = 1 - soft(t, -.9, MEET) if first else 0; sun.location = far + Vector((-2.4 * rise, 0, -4.3 * rise ** 1.15)); sun.scale = (.86 * (1 if first else .62),) * 3; close = 1 - rise
        if name == "macro":
            sun.scale = (1.5,) * 3
        sun.data.materials[0].node_tree.nodes["halo"].inputs[1].default_value = (1.3 + .9 * close * (.92 + .08 * math.sin(2 * t))) * (.45 if name == "macro" else 1 if first else .8); back.data.energy = 40 + 330 * close ** 2
        z = ((t - 1.2) / 2.2 if name == "open" else p); sweep.location = (-5.5 + 11 * z, -5.2, 3.4)
        st.put(P, [(.012 + .030 * f_ ** 5) * (.75 + .25 * math.sin(3 * t + 40 * d)) * (1 if e_ < .9 else .55) * (.62 if name == "end" else 1) for *_, d, e_, f_ in Q])
        dust.put([((a - .5) * 6 + .10 * math.sin(.6 * t + 9 * c), -4 + 8 * b, .2 + 5 * ((c + .010 * t * (1 + d)) % 1)) for a, b, c, d, *_ in D], [.003 + .006 * q[5] ** 2 for q in D])
        s.render.filepath = dst + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(dst + ".part.png", dst); print("FRAME", i, flush=True)


if __name__ == "__main__":
    main()
