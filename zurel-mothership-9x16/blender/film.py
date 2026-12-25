"""blender -b --factory-startup --python film.py -- OUTDIR W H SAMPLES FRAMES...   (FRAMES: 12 or 0-1613). Skips frames that exist. One scene is built per shot."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; import aircraft as A, stage as G
from stage import smooth, strike
FPS, TOTAL = 30, 1614
SHOTS = [("radar", 0), ("reveal", 3.35), ("hero", 4.75), ("wing", 8.30), ("nose", 12.75), ("belly", 14.70), ("rack", 17.30), ("doors", 20.80), ("many", 22.40), ("cargo", 25.10), ("map", 27.45), ("signal", 28.85), ("flew", 31.10), ("wire", 36.55), ("net", 41.30), ("close", 47.65), ("one", 49.65), ("end", 53.80)]
rad = math.radians


# ------------------------------------------------------------------ camera
class Cam:
    def __init__(s, lens=40, f=None, clip=(.02, 2e4)):
        c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_start, c.clip_end = clip; s.c = c; s.o = add(bpy.data.objects.new("c", c)); kit.S.camera = s.o; c.dof.use_dof = f is not None; s.p = V((0, 0, 0))
        if f: c.dof.aperture_fstop = f
    def at(s, p, t, roll=0, shake=0.0, clock=0.0, lens=None, focus=None):
        p, t = V(p), V(t); j = V([noise.noise(V((clock * 1.7, k * 9.1, 3))) * .7 + noise.noise(V((clock * 5.3, k * 5.7, 8))) * .3 for k in range(3)]); d = (t - p).length; p = p + j * shake * .4; t = t + V((j.y, j.z, j.x)) * shake * d * .06; q = (t - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), rad(roll)); s.o.location = p; s.o.rotation_mode = "QUATERNION"; s.o.rotation_quaternion = q; s.p = p
        if lens: s.c.lens = lens
        if focus is not None: s.c.dof.focus_distance = focus if isinstance(focus, (int, float)) else (V(focus) - p).length
def path(u, *pts):   # smooth travel through points, u 0..1
    n = len(pts) - 1; u = min(.9999, max(0, u)) * n; i = int(u); f = u - i; g = [V(pts[max(0, min(n, i + k))]) for k in (-1, 0, 1, 2)]; return .5 * ((2 * g[1]) + (g[2] - g[0]) * f + (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3]) * f * f + (3 * g[1] - g[0] - 3 * g[2] + g[3]) * f ** 3)
def ease(u, k=.5): u = min(1, max(0, u)); return u * (1 - k) + k * u * u * (3 - 2 * u)
def area(p, t, size, e, col=(1, 1, 1), parent=None): l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = e; l.color = col; o = add(bpy.data.objects.new("a", l), parent); o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (V(p) - V(t)).to_track_quat("Z", "Y"); return o
def sunlamp(d, e, col): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = .5; o = add(bpy.data.objects.new('s', l)); o.rotation_euler = V(d).to_track_quat('Z', 'Y').to_euler(); return o
def strobe(M, t): g = bsdf(MC["g_strobe"]).inputs["Emission Strength"]; g.default_value = 260 if (t % 1.15) < .05 or .14 < (t % 1.15) < .18 else 0
def sway(M, t, bank=0, pitch=0): M["root"].rotation_euler = (rad(bank + 1.1 * math.sin(t * .9)), rad(pitch + .5 * math.sin(t * 1.3 + 1)), rad(.4 * math.sin(t * .7))); M["root"].location = (0, 0, .12 * math.sin(t * 1.1)); M["fan"].rotation_euler = (t * 31, 0, 0); strobe(M, t)


# ------------------------------------------------------------------ the swarm
class Swarm:   # drones leave the racks one after another, drop, open their wings and stream away
    def __init__(s, n=44, t0=.1, gap=.062, parent=None, seed=2):
        r = random.Random(seed); s.d = []
        for i in range(n):
            side = 1 if i % 2 == 0 else -1; col, tier = (i // 2) % 3, (i // 6) % 3; p0 = V((A.BAY[0] + .72 + col * 1.36, side * .60, (-.36, .08, .52)[tier])); e, w, p = A.get_drone(parent, 1.0); s.d.append(dict(e=e, w=w, p=p, side=side, p0=p0, t0=t0 + i * gap + r.uniform(0, .02), a=r.uniform(-1, 1), b=r.uniform(-1, 1), c=r.uniform(0, 1), ph=r.uniform(0, 6)))
    def pos(s, q, t):   # t since its own release
        if t <= 0: return q["p0"].copy()
        out = 1.0 * smooth(0, .30, t) + 3.4 * smooth(.2, 1.9, t) + (2.4 + 2.6 * q["c"]) * max(0, t - .7) * smooth(.6, 1.8, t); drop = 4.4 * min(t, .62) ** 2 + 5.4 * .62 * max(0, t - .62) * math.exp(-max(0, t - .62) * .55); x = -3.2 * smooth(.1, 1.1, t) * (1 + .3 * q["a"]) + (7.5 + 3 * q["c"]) * max(0, t - .95) ** 1.35 * .55
        return q["p0"] + V((x, q["side"] * out, -drop + q["b"] * .9 * smooth(.6, 2, t) + .12 * math.sin(t * 5 + q["ph"]) * smooth(.5, 1, t)))
    def set(s, T, spinseed=0):
        for i, q in enumerate(s.d):
            t = T - q["t0"]; p = s.pos(q, t); e = q["e"]; e.location = p; v = s.pos(q, t + .05) - s.pos(q, t - .05) if t > .05 else V((1, 0, 0)); k = smooth(.22, .62, t); pitch = rad(24) * smooth(.12, .5, t) * (1 - smooth(.7, 1.5, t)); e.rotation_euler = (q["side"] * rad(-28) * smooth(.3, .8, t) * (1 - smooth(1.2, 2.4, t)) + rad(6) * math.sin(t * 3 + q["ph"]) * k, pitch, q["side"] * rad(9) * smooth(.4, 1.2, t))
            for j, w in enumerate(q["w"]): w.rotation_euler = (0, 0, (1 if j == 0 else -1) * rad(86) * (1 - k))
            q["p"].rotation_euler = (T * (47 + i) * smooth(.4, .8, t), 0, 0)


# ------------------------------------------------------------------ shots: each returns a function of (local time, film time)
def b_radar(kind):
    kit.S.world.node_tree.nodes["Background"].inputs[0].default_value = (.010, .016, .026, 1); kit.S.world.node_tree.nodes["Background"].inputs[1].default_value = .35; nx, ny = 40, 40; bulge = lambda x, y: -.035 * (x * x + y * y)
    v = [(x, bulge(x, z) * -1, z) for z in np.linspace(-1, 1, ny) for x in np.linspace(-1, 1, nx)]; uv = [(i / (nx - 1), j / (ny - 1)) for j in range(ny) for i in range(nx)]; m = P("scr", (.002, .003, .004), .16, 0, 1, spec=.6); b = bsdf(m); t = N(m, "TexImage"); L(m, t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.6; o = mesh("screen", v, A.grid_faces(ny, nx), m, uv=uv); c = P("cons", (.022, .024, .028), .42, 0, .2); smudge(c, .32, .55, 5)
    for x, z, w, h in ((0, 1.09, 2.36, .18), (0, -1.09, 2.36, .18), (-1.09, 0, .18, 2.0), (1.09, 0, .18, 2.0)): box((w, .16, h), c, (x, -.02, z), bev=.03, parent=None)
    box((7, .3, 6), P("wall", (.008, .009, .011), .6), (0, .4, 0), bev=.02)
    for sx in (-1, 1):
        for sz in (-1, 1): lathe([(.03, 0), (.03, .012), (.022, .018), (0, .018)], steel(), (sx * 1.09, -.10, sz * 1.09), (0, -1, 0), 24)
    # the desk: rows of keys catching the screen's light, and the maker's plate
    box((2.7, 1.2, .08), c, (0, -.72, -1.42), (rad(14), 0, 0), .02)
    for i in range(15):
        for j in range(4): lit = (i * 7 + j * 3) % 11 == 0; box((.12, .11, .05), glow("key", (.10, .38, 1), 3) if lit else P("kb", (.03, .032, .037), .45), (-1.05 + i * .15, -.42 - j * .16, -1.33 - j * .040), (rad(14), 0, 0), .015)
    lm = bpy.data.materials.new("logo"); lm.use_nodes = True; nt = lm.node_tree; b2 = nt.nodes["Principled BSDF"]; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(AS, "img", "zurel-logo.png"), check_existing=True); nt.links.new(ti.outputs["Alpha"], b2.inputs["Alpha"]); b2.inputs["Base Color"].default_value = (.9, .92, .95, 1); b2.inputs["Emission Color"].default_value = (.8, .9, 1, 1); b2.inputs["Emission Strength"].default_value = .9; w = .62; mesh("logo", [(-w / 2, -.106, -1.09 - w * .107), (w / 2, -.106, -1.09 - w * .107), (w / 2, -.106, -1.09 + w * .107), (-w / 2, -.106, -1.09 + w * .107)], [(0, 1, 2, 3)], lm, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    area((-2.6, -1.6, 2.6), (0, 0, 0), .9, 95, (.55, .72, 1)); area((2.6, -1.0, -.9), (.6, 0, -.4), .4, 26, (1, .45, .20)); area((0, -.9, 2.7), (0, 0, 1), 1.0, 30, (.6, .75, 1)); cam = Cam(50, 2.2); blip = V((.12, -.01, .34))
    def go(t, T):
        n, k = ("a", 104) if kind == "a" else ("b", 129); fp = os.path.join(AS, "radar", f"{n}{min(k, max(0, int(round(t * 30)))):03d}.jpg"); old = t_.image; t_.image = bpy.data.images.load(fp); old and bpy.data.images.remove(old)
        if kind == "a": u = ease(t / 3.35, .3) ; z = smooth(2.45, 3.35, t) ** 1.5; cam.at(V((-1.35, -4.9, .55)).lerp(V((.02, -4.2, .05)), u).lerp(blip + V((0, -.50, 0)), z), V((0, 0, -.15)).lerp(blip, smooth(1.5, 3.1, t)), -4 + 4 * u, .015, T, focus=blip)
        else: u = 1 - (1 - min(1, t / 4.0)) ** 2.6; cam.at(V((.05, -2.0, .22)).lerp(V((0, -5.12, -.05)), u), blip.lerp(V((0, 0, -.153)), smooth(0, 1.8, t)), 0, .012, T, focus=blip)
    t_ = t; return go


def b_reveal():   # in the murk: only its lights, then lightning
    st = G.Stage("storm", 0, .10); M = A.mothership(False); cam = Cam(50, 5.6); W = G.Wisps(46, (.16, .20, .27), (12, 30), ((-34, 40), (-13, 13), (-11, 11)), 46, .5, 4); R = G.Rain(320, 5); back = st.lamp((-34, 9, 15), 1, 6); top = st.lamp((16, -20, 26), 1, 8)
    def go(t, T):
        f = strike(t, .10, 3) + 1.25 * strike(t, .62, 8); g = strike(t, .70, 8); sway(M, T, -4, -2); st.set(.16, .8 * f, .6 * g, 14 * t); back.data.energy = 2.6e5 * f + 1.2e4; top.data.energy = 9e4 * g + 7000; u = ease(t / 1.4, .2); cam.at(V((37, -3.4, -2.4)).lerp(V((29, -2.2, -1.9)), u), (0, 0, .35), -4, .10, T, focus=28); W.set(t, cam.p, .03 + .22 * f + .12 * g); R.set(t, cam.p, .10 + .8 * f)
    return go


def b_hero():
    st = G.Stage("storm", .9, .9); M = A.mothership(False); cam = Cam(27, 8); st.bolt((-14, -9), .25, 1500, 3); st.bolt((-14, -9), -.15, 2100, 8, 1); W = G.Wisps(18, (.34, .37, .44), (8, 22), ((-60, 60), (-26, 26), (-16, 16)), 60, .28, 7, lambda p: abs(p.y - 8) > 5 or abs(p.z) > 5); R = G.Rain(200, 6); k = st.lamp((14, 22, 14), 1, 5, (.70, .82, 1))
    def go(t, T):
        f, g = strike(t, .30, 11) + .9 * strike(t, 2.45, 6), .8 * strike(t, 1.55, 2); sway(M, T, -9 + 3 * ease(t / 3.55), -2); st.set(None, f, g, 14 * t); k.data.energy = 5200; u = ease(t / 3.55, .5); cam.at(path(u, (18, 7.6, -4.3), (14.2, 9.0, -3.3), (9.6, 9.8, -1.3)), path(u, (3.4, 0, .5), (2.2, 0, .5), (.6, 0, .6)), -5 + 5 * u, .08, T, focus=(4, 0, 0)); W.set(t, cam.p, .5 + 1.4 * f + g); R.set(t, cam.p, .12 + .5 * f)
    return go


def b_wing():
    st = G.Stage("storm", 1.0, .9); M = A.mothership(False); cam = Cam(24, 6.3); st.bolt((-.22, 1), .14, 1600, 5); st.bolt((-.22, 1), -.20, 1900, 9, 1); W = G.Wisps(22, (.40, .43, .50), (7, 18), ((-50, 50), (0, 46), (-9, 9)), 66, .30, 9, lambda p: not (abs(p.z - 1.5) < 2.6 and p.y < 14)); R = G.Rain(240, 8); k = st.lamp((10, 2, 12), 1, 4, (.70, .82, 1))
    def go(t, T):
        f, g = strike(t, .15, 4) + 1.1 * strike(t, 2.55, 12), .7 * strike(t, 1.5, 5); sway(M, T, -5 + 2 * math.sin(t), 0); st.set(None, f, g, 14 * t); k.data.energy = 2600; u = ease(t / 4.45, .5); cam.at(path(u, (2.55, 1.6, 1.62), (2.1, 4.8, 1.78), (1.9, 8.2, 2.15)), path(u, (.15, 9, 1.35), (.0, 12.4, 1.6), (-.35, 14.5, 1.75)), 6 - 8 * u, .05, T, focus=6.0 - 2 * u); W.set(t, cam.p, .5 + 1.5 * f + g); R.set(t, cam.p, .12 + .5 * f)
    return go


def b_nose():
    st = G.Stage("storm", .8, .8); M = A.mothership(False); cam = Cam(42, 3.2); R = G.Rain(220, 9, ((-7, 7), (-5, 5), (-5, 5))); W = G.Wisps(12, (.34, .37, .44), (7, 16), ((-40, 40), (-24, 24), (-14, 14)), 60, .3, 12, lambda p: abs(p.y) > 6); k = area((12, 5, -3), (6.4, 0, -.8), 2.5, 700, (.62, .78, 1)); area((8.0, -5, 3), (7, 0, 0), 1.2, 260, (1, .62, .38))
    def go(t, T):
        sway(M, T, -3, 0); f = strike(t, .95, 15); st.set(None, f, .4 * f, 14 * t); u = ease(t / 1.95, .5); cam.at(path(u, (10.9, 3.1, -1.95), (9.9, 2.5, -1.75), (9.1, 1.9, -1.55)), path(u, (6.9, .1, -.62), (6.6, 0, -.92)), 3 - 3 * u, .03, T, focus=(6.5, .1, -1.1)); q = smooth(.35, 1.0, t); d = (M["ball"].matrix_world.inverted() @ cam.p) if False else (cam.p - V((6.25, 0, -1.12))); az = math.atan2(d.y, d.x); M["ball"].rotation_euler = (0, rad(16 - 8 * q), rad(-78) * (1 - q) + az * q); R.set(t, cam.p, .10 + .4 * f); W.set(t, cam.p, .5 + f)
    return go


def b_belly():
    st = G.Stage("storm", .7, .7); M = A.mothership(False); leak = A.leak(M["root"]); cam = Cam(30, 4); R = G.Rain(220, 10, ((-7, 7), (-5, 5), (-5, 5))); W = G.Wisps(10, (.34, .37, .44), (7, 16), ((-40, 40), (8, 34), (-14, 14)), 60, .3, 13); area((5, 9, 1.5), (0, 1, -.2), 2, 520, (.62, .78, 1)); red = area((.2, 1.75, -.1), (.2, 1, -.1), 1.6, 0, (1, .05, .02))
    def go(t, T):
        sway(M, T, 7, 0); f = strike(t, .55, 21); st.set(None, f, .5 * f, 14 * t); u = ease(t / 2.6, .5); q = smooth(.9, 2.1, t); cam.at(path(u, (8.2, 4.4, -2.3), (4.8, 4.5, -1.7), (1.7, 3.7, -.55)), path(u, (4.6, .8, -.3), (2.2, 1, -.15), (.05, 1, -.02)), 5 - 7 * u, .035, T, focus=(1.2 - u, 1.05, 0)); bsdf(leak).inputs["Emission Strength"].default_value = 4 + 110 * q * (.85 + .15 * math.sin(t * 23)); red.data.energy = 6 * q; R.set(t, cam.p, .10 + .4 * f); W.set(t, cam.p, .5 + f)
    return go


def b_rack():   # inside, before the doors open
    w = kit.S.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.004, .005, .007, 1); w.inputs[1].default_value = .3; root = empty(); A.bay(root); rk = A.rack(root); cam = Cam(38, 2.0); bsdf(MC["g_bay"]).inputs["Emission Strength"].default_value = 11; sw = area((3, 1.6, .9), (0, .6, 0), .5, 0, (.55, .75, 1)); area((-2.5, 2.4, 1.4), (0, .6, 0), 1.2, 34, (.35, .55, 1)); eyes = []
    for i, (e, s, c, k) in enumerate(rk):
        if s > 0: l = bpy.data.lights.new("e", "POINT"); l.color = (.25, .55, 1); l.shadow_soft_size = .02; o = add(bpy.data.objects.new("e", l), e); o.location = (.58, 0, .02); g = lathe([(.022, 0), (.022, .006), (0, .008)], P(f"eye{i}", (0, 0, 0), .5, emit=(.30, .62, 1), es=0), (.522, 0, 0), (1, 0, 0), 20, e); eyes.append((l, f"eye{i}", .35 + .115 * ((2 - c) * 3 + (2 - k)) * 1.15))
    def go(t, T):
        u = ease(t / 3.5, .4); cam.at(path(u, (3.15, 2.15, .62), (2.15, 1.75, .30), (.95, 1.62, .02)), path(u, (1.0, .6, .25), (.4, .6, .06), (-.65, .6, -.10)), 4 - 6 * u, .018, T, focus=path(u, (1.5, .6, .3), (1.2, .6, .1), (.3, .6, 0)))
        for l, n, t0 in eyes: on = smooth(t0, t0 + .05, t) * (.55 if t0 + .07 < t < t0 + .12 else 1); l.energy = 1.5 * on; bsdf(MC[n]).inputs["Emission Strength"].default_value = 30 * on
        x = 3 - 6.4 * smooth(.2, 3.0, t); sw.location = (x, 1.75, .75); sw.data.energy = 26 * smooth(0, .4, t)
    return go


def b_doors():   # the doors lift and red light spills into the storm
    st = G.Stage("storm", .7, 1.0); M = A.mothership(True); leak = A.leak(M["root"]); cam = Cam(24, 4.5); W = G.Wisps(12, (.40, .43, .50), (7, 18), ((-40, 40), (8, 34), (-14, 14)), 80, .34, 15); R = G.Rain(220, 21, ((-7, 7), (-5, 5), (-5, 5))); lm = bsdf(MC["g_bay"]).inputs["Emission Strength"]; area((6, 9, 1.5), (0, 1, -.2), 2, 260, (.62, .78, 1)); red = [area((x, .80, .45), (x, 3, -1.2), .9, 0, (1, .05, .02), M["root"]) for x in (-.9, 1.1)]
    def go(t, T):
        k = smooth(.12, 1.20, t); sway(M, T, 6, 0); f = strike(t, 1.02, 31); st.set(None, f, .5 * f, 14 * t); M["open"](k); A.leak_show(k < .03); bsdf(leak).inputs["Emission Strength"].default_value = 150; lm.default_value = 34
        for l in red: l.data.energy = 60 * smooth(.30, .85, k)
        u = ease(t / 1.6, .3); cam.at(V((5.0, 4.1, -1.75)).lerp(V((3.5, 3.7, -1.15)), u), (.55 - .15 * u, .75, .02), 5 - 4 * u, .035, T, focus=(.8, .9, 0)); R.set(t, cam.p, .10 + .4 * f); W.set(t, cam.p, .5 + 1.2 * f)
    return go


def b_many(wire=False):
    st = G.Stage("storm", 1.35, 1.15) if not wire else None; M = A.mothership(True); M["open"](1); sw = Swarm(46, .02, .052); cam = Cam(26, None)
    for e, *_ in M["racks"]: e.hide_render = False
    if wire: hologram()
    else: W = G.Wisps(20, (.42, .45, .52), (9, 24), ((-60, 60), (-30, 40), (-24, 12)), 80, .30, 17, lambda p: (p - V((-6, 9, -4))).length > 13); bsdf(MC["g_bay"]).inputs["Emission Strength"].default_value = 30; sunlamp((5, 14, -6), .9, (.55, .74, 1)); st.bolt((-6, -11), .28, 1500, 17)
    def go(t, T):
        sway(M, T, 3, 0); M["root"].location = (0, 0, 0); M["root"].rotation_euler = (0, 0, 0)
        if wire: sw.set(t * .72 - .1); u = ease(t / 4.75, .4); a = rad(118 - 62 * u); cam.at((24 * math.cos(a) + 1, 25 * math.sin(a), 3.6 - 7.6 * u), (-.8 + 1.6 * u, 1.6, -1.2 - .5 * u), 0, .0, T, lens=27); return
        sw.set(t + .12); f, g = strike(t, .35, 41), .8 * strike(t, 1.75, 44); st.set(None, f, g, 14 * t); u = ease(t / 2.7, .4); cam.at(path(u, (8.5, 9.0, -1.4), (7.0, 12.2, -3.6), (4.6, 15.4, -6.0)), path(u, (.4, 1.3, .1), (.5, 3.0, -1.1), (1.2, 4.6, -2.4)), -6 + 10 * u, .09, T); W.set(t, cam.p, .6 + 1.2 * f + g)
    return go


def b_cargo():
    st = G.Stage("storm", .9, .9); M = A.mothership(False); M["open"](1); A.crates(M["root"]); cam = Cam(30, 4); bsdf(MC["g_bay"]).inputs["Emission Strength"].default_value = 0; area((.2, 1.0, .80), (.2, .5, -.6), 1.2, 90, (.80, .90, 1), M["root"]); area((5, 8, -2), (0, .8, 0), 3, 300, (.62, .78, 1)); W = G.Wisps(8, (.40, .43, .50), (8, 18), ((-40, 40), (9, 34), (-14, 14)), 60, .3, 19)
    def go(t, T): sway(M, T, 5, 0); f = strike(t, 1.5, 51); st.set(None, f, .4 * f, 14 * t); u = ease(t / 2.35, .4); cam.at(path(u, (4.4, 5.2, -1.1), (2.9, 5.0, -.75), (1.2, 4.5, -.35)), path(u, (.9, .6, 0), (.3, .6, -.08), (-.1, .6, -.1)), 3 - 4 * u, .03, T, focus=(.4, .9, 0)); W.set(t, cam.p, .6 + f)
    return go


# ------------------------------------------------------------------ land below, for the map and the signal
def land(night=False):
    n = 520; sz = 3200; r = np.random.default_rng(12); x = np.linspace(-1, 1, n); X, Y = np.meshgrid(x, x, indexing="ij"); h = np.zeros((n, n))
    def vn(f, seed, ridge=False):
        g = np.random.default_rng(seed).random((f + 3, f + 3)); a = (x + 1) / 2 * f; i = a.astype(int); q = a - i; q = q * q * (3 - 2 * q); w = lambda di, dj: g[np.ix_(i + di, i + dj)] * np.outer(q if di else 1 - q, q if dj else 1 - q); v = w(0, 0) + w(0, 1) + w(1, 0) + w(1, 1); return 1 - abs(2 * v - 1) if ridge else v
    wt = 1.0
    for k, f in enumerate((4, 9, 19, 40, 83, 170)): q = vn(f, 40 + k, True) ** 2; h += q * wt * .5 ** k; wt = np.clip(q * 1.6, .25, 1)
    valley = np.exp(-((Y - .16 * np.sin(X * 3.1 + .6)) / .30) ** 2); h = h * (1 - .93 * valley) * 420 + vn(60, 77) * 5; Z = h - 760; m = P("land", (.10, .10, .09), .95, spec=.2); g = N(m, "NewGeometry"); sp = N(m, "SeparateXYZ"); L(m, g.outputs["Normal"], sp.inputs[0]); rp = N(m, "ValToRGB"); e = rp.color_ramp.elements; e[0].position, e[1].position = .55, .90; e[0].color = (.055, .055, .060, 1); e[1].color = (.045, .062, .040, 1) if night else (.075, .085, .055, 1); L(m, sp.outputs[2], rp.inputs[0]); L(m, rp.outputs[0], bsdf(m).inputs["Base Color"]); nn = N(m, "TexNoise", Scale=.05, Detail=8, Roughness=.7); L(m, coords(m), nn.inputs["Vector"]); bump(m, nn.outputs["Fac"], .8, 14)
    v = np.stack([X * sz, Y * sz, Z], -1).reshape(-1, 3); o = mesh("land", v, A.grid_faces(n, n), m); return o, (lambda px, py: Z[min(n - 1, max(0, int((px / sz + 1) / 2 * n))), min(n - 1, max(0, int((py / sz + 1) / 2 * n)))]), valley, m


def haze(m, col, d0, d1, k=.9):   # distance fades the ground into the air
    nt = m.node_tree; o = [n for n in nt.nodes if n.bl_idname == "ShaderNodeOutputMaterial"][0]; src = o.inputs[0].links[0].from_socket; cd = nt.nodes.new("ShaderNodeCameraData"); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[4].default_value = d0, d1, k; L(m, cd.outputs["View Distance"], r.inputs[0]); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); mx = nt.nodes.new("ShaderNodeMixShader"); L(m, r.outputs[0], mx.inputs[0]); L(m, src, mx.inputs[1]); L(m, e.outputs[0], mx.inputs[2]); L(m, mx.outputs[0], o.inputs[0])
def gradsky(stops, stars=False):   # sky by height: [(z 0..1, colour)]
    nt = kit.S.world.node_tree; bg = nt.nodes["Background"]; bg.inputs[1].default_value = 1; g = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(g.outputs["Generated"], sp.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(sp.outputs[2], r.inputs[0]); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (z, c) in zip(e, stops): q.position = z
    for q, (z, c) in zip(e, stops): q.color = (*c, 1)
    out = r.outputs[0]
    if stars: v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 210; nt.links.new(g.outputs["Generated"], v.inputs["Vector"]); q = nt.nodes.new("ShaderNodeMapRange"); q.inputs[1].default_value, q.inputs[2].default_value, q.inputs[3].default_value, q.inputs[4].default_value = .03, .10, .8, 0; nt.links.new(v.outputs["Distance"], q.inputs[0]); a = nt.nodes.new("ShaderNodeVectorMath"); nt.links.new(out, a.inputs[0]); nt.links.new(q.outputs[0], a.inputs[1]); out = a.outputs[0]
    nt.links.new(out, bg.inputs[0])


def b_map():   # looking straight down: a fan of light draws the ground
    o, H, _, m = land(); w = kit.S.world.node_tree.nodes["Background"]; gradsky([(0, (.20, .26, .36)), (.12, (.10, .16, .27)), (1, (.03, .06, .13))]); haze(m, (.085, .125, .20), 700, 3600); sl = bpy.data.lights.new("s", "SUN"); sl.energy = 4.2; sl.color = (1, .62, .38); so = add(bpy.data.objects.new("s", sl)); so.rotation_euler = V((-.7, .55, .50)).to_track_quat("Z", "Y").to_euler(); M = A.mothership(False); M["root"].location = (0, 0, 0); cam = Cam(33); area((16, 14, 12), (0, 0, 0), 5, 2600, (1, .90, .80))
    g = N(m, "NewGeometry"); sp = N(m, "SeparateXYZ"); L(m, g.outputs["Position"], sp.inputs[0]); nt = m.node_tree   # contour and grid lines light up behind the scan
    def M2(op, a, b=None): q = nt.nodes.new("ShaderNodeMath"); q.operation = op; [L(m, s, q.inputs[i]) if hasattr(s, "links") else setattr(q.inputs[i], "default_value", s) for i, s in enumerate((a, b)) if s is not None]; return q.outputs[0]
    off = nt.nodes.new("ShaderNodeValue"); off.outputs[0].default_value = 0; wx = M2("ADD", sp.outputs[0], off.outputs[0]); line = lambda src, per, wd: M2("LESS_THAN", M2("ABSOLUTE", M2("SUBTRACT", M2("FRACT", M2("DIVIDE", src, per)), .5)), wd); sn = N(m, "SeparateXYZ"); L(m, g.outputs["Normal"], sn.inputs[0]); nz = sn.outputs[2]; tan = M2("DIVIDE", M2("SQRT", M2("MAXIMUM", M2("SUBTRACT", 1.0, M2("MULTIPLY", nz, nz)), 0.0)), M2("MAXIMUM", nz, .05)); wd = M2("MINIMUM", M2("MULTIPLY", tan, 1.0 / 14), .42); grid = M2("MAXIMUM", line(sp.outputs[2], 14, wd), M2("MULTIPLY", M2("MAXIMUM", line(wx, 60, .013), line(sp.outputs[1], 60, .013)), .30)); front = nt.nodes.new("ShaderNodeValue"); front.outputs[0].default_value = -400; d = M2("SUBTRACT", sp.outputs[0], front.outputs[0]); beh = M2("MULTIPLY", M2("LESS_THAN", d, 0), M2("GREATER_THAN", d, -1500)); swp = M2("LESS_THAN", M2("ABSOLUTE", d), 3.0); inside = M2("LESS_THAN", M2("ABSOLUTE", sp.outputs[1]), 330); em = M2("MULTIPLY", inside, M2("ADD", M2("MULTIPLY", grid, M2("MULTIPLY", beh, 1.5)), M2("MULTIPLY", swp, 9.0))); bsdf(m).inputs["Emission Color"].default_value = (.10, .42, 1, 1); L(m, em, bsdf(m).inputs["Emission Strength"])
    fm = bpy.data.materials.new("fan"); fm.use_nodes = True; q = fm.node_tree; q.nodes.clear(); oo = q.nodes.new("ShaderNodeOutputMaterial"); mx = q.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .16; tr = q.nodes.new("ShaderNodeBsdfTransparent"); ee = q.nodes.new("ShaderNodeEmission"); ee.inputs[0].default_value = (.10, .40, 1, 1); ee.inputs[1].default_value = .55; q.links.new(tr.outputs[0], mx.inputs[1]); q.links.new(ee.outputs[0], mx.inputs[2]); q.links.new(mx.outputs[0], oo.inputs[0]); fan = mesh("fan", [(4, 0, -1.2), (4, -330, -640), (4, 330, -640)], [(0, 1, 2)], fm, smooth=False); fan.visible_shadow = False
    def go(t, T): sway(M, T, 0, 0); o.location = (-150 * t, 0, 0); off.outputs[0].default_value = 150 * t; front.outputs[0].default_value = 4 ; u = ease(t / 1.4, .2); cam.at((33 - 4 * u, 13 - 3 * u, 21 - 2 * u), (-4, 0, -5.5), 4 - 3 * u, .10, T)
    return go


def b_signal():   # night, a dark valley: the lights come back
    o, H, val, m = land(True); w = kit.S.world.node_tree.nodes["Background"]; gradsky([(0, (.050, .095, .17)), (.10, (.020, .045, .095)), (1, (.004, .010, .026))], True); haze(m, (.022, .042, .080), 500, 3800); sl = bpy.data.lights.new("s", "SUN"); sl.energy = .55; sl.color = (.55, .70, 1); so = add(bpy.data.objects.new("s", sl)); so.rotation_euler = V((-.5, -.6, .45)).to_track_quat("Z", "Y").to_euler(); M = A.mothership(False); cam = Cam(31); r = random.Random(8); cx = 620; area((-20, 14, 14), (0, 0, 0), 5, 7000, (.55, .72, 1)); area((14, -14, 8), (0, 0, 0), 4, 3000, (.40, .62, 1)); rings = []
    bands = [[] for _ in range(9)]
    for _ in range(8200):
        x = cx + r.gauss(0, 430); y = 512 * math.sin((x / 3200) * 3.1 + .6) + r.gauss(0, 210)
        q = r.random(); a = .35 + .5 * noise.noise(V((x / 420, y / 420, 3))); ca, sa = math.cos(a), math.sin(a); u_, v_ = x * ca + y * sa, -x * sa + y * ca   # streets bend with the valley
        if q < .30: u_ = round(u_ / 58) * 58 + r.gauss(0, 2.5)
        elif q < .55: v_ = round(v_ / 58) * 58 + r.gauss(0, 2.5)
        x, y = u_ * ca - v_ * sa, u_ * sa + v_ * ca
        if noise.noise(V((x / 150, y / 150, 9))) < -.12: continue
        d = math.hypot(x - cx, y - 330); bands[min(8, int(d / 105))].append((x, y, H(x, y) + 3))
    for i, b in enumerate(bands):
        for c, (nm, col) in enumerate((("w", (1, .62, .28)), ("c", (.75, .88, 1)))):
            pts = [p for j, p in enumerate(b) if (j % 5 == 0) == bool(c)]; v, f = [], []
            for x, y, z in pts: k = len(v); s = r.choice((.45, .55, .6, .7, .9, 1.4)); v += [(x - s, y - s, z), (x + s, y - s, z), (x + s, y + s, z), (x - s, y + s, z), (x, y, z + s * 1.6)]; f += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
            if v: g = mesh("city", v, f, glow(f"city{nm}{i}", col, 0), smooth=False); g.visible_diffuse = g.visible_shadow = False
    rm = glow("ring", (.16, .50, 1), 6)
    for i in range(3): a = np.linspace(0, 2 * pi, 97); q = tube([(math.cos(b), math.sin(b), 0) for b in a], .006, rm, None, smooth=False); q.location = (cx - 40, 330, -735); q.visible_shadow = False; rings.append(q)
    def go(t, T):
        sway(M, T, -8, 0); u = ease(t / 2.25, .4); cam.at(path(u, (-27, -9, 12.5), (-24, -7, 11.2), (-21, -5, 10)), (9, 2.2, -5.2), -3, .06, T); reach = t * 520 - 60
        for i in range(9):
            on = smooth(i * 105 - 20, i * 105 + 90, reach); fl = .75 + .25 * math.sin(t * 60 + i) if on < .95 else 1
            for nm in "wc":
                if f"g_city{nm}{i}" in MC: bsdf(MC[f"g_city{nm}{i}"]).inputs["Emission Strength"].default_value = (9 if nm == "w" else 13) * on * fl
        for i, q in enumerate(rings): k = max(.01, reach - i * 210); q.scale = (k, k, 260); q.hide_render = k < 5 or k > 1250
        rm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 7
    return go


def b_flew():   # what is confirmed: one aircraft, morning, clear air
    st = G.Stage("dawn", 1.9, .92, 1.6); M = A.mothership(False); [setattr(w, "default_value", .55) for w in A.WET]; cam = Cam(31); W = G.Wisps(8, (.95, .80, .70), (10, 26), ((-70, 70), (-60, 30), (-26, -9)), 40, .22, 23)
    def go(t, T): sway(M, T, 5 - 3 * ease(t / 5.45), -1); st.set(None, 0, 0, 14 * t); u = ease(t / 5.45, .5); cam.at(path(u, (25, 5.5, -4.2), (22, 12, -2.6), (17, 18, .6)), path(u, (1.2, 0, .6), (.9, 0, .5), (.6, 0, .5)), -2 + 2 * u, .07, T); W.set(t, cam.p, .9)
    return go


def hologram():   # turns everything into the line-drawn look of a computer animation
    w = kit.S.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (.0015, .003, .005, 1); w.inputs[1].default_value = 1
    for n, m in list(MC.items()):
        nt = m.node_tree; b = bsdf(m); b.inputs["Base Color"].links and nt.links.remove(b.inputs["Base Color"].links[0]); b.inputs["Base Color"].default_value = (.002, .005, .009, 1); b.inputs["Metallic"].default_value = 0; b.inputs["Coat Weight"].default_value = 0; b.inputs["Specular IOR Level"].default_value = 0; [nt.links.remove(l) for k in ("Emission Strength", "Emission Color", "Normal") for l in list(b.inputs[k].links)]; lw = N(m, "LayerWeight", Blend=.22); wi = N(m, "Wireframe", Size=.9); wi.use_pixel_size = True; mu = N(m, "Math", _operation="MULTIPLY"); mu.inputs[1].default_value = .045; L(m, wi.outputs[0], mu.inputs[0]); pw = N(m, "Math", _operation="POWER"); pw.inputs[1].default_value = 2.2; L(m, lw.outputs["Facing"], pw.inputs[0]); a = N(m, "Math", _operation="MULTIPLY_ADD"); a.inputs[1].default_value = .75; L(m, pw.outputs[0], a.inputs[0]); L(m, mu.outputs[0], a.inputs[2]); src = a.outputs[0]; im = [k for k in nt.nodes if k.bl_idname == "ShaderNodeSeparateColor"]
        if im: q = rng(m, im[0].outputs[2], .50, .25, 0, .55); q2 = N(m, "Math", _operation="ADD"); L(m, src, q2.inputs[0]); L(m, q, q2.inputs[1]); src = q2.outputs[0]
        if n in ("dbody", "dgrey"): q2 = N(m, "Math", _operation="ADD"); q2.inputs[1].default_value = .10; L(m, src, q2.inputs[0]); src = q2.outputs[0]
        b.inputs["Emission Color"].default_value = (.115, .42, 1, 1); L(m, src, b.inputs["Emission Strength"])
    g = glow("floor", (.115, .42, 1), .10); [tube([(x, -90, -13), (x, 90, -13)], .018, g, None, smooth=False) for x in range(-90, 91, 5)]; [tube([(-90, y, -13), (90, y, -13)], .018, g, None, smooth=False) for y in range(-90, 91, 5)]


def b_net():   # many machines acting as one
    st = G.Stage("storm", 1.3, 1.1, .75); M = A.mothership(False); cam = Cam(30); r = random.Random(4); D = []; W = G.Wisps(14, (.42, .45, .52), (12, 30), ((-80, 80), (-50, 50), (-34, -10)), 60, .28, 27)
    for ring, (n, rx, ry, z) in enumerate(((7, 9, 11, -2.2), (11, 16, 18.5, -4.4), (16, 25, 27, -7.0))):
        for i in range(n): a = (i + .5 * (ring % 2)) / n * 2 * pi; e, w, p = A.get_drone(None, 0.0); e.scale = (1.5,) * 3; D.append((e, p, V((rx * math.cos(a) + r.uniform(-1, 1), ry * math.sin(a) + r.uniform(-1, 1), z + r.uniform(-.8, .8))), r.uniform(0, 6), ring))
    pts = [V((0, 0, -.9))] + [d[2] for d in D]; links = set()
    for i, p in enumerate(pts):
        near = sorted(range(len(pts)), key=lambda j: (pts[j] - p).length)[1:4 if i else 8]; links |= {(min(i, j), max(i, j)) for j in near}
    links = sorted(links); lm = glow("link", (.10, .42, 1), 1.5); pm = glow("pulse", (.65, .85, 1), 40); lk = []
    cy = tube([(0, 0, 0), (0, 0, 1)], 1, lm, None, smooth=False); cy.hide_render = True; ps = lathe([(0, -1), (.7, -.7), (1, 0), (.7, .7), (0, 1)], pm, seg=12); ps.hide_render = True
    for a, b in links: o = add(cy.copy()); o.hide_render = False; q = add(ps.copy()); q.hide_render = False; o.visible_shadow = q.visible_shadow = False; lk.append((o, q, a, b, r.uniform(0, 1), min(pts[a].length, pts[b].length)))
    def go(t, T):
        sway(M, T, 0, 0); f = strike(t, 2.75, 61); st.set(None, f, .6 * f, 14 * t); P_ = [V((0, 0, -.9))]
        for e, p, q, ph, ring in D: x = q + V((.5 * math.sin(t * .8 + ph), .4 * math.sin(t * 1.1 + ph * 2), .35 * math.sin(t * 1.4 + ph))); e.location = x; e.rotation_euler = (rad(5) * math.sin(t * 1.1 + ph), 0, rad(2) * math.sin(t + ph)); p.rotation_euler = (T * 50 + ph, 0, 0); P_.append(x)
        for o, q, a, b, ph, d0 in lk:
            k = smooth(.25 + d0 * .055, .60 + d0 * .055, t); p, d = P_[a], P_[b] - P_[a]; o.location = p; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (.013, .013, d.length * max(k, .001)); s = (t * .9 + ph) % 1; q.location = p + d * s; q.scale = (.075,) * 3; q.hide_render = k < .99
        u = ease(t / 6.35, .5); cam.at(path(u, (17, 12, -1.5), (4, 27, 9), (-22, 25, 21), (-37, 9, 27)), path(u, (2, 2, -2), (1, 0, -2.6), (2, 0, -3.4)), 4 - 4 * u, .06, T); W.set(t, cam.p, .6 + f)
    return go


def b_close():
    st = G.Stage("storm", .9, .8); M = A.mothership(True); leak = A.leak(M["root"]); cam = Cam(34, 4.5); bsdf(MC["g_bay"]).inputs["Emission Strength"].default_value = 26; bsdf(leak).inputs["Emission Strength"].default_value = 60; R = G.Rain(200, 14, ((-7, 7), (-5, 5), (-5, 5))); W = G.Wisps(16, (.34, .37, .44), (7, 18), ((-40, 40), (5, 34), (-14, 14)), 60, .4, 29); area((5, 9, 1.5), (0, 1, -.2), 2, 420, (.62, .78, 1))
    def go(t, T): k = 1 - smooth(.10, 1.25, t); sway(M, T, 5, 0); f = strike(t, 1.32, 71); st.set(None, f, .5 * f, 14 * t); M["open"](k); A.leak_show(k < .03); u = ease(t / 2, .3); cam.at(path(u, (3.0, 5.0, -.9), (3.6, 6.3, -1.1), (4.4, 7.8, -1.3)), (.2, .9, 0), -2, .03, T, focus=(.6, 1.05, 0)); bsdf(leak).inputs["Emission Strength"].default_value = 70 * (1 - smooth(1.3, 1.75, t)); R.set(t, cam.p, .10 + .4 * f); W.set(t, cam.p, .5 + f)
    return go


BUILD = dict(radar=lambda: b_radar("a"), one=lambda: b_radar("b"), reveal=b_reveal, hero=b_hero, wing=b_wing, nose=b_nose, belly=b_belly, rack=b_rack, doors=b_doors, many=b_many, cargo=b_cargo, map=b_map, signal=b_signal, flew=b_flew, wire=lambda: b_many(True), net=b_net, close=b_close)
EXPO = dict(reveal=1.05, radar=.3, one=.3, wire=.2, rack=.5, signal=.25, map=.3, flew=.55)


def start(name, W, H, spp):
    KEYS.clear(); FC.clear(); MC.clear(); A.TPL.clear(); A.WET.clear(); kit.reset(W, H, spp); S = kit.S; r = S.render; r.use_motion_blur = name not in ("radar", "one", "wire"); r.motion_blur_shutter = .5; r.motion_blur_position = 'CENTER'; S.view_settings.exposure = EXPO.get(name, .55); r.film_transparent = False; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.compression = 25; c = S.cycles; c.transparent_max_bounces = 160; c.max_bounces = 7; c.transmission_bounces = 4; c.adaptive_threshold = .015
    S.frame_set(1); return BUILD[name]()


def shot_of(f): t = f / FPS; return [i for i, (n, s) in enumerate(SHOTS[:-1]) if t >= s - 1e-6][-1]


KEYS, FC = {}, {}
def pose(go, S, f, t0):   # real motion blur: every moving part gets two keys either side of this frame
    if not S.render.use_motion_blur: go(f / FPS - t0, f / FPS); return
    obs = [o for o in S.objects if o.type != "LIGHT"]; got = []
    snap = lambda: {o: (tuple(o.location), tuple(o.rotation_quaternion if o.rotation_mode == "QUATERNION" else o.rotation_euler), tuple(o.scale)) for o in obs}
    for o, a in KEYS.items(): o.animation_data.action = None   # hands off while posing
    for d in (-1, 1): go((f + d) / FPS - t0, (f + d) / FPS); got.append(snap())
    go(f / FPS - t0, f / FPS); mid = snap()
    for o in obs:
        A0, A1 = got[0][o], got[1][o]
        if o.rotation_mode == "QUATERNION":   # same turn, opposite sign: without this the blur spins the long way round
            if sum(x * y for x, y in zip(A0[1], A1[1])) < 0: A1 = (A1[0], tuple(-x for x in A1[1]), A1[2])
        else: A1 = (A1[0], tuple(y - 2 * pi * round((y - x) / (2 * pi)) if abs(y - x) > 5 else y for x, y in zip(A0[1], A1[1])), A1[2])
        if max(abs(x - y) for p, q in zip(A0, A1) for x, y in zip(p, q)) < 1e-6 and o not in KEYS: continue
        g_ = (V(A0[0]) - V(A1[0])).length
        if g_ > 12 or (g_ > .8 and ((V(A0[0]) + V(A1[0])) / 2 - V(mid[o][0])).length > .3 * g_): A0 = A1 = mid[o]   # it wrapped round to the far side: no streak
        ch = ("location", "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler", "scale")
        if o not in KEYS:
            o.animation_data_create(); ac = bpy.data.actions.new("mb"); o.animation_data.action = ac
            for c in ch:
                for i in range(len(getattr(o, c))):
                    fc = ac.fcurves.new(c, index=i) if hasattr(ac, "fcurves") else ac.fcurve_ensure_for_datablock(o, c, index=i); FC.setdefault(o, []).append(fc); fc.keyframe_points.add(2)
                    for k in fc.keyframe_points: k.interpolation = "LINEAR"
            KEYS[o] = ac
        ac = KEYS[o]; o.animation_data.action = ac; n = 0
        if hasattr(o.animation_data, "action_slot") and o.animation_data.action_slot is None and len(ac.slots): o.animation_data.action_slot = ac.slots[0]
        fcs = FC[o]
        for v0, v1 in zip(A0, A1):
            for x, y in zip(v0, v1): fcs[n].keyframe_points[0].co = (0, x); fcs[n].keyframe_points[1].co = (2, y); fcs[n].update(); n += 1
    S.frame_set(1)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]; out, W, H, spp = os.path.abspath(a[0]), int(a[1]), int(a[2]), int(a[3]); os.makedirs(out, exist_ok=True); fr = []
    for q in a[4:]: x = q.split("-"); fr += range(int(x[0]), int(x[-1]) + 1)
    cur = None; go = None
    for f in fr:
        fp = os.path.join(out, f"{f:04d}.png")
        if os.path.exists(os.path.join(out, "STOP")): print("DONE stopped by file", flush=True); return
        if os.path.exists(fp) or f >= TOTAL: continue
        s = shot_of(f)
        if s != cur: go = start(SHOTS[s][0], W, H, spp); cur = s
        S = kit.S; t = time.time(); pose(go, S, f, SHOTS[s][1]); t1 = time.time(); S.render.filepath = fp + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(fp + ".part.png", fp); print("TOOK", f, SHOTS[s][0], round(time.time() - t, 1), "pose", round(t1 - t, 1), flush=True)


if __name__ == "__main__": main()
