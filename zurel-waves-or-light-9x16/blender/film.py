"""python film.py -- OUT WIDTH SPP SHOT[:first-last[:step]] ...   renders film frames (30 fps, numbered over the whole film)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *; from mathutils import Euler; import drone as D, world as W; from stills import place, storm
FPS = 30; END = 57.0
SH = dict(reveal=(0, 2.60), frozen=(2.60, 5.50), dive=(5.50, 9.05), radio=(9.05, 12.25), waves=(12.25, 15.55), pull=(15.55, 19.25), crowd=(19.25, 21.05), fpv=(21.05, 22.95), light=(22.95, 26.30), strand=(26.30, 31.40), glass=(31.40, 38.45), city=(38.45, 42.65), spool=(42.65, 46.25), snag=(46.25, 48.20), say_waves=(48.20, 50.05), say_light=(50.05, 51.95), final=(51.95, END))
ez = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x))); lerp = lambda a, b, x: a + (b - a) * x; exp = math.exp
def ramp(t, a, b): return min(1, max(0, (t - a) / (b - a)))
def curve(P_, x):   # smooth point on a path of control points, x in 0..1
    P_ = [V(p) for p in P_]; n = len(P_) - 1; x = min(.99999, max(0, x)) * n; i = int(x); f = x - i; a, b, c, d = P_[max(0, i - 1)], P_[i], P_[i + 1], P_[min(n, i + 2)]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
def strike(t, t0, k=1.0):   # a real stroke flickers two or three times, then the cloud glows out
    d = t - t0; return 0 if d < 0 else k * sum(a * exp(-(d - s) / w) for s, a, w in ((0, 1, .07), (.13, .85, .06), (.24, .55, .26)) if d >= s)
def hov(t, s=0, a=1.0): return V((.012 * math.sin(1.7 * t + s) + .006 * math.sin(4.1 * t + 2 * s), .015 * math.sin(1.3 * t + 2.1 * s) + .006 * math.sin(3.7 * t + s), .010 * math.sin(1.9 * t + 1.3 * s) + .004 * math.sin(5.3 * t))) * a, V((1.6 * math.sin(1.5 * t + s) + .5 * math.sin(6.1 * t + s), 1.4 * math.sin(1.8 * t + 1.7 * s) + .5 * math.sin(5.2 * t), .8 * math.sin(1.1 * t + s))) * a   # drift, (roll, pitch, yaw) degrees


class Shot:
    def __init__(s): s.keys, s.ups, s.cam, s.only, s.roots = [], [], None, [], []   # keys: (object, t -> (loc, quaternion)); ups: t -> None
    def craft(s, kind, pose, seed=3, drops=2400, spl=0, fast=True, slow=0.0, **k):
        d = place(kind, (0, 0, 0), spin=.5, drops=drops, spl=0, seed=seed, **k); r = d["root"]; r.rotation_mode = "QUATERNION"; s.roots.append(r)
        for o in r.children_recursive:
            if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("canister"): o.visible_shadow = False
        def key(t): p, yaw, pitch, roll = pose(t); return V(p), Euler((math.radians(roll), math.radians(pitch), math.radians(yaw))).to_quaternion()
        s.keys.append((r, key)); d["at"] = lambda t: Matrix.LocRotScale(key(t)[0], key(t)[1], None); d["tail"] = lambda t: d["at"](t) @ d["exit"]
        if fast:
            for i, (o, sp) in enumerate(D.spin_discs(d)): s.ups.append(lambda t, o=o, sp=sp, i=i: setattr(o, "rotation_euler", (0, 0, sp * (t * 57.3 * (1 + .013 * i) + i))))
        else:
            for i, (h, sp) in enumerate(d["props"]): b = h.rotation_euler[2]; s.ups.append(lambda t, h=h, sp=sp, b=b: setattr(h, "rotation_euler", (0, 0, b + sp * slow * t)))
        if spl:
            st = dict(o=None)
            def spray(t):
                if st["o"]: me = st["o"].data; bpy.data.objects.remove(st["o"]); bpy.data.meshes.remove(me)
                q = r.matrix_world.copy(); st["o"] = W.splash(r, spl, int(round(t * FPS)) + 9, .022)
            s.ups.append(spray)
        return d
    def camera(s, f, lens, stop=None, focus=None, shake=0.0):
        """f(t) -> (position, target, roll)"""
        p, l, r = f(0); s.cam = W.camera(p, l, lens, stop, V(l) + V((0, 0, 1e-3)))
        def key(t):
            p, l, r = f(t); n = V((math.sin(7.3 * t) + .6 * math.sin(17.1 * t + 1), math.sin(8.9 * t + 2) + .6 * math.sin(19.7 * t), math.sin(6.1 * t + 4) + .5 * math.sin(15.3 * t))) * shake; return V(p) + n, ((V(l) - V(p)).to_track_quat("-Z", "Y")) @ Quaternion((0, 0, 1), r)
        s.keys.append((s.cam, key)); s.camf = f
        if stop: s.ups.append(lambda t: setattr(s.cam.data.dof, "focus_distance", (V(focus(t) if focus else f(t)[1]) - V(f(t)[0])).length))
    def rain(s, n=(2600, 5200, 5200), box=(3.0, 8.0, 22.0), length=.19, r=.00055, wind=(.10, .16), speed=8.5, near=.55, warp=None, alpha=.17):
        """Rain filling the air round the camera: drops fall and wrap, so it never runs out."""
        g = np.random.default_rng(4); m = P("rainwfilm", (1, 1, 1), 0.0, trans=1, ior=1.333); bsdf(m).inputs["Alpha"].default_value = alpha; k = 5; ob = []
        for N_, B in zip(n, box): v = np.zeros((N_ * (k + 2), 3)); b = np.array([[0, 1 + i, 1 + (i + 1) % k] for i in range(k)] + [[k + 1, 1 + (i + 1) % k, 1 + i] for i in range(k)]); o = W.big("rain", v, (b[None] + (np.arange(N_) * (k + 2))[:, None, None]).reshape(-1, 3), m); o.visible_shadow = False; ob.append((o, g.random((N_, 3)) * B, B, g.random(N_), N_))
        ax = np.array([wind[0], wind[1], -1.0]); ax /= np.linalg.norm(ax); sx = np.cross(ax, [0, 1, 0]); sx /= np.linalg.norm(sx); sy = np.cross(ax, sx); a = np.arange(k) * 2 * pi / k; ringv = np.cos(a)[:, None] * sx + np.sin(a)[:, None] * sy
        def up(t):
            w, v_ = warp(t) if warp else (t, 1.0); cam = np.array(s.camf(t)[0])
            for o, base, B, u, N_ in ob:
                p = (base + ax * speed * w - cam + B / 2) % B - B / 2; d = np.linalg.norm(p, axis=1); rr = r * (.6 + .8 * u) * np.clip(d / 5, 1, 4.5) * (d > near); L_ = np.maximum(length * (.7 + .6 * u) * v_, 2.4 * r)[:, None]; p += cam; vv = np.concatenate([(p - ax * L_ / 2)[:, None], p[:, None] + rr[:, None, None] * ringv[None], (p + ax * L_ / 2)[:, None]], 1); o.data.vertices.foreach_set("co", vv.astype(np.float32).ravel()); o.data.update()
        s.ups.append(up)
    def flash(s, f, bolts=(), lamps=()):   # f(t) lightning level; bolts: (objects, own level or None); lamps lit by it: (light, base, gain)
        def up(t):
            x = f(t); W.H["flash"].default_value = x
            for obs, own in bolts:
                b = own(t) if own else x
                for o in obs: o.hide_render = b < .06
            for l, b0, g in lamps: l.data.energy = b0 + g * x
        s.ups.append(up)
    def water(s, v=26.0): s.ups.append(lambda t: [setattr(h, "default_value", t * v) for h in W.H.get("flow", [])])
    def strand(s, pts, r=.0005, es=6, beads=0, seed=2, clear=True):   # pts(t) -> control points
        st = dict(o=[])
        def up(t):
            for o in st["o"]:
                c = o.data; bpy.data.objects.remove(o); (bpy.data.curves if isinstance(c, bpy.types.Curve) else bpy.data.meshes).remove(c)
            n0 = set(kit.S.collection.objects); W.strand(W.spline(pts(t), 24), r, es, beads, seed); st["o"] = [o for o in kit.S.collection.objects if o not in n0]
        s.ups.append(up)
    def pulse(s, pts, r=.0009, speed=2.6, gap=.55, ln=.09, es=60, sign=1):   # bright pulses sliding along a strand
        st = dict(o=[])
        def up(t):
            for o in st["o"]: c = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(c)
            P_ = W.spline(pts(t), 24); cu = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(P_, P_[1:])])]); A = np.array(P_); at = lambda q: V([np.interp(q, cu, A[:, i]) for i in range(3)]); st["o"] = []
            for c in np.arange((sign * t * speed) % gap - gap, cu[-1], gap):
                a, b = max(0, c), min(cu[-1], c + ln)
                if b - a > .01: st["o"].append(tube([at(a + (b - a) * j / 6) for j in range(7)], [r * math.sin(pi * (j + .5) / 7) ** .5 for j in range(7)], glow("strandpulse", (.62, .82, 1.0), es)))
        s.ups.append(up)


Lm = lambda *a, **k: W.light(*a, **k)
def clear(ls):
    for l in ls: l.data.volume_factor = 0
    return ls
def lamps3(q, k=1.0):   # the three soft lights that carve a drone out of the storm; they do not light the mist
    q = V(q); return clear([Lm("AREA", q + V((-2.2, 1.7, 2.3)), 150 * k, q, 1.1, (.70, .83, 1)), Lm("AREA", q + V((-1.7, -2.4, 1.2)), 80 * k, q, .9, (.55, .74, 1)), Lm("AREA", q + V((2.6, -1.9, 1.5)), 12 * k, q, 1.2, (.7, .84, 1))])


def moon(e, d=(.35, 1, .75), ang=.12):   # the storm's own dim light, raking over the concrete and the water
    l = bpy.data.lights.new("moon", "SUN"); l.energy = e; l.angle = ang; l.color = (.62, .78, 1); l.volume_factor = 0; o = add(bpy.data.objects.new("moon", l)); o.rotation_euler = V(d).to_track_quat("Z", "Y").to_euler(); return o


# ------------------------------------------------------------------ shots
def reveal(s):
    storm(0, (-1, .16, .62), 20, .020); b1 = W.bolt((-420, 130, 600), (-330, 40, 40), 5, .20, 2600); b2 = W.bolt((-560, -80, 640), (-470, -110, 60), 11, .13, 1200, 2); la = lamps3((0, 0, 0)); mo = moon(.2)
    f1, f2 = (lambda t: .46 * strike(t, -.02) + .10 * exp(-t / .5)), (lambda t: .42 * strike(t, 1.42)); s.flash(lambda t: f1(t) + f2(t) + .07, [(b1, f1), (b2, lambda t: f2(t) + (.5 * f1(t) if t < .5 else 0))], [(la[0], 210, 260), (la[1], 130, 120), (la[2], 26, 14), (mo, .10, .55)])
    def a(t): p, r = hov(t, 1); return V((.58, -.06, -.10)) + p, 8 + r.z, 3 + r.y, 2 + r.x
    def b(t): p, r = hov(t, 5); return V((-.55, .36, .33)) + p, -8 + r.z, 3 + r.y, -2 + r.x
    s.craft("fiber", a, spl=1800); s.craft("radio", b, 9, 1800, 1200); s.camera(lambda t: (V((2.16 - .22 * t, .06 + .02 * t, -.36 + .02 * t)), V((-.4, .02, .22)), 0), 27, 5.6, lambda t: (.66, -.06, -.10), .0035); s.rain(warp=lambda t: (t - 1.25 * ramp(t, 2.2, 2.6) ** 2 * .2, 1 - .75 * ramp(t, 2.25, 2.6))); s.water()


def frozen(s):   # time all but stops
    storm(.62, (-.5, 1, .3), 30, .04); W.light("AREA", (-1.4, .75, 1.0), 110, (0, 0, 0), .7, (.72, .85, 1)); W.light("AREA", (-.9, 2.8, 1.5), 60, (0, 0, .1), 2.4, (.55, .76, 1)); W.light("AREA", (-.5, 1.6, .25), 30, (0, 0, 0), .6, (.5, .72, 1)); W.light("AREA", (.3, -.9, 1.3), 9, (0, 0, .03), .6, (.75, .87, 1))
    s.craft("fiber", lambda t: ((-.02, 0, .004 * t), 14 - 1.0 * t, 6, 4 + .4 * t), 3, 4200, 0, False, .5); W.splash(s.keys[0][0], 5200, 8)
    g = np.random.default_rng(3); n = 9000; p = (g.random((n, 3)) - .5) * np.array([3.4, 3.4, 2.6]); p = p[np.linalg.norm(p / np.array([.32, .32, .07]), axis=1) > 1]; import bmesh; me = bpy.data.meshes.new("i"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); bm.to_mesh(me); bm.free(); iv = np.array([a.co[:] for a in me.vertices]); fi = np.array([a.vertices[:] for a in me.polygons]); n = len(p); rr = .0015 * (.5 + 1.0 * g.random(n) ** 2)
    path = lambda t: V((.10, -.60, .30)) if t < -9 else V((.62 * math.cos(math.radians(-88 + 15 * t)), .62 * math.sin(math.radians(-88 + 15 * t)), .20 + .045 * t)); cams = np.array([path(t) for t in np.linspace(-.1, 3.0, 24)]); p = p[np.linalg.norm(p[:, None] - cams[None], axis=2).min(1) > .085]; n = len(p); rr = rr[:n]
    m = P("rainwfroz", (1, 1, 1), 0.0, trans=1, ior=1.333, emit=W.COLD, es=.05); o = W.big("hang", (p[:, None] + iv[None] * rr[:, None, None] * np.array([1, 1, 1.12]) * (1 + g.normal(0, .06, (n, 1, 3)))).reshape(-1, 3), (fi[None] + (np.arange(n) * 42)[:, None, None]).reshape(-1, 3), m); o.visible_shadow = False
    s.keys.append((o, lambda t: (V((0, 0, -.010 * t - .9 * max(0, t - 2.72) ** 2)), Quaternion()))); s.camera(lambda t: (path(t), V((.0, .0, .045)), math.radians(-3 + 2 * t)), 28, 7, lambda t: (.0, -.05, .04)); W.H["flash"].default_value = .62; s.water(.3)


def dive(s):   # down the face of the dam and into the mountain, the portal always ahead
    storm(.16, (-1, .2, .7), 24, .03); W.shift((-W.PX, 0, -W.PZ)); n0 = set(bpy.data.lights); W.tunnel(110, x0=0, dim=5.0); W.fog((26, 26, 14), (8, 0, 3), .0035, .5, falloff=((2, 0, 2), (9, 11, 7), 1.0), name="mist"); W.light("AREA", (-1.0, 0, 3.6), 120, (5, 0, 2.0), 1.6, (.72, .86, 1)).visible_glossy = False; tl = [(l, l.energy) for l in bpy.data.lights if l not in n0]; mo = moon(1.5)
    C = [(37, 7.5, 56), (28.5, 4.6, 38.5), (19.5, 2.0, 20.5), (11.0, .5, 8.2), (3.5, 0, 3.2), (-8, .05, 2.35), (-22, 0, 2.2), (-38, 0, 2.2), (-56, 0, 2.2)]; w = lambda t: .30 * ramp(t, -.6, 4.0) + .70 * ez(ramp(t, -.9, 4.6)); P0 = lambda t: curve(C, w(t))
    def look(t): p = P0(t); k = ez(ramp(-p.x, -10, 4)); return lerp(V((-3, 0, 2.6)), p + V((-10, 0, -.28)), k)
    def axes(t): d = (look(t) - P0(t)).normalized(); r = d.cross(V((0, 0, 1))).normalized(); return d, r, r.cross(d)
    def pose(ahead, side, up, sd):
        def f(t):
            d, r, u = axes(t); h, a = hov(t * 1.7, sd, 1.8); q = P0(t) + d * ahead + r * (side + .05 * math.sin(2.1 * t + sd)) + u * up + h; pitch = math.degrees(math.asin(-d.z)); return q, 180 + math.degrees(math.atan2(-d.y, -d.x)) + a.z, 13 + pitch * .42 + a.y, a.x * 2 + 13 * math.sin(2.0 * t + sd)
        return f
    a, b = pose(1.62, .12, -.20, 1), pose(2.75, -.46, .02, 5); s.craft("fiber", a, spl=1500); s.craft("radio", b, 9, 1800, 1000)
    for o, e, z in (((-.6, 1.3, 1.5), 34, .8), ((-.9, -1.6, .7), 22, .7), ((1.6, .2, 1.0), 9, .8)): l = Lm("AREA", (0, 0, 0), e, None, z, (.66, .82, 1)); l.rotation_mode = "QUATERNION"; s.keys.append((l, lambda t, o=o: (a(t)[0] + V(o), (-V(o)).to_track_quat("-Z", "Y"))))
    s.camera(lambda t: (P0(t), look(t), math.radians(7 * math.sin(1.5 * t + .5) * (1 - ramp(t, 1.8, 2.8)))), 20, 4, lambda t: a(t)[0], .006); s.rain(n=(1800, 4200, 5200), speed=7, wind=(.2, .1)); st = lambda t: .30 * strike(t, .20) + .22 * strike(t, 1.35) + .14; bb = W.bolt((-240, 60, 520), (-160, 40, 90), 31, .16, 2200); s.flash(st, [(bb, lambda t: st(t) - .14)], [(mo, .22, 1.1)]); s.water()
    s.ups.append(lambda t: [setattr(l, "energy", e * lerp(1, .17, ez(ramp(-P0(t).x, -9, 1)))) for l, e in tl])
    rn = [o for o in bpy.data.objects if o.name.startswith("rain")]; print("RAIN", len(rn)); s.ups.append(lambda t: [setattr(o, "hide_render", P0(t).x < -1.5) for o in rn])   # no rain under the mountain


def tunnel_base(dim=.30, x0=44, length=130, fogd=.010): W.sky(0, 0); W.tunnel(length, x0=x0, dim=dim); W.fog((length + 20, 4.6, 5.0), (x0 - length / 2, 0, 2.5), fogd, .5)
def ringset(s, c, f, src=None):   # waves that ride with the sender
    src = src or [dict()]; h = W.rings([kit.MC["tunc"], kit.MC["tunf"]], [dict(dict(c=(0, 0, 1.6)), **q) for q in src])
    def up(t):
        for k, x in enumerate(h):
            q, ph, e = f(t, k)
            for i in x["c"]: i.default_value = q
            for i in x["ph"]: i.default_value = ph
            for i in x["es"]: i.default_value = e
    s.ups.append(up)
def shells(s, c, rate=1.7, gap=.55, n=3, a=.5, broken=.4, es=1.6, fade=2.2):   # the same fronts in the air near the antennas
    ws = [W.wave((0, 0, 0), 1.0, 1.0, broken=broken, es=es) for _ in range(n)]; em = [next(x for x in w.data.materials[0].node_tree.nodes if x.type == "EMISSION") for w in ws]; base = [(w.data.materials[0], e) for w, e in zip(ws, em)]; hs = []
    for m, e in base: l = e.inputs[1].links[0]; src = l.from_socket; g = N(m, "Math", _operation="MULTIPLY"); m.node_tree.links.remove(l); L(m, src, g.inputs[0]); L(m, g.outputs[0], e.inputs[1]); hs.append(g.inputs[1])
    def up(t):
        q = V(c(t))
        for i, (w, h) in enumerate(zip(ws, hs)): x = ((t * rate + i) % n) * gap + .10; w.location = q; w.scale = (x,) * 3; h.default_value = a * exp(-x * fade) * min(1, (x - .1) * 6)
    s.ups.append(up)
def lights_on(s, f, spec):   # lights that travel with a drone: (offset, energy, size, colour)
    for o, e, z, c in spec: l = Lm("AREA", (0, 0, 0), e, None, z, c); s.only.append(l); l.rotation_mode = "QUATERNION"; s.keys.append((l, lambda t, o=o: (V(f(t)) + V(o), (-V(o)).to_track_quat("-Z", "Y"))))
KEY = [((-1.4, .4, 1.5), 30, .5, (.6, .78, 1)), ((1.4, -1.5, .8), 11, .5, (.7, .84, 1)), ((-.9, -1.4, .2), 13, .4, (.5, .72, 1))]


def flight(t, v=2.4, sd=5, y=.1): h, r = hov(t, sd, 1.3); return V((-18 + v * t, y, 1.6)) + h, 4 + r.z * 2, 9 + r.y, r.x * 1.6
def radio(s):   # commands and video leave as waves
    tunnel_base(); f = lambda t: flight(t); s.craft("radio", f, 9, 2200); c = lambda t: f(t)[0] + V((-.10, 0, .02)); ringset(s, c, lambda t, k: (c(t), t * 1.7, 9 * ez(ramp(t, .15, .8)))); shells(s, c); lights_on(s, lambda t: f(t)[0], KEY); s.camera(lambda t: (f(t)[0] + V((1.25 + .16 * t, -.62 + .22 * t, -.42 + .02 * t)), f(t)[0] + V((-.45, .02, .12)), math.radians(2)), 24, 3.2, lambda t: f(t)[0], .004)


def waves(s):   # from low behind: the rings run ahead over wall and water
    tunnel_base(); f = lambda t: flight(t, 2.8, 2, -.05); s.craft("radio", f, 9, 2200); c = lambda t: f(t)[0] + V((-.10, 0, .02)); ringset(s, c, lambda t, k: (c(t), t * 1.7, 11), [dict(reach=7.0, broken=.4)]); shells(s, c, a=.6); lights_on(s, lambda t: f(t)[0], [((1.5, .6, 1.4), 30, .5, (.6, .78, 1)), ((-1.2, -1.5, .5), 16, .5, (.7, .84, 1)), ((-1.1, 1.3, -.7), 11, .5, (.55, .75, 1)), ((.8, -.9, -.6), 7, .4, (.8, .9, 1))]); s.camera(lambda t: (f(t)[0] + V((-1.35 + .22 * t, .80 - .45 * t, -.95 + .16 * t)), f(t)[0] + V((.9, -.05, .10)), math.radians(-6 + 3 * t)), 19, 4, lambda t: f(t)[0], .004)


def pull(s):   # racing back towards the pilot: every wall takes a bite, and the waves thin out to nothing
    tunnel_base(dim=.24); f = lambda t: (flight(0, 0, 5)[0] + V((.5 * t, 0, 0)) + hov(t, 5)[0], 10, 4 + hov(t, 5)[1].y, 5 * math.sin(2 * t)); s.craft("radio", f, 9, 2200); c = lambda t: f(t)[0] + V((-.10, 0, .02)); ringset(s, c, lambda t, k: (c(t), t * 1.9, lerp(13, 8, ramp(t, 1, 3.7))), [dict(reach=8.0, broken=2.2, gap=.70)]); shells(s, c, a=.4, broken=.9); lights_on(s, lambda t: f(t)[0], KEY); go = lambda t: 1.3 + 17 * ez(ramp(t, .35, 4.4)) ** 1.35; s.camera(lambda t: (V((-18 + go(t), -.55 + .5 * ramp(t, 0, 2), 1.15 + .45 * ramp(t, 0, 3))), V((-18.6, .06, 1.72)), math.radians(4 * math.sin(t))), 21, 4, lambda t: f(t)[0], .006)


def crowd(s):   # other senders, other waves, all at once
    tunnel_base(); f = lambda t: (V((-18 + .3 * t, .1, 1.58)) + hov(t * 2.2, 5, 1.8)[0], 12 + 6 * math.sin(3 * t), -4 + 5 * math.sin(4.2 * t), 8 * math.sin(3.3 * t + 1)); s.craft("radio", f, 9, 2200); c = lambda t: f(t)[0] + V((-.10, 0, .02)); W_ = (.55, .62, .70); src = [dict(broken=1.6), dict(col=W_, broken=1.8, gap=.38, reach=5), dict(col=W_, broken=1.8, gap=.47, reach=5), dict(col=W_, broken=1.8, gap=.31, reach=5)]; pp = [None, (-15.4, 1.9, 2.6), (-20.5, -1.9, .7), (-17.0, -1.4, 3.9)]
    ringset(s, c, lambda t, k: (c(t) if k == 0 else pp[k], t * (1.7 if k == 0 else 2.4 + .3 * k) + k * .3, 8 * (1 - .5 * ramp(t, .8, 1.8)) if k == 0 else 6.0 * ez(ramp(t, .10 + .28 * k, .35 + .28 * k))), src); shells(s, c, a=.35, broken=1.0); lights_on(s, lambda t: f(t)[0], KEY); s.camera(lambda t: (f(0)[0] + V((1.62 - .10 * t, -.36, -.36)), f(t)[0] + V((-.4, 0, .10)), math.radians(-4 + 5 * t)), 23, 3.2, lambda t: f(t)[0], .010)


def fpv(s):   # what the pilot sees
    tunnel_base(dim=.8); l = Lm("SPOT", (0, 0, 0), 260, None, .05, (.82, .91, 1), angle=74, blend=1.0); l.rotation_mode = "QUATERNION"; s.keys.append((l, lambda t: (V((-18 + 5.0 * t, .10 + .25 * math.sin(2.0 * t), 1.45)), V((1, .02 * math.sin(3 * t), .02)).to_track_quat("-Z", "Y")))); s.camera(lambda t: (V((-18 + 5.0 * t, .10 + .25 * math.sin(2.0 * t), 1.55 + .08 * math.sin(3 * t))), V((-8 + 5.0 * t, .3 * math.sin(1.7 * t + 1), 1.75)), math.radians(9 * math.sin(2.4 * t))), 15, None, None, .012)


def light(s):   # lost, and overtaken without a flicker
    tunnel_base(dim=.34); a = lambda t: (V((-18.15, .43, 1.33)) + hov(t, 5, 1.2)[0], 8 + 3 * math.sin(.9 * t), -3 + 3 * math.sin(1.7 * t), 6 * math.sin(1.3 * t)); d1 = s.craft("radio", a, 9, 2200, led_es=5); x = lambda t: -16.72 - .34 * t - .125 * t * t; h = lambda t: hov(t, 2, .35)
    f = lambda t: (V((x(t), -.30 + .03 * t, 1.60 + .02 * t)) + h(t)[0], 183 + h(t)[1].z, 8 + h(t)[1].y, 5 - 2 * t + h(t)[1].x); d = s.craft("fiber", f, 3, 3200); E_ = V((-15.1, -.62, .86)); pts = lambda t: (lambda q: [q, q + V((.12, -.004, -.02)), lerp(q, E_, .38) + V((0, 0, -.05)), lerp(q, E_, .70) + V((0, 0, -.05)), E_])(d["tail"](t)); s.strand(pts, .0007, 9, 50); s.pulse(pts, .0013, 3.0, .42, .08, 40); lights_on(s, lambda t: f(t)[0], [((-1.6, .5, 1.5), 26, .6, (.68, .83, 1)), ((-1.2, -1.5, .1), 10, .5, (.45, .70, 1)), ((1.5, -.5, 1.1), 14, .6, (.7, .84, 1))]); lights_on(s, lambda t: (-18.15, .43, 1.33), [((-1.2, .5, 1.4), 14, .5, (.6, .78, 1)), ((1.4, .8, .8), 6, .5, (.7, .84, 1))]); s.camera(lambda t: (V((-16.10 + .10 * t, .05 - .05 * t, 1.42 + .02 * t)), V((-19.2, .10 - .03 * t, 1.58)), 0), 26, 3.5, lambda t: (max(-19.0, min(-17.3, x(t))), 0, 1.5), .002)


def strand(s):   # down the line to a hair of glass
    tunnel_base(dim=.34, x0=3, length=80); h = lambda t: hov(t, 2, .4); f = lambda t: (V((-.42 - .10 * t - .10 * t * t, .10, 1.62)) + h(t)[0], 193 - 2 * t + h(t)[1].z, 6 + h(t)[1].y, -8 + 2 * t + h(t)[1].x); d = s.craft("fiber", f, 3, 2600); far = [(-.10, .02, 1.505), (.12, -.045, 1.43), (.30, -.15, 1.375), (.62, -.36, 1.33)]
    def pts(t): q = d["tail"](t); return [q, q + V((.12, -.012, -.022)), *([] if q.x > -1.1 else [lerp(q + V((.12, -.012, -.022)), V(far[0]), .5) + V((0, 0, -.02))]), *[V(p) + V((0, 0, .0012 * math.sin(9 * t + 2 * i))) for i, p in enumerate(far)]]
    s.strand(pts, .00045, 5, 60); s.pulse(pts, .00085, 1.9, .36, .06, 34, 1); lights_on(s, lambda t: f(t)[0], [((-2.1, .8, 1.3), 60, .7, (.72, .85, 1)), ((-1.7, -1.6, 0), 20, .6, (.5, .72, 1)), ((1.5, .8, .8), 9, .7, (.72, .85, 1))]); W.light("AREA", (-.5, .7, 1.75), 3.2, (.12, -.05, 1.43), .3, (.72, .86, 1)); W.light("AREA", (-.2, -.7, 1.2), 1.2, (.12, -.05, 1.43), .25, (.4, .66, 1)); k = lambda t: ez(ramp(t, .6, 4.3)); z = lambda t: ez(ramp(t, 4.55, 5.15)) ** 2
    tip = V((.055, -.020, 1.4505)); s.camera(lambda t: (lerp(lerp(V((.62, .05, 1.505)), V((.205, .045, 1.462)), k(t)), tip + V((.012, .004, .002)), z(t)), lerp(lerp(V((-.5, .02, 1.585)), V((-.02, -.005, 1.468)), k(t)), tip + V((-.05, .017, .018)), z(t)), math.radians(-7 * k(t))), 27, 9, lambda t: lerp(V((-.18, 0, 1.5)), V((.06, -.022, 1.4495)), k(t)), .0006)


def glass(s):   # riding the light: video one way, commands the other
    W.sky(0, 0); W.glass_core(length=190, t=0); x = lambda t: 6 + 14 * t + 1.55 * t * t; a = 36.45 - 31.40
    s.ups.append(lambda t: (W.pulses(t * 1.75, 1.6 * ez(ramp(t, a - .25, a + .3)), x(t) - 14, x(t) + 95), setattr(W.H["wall"], "default_value", (-t * .9, 0, 0)))); s.camera(lambda t: (W.path(x(t)) + V((0, .12 * math.cos(.8 * t), -.20 * math.cos(.6 * t))), W.path(x(t) + 15), math.radians(20 * math.sin(.7 * t))), 15, None, None, .004)


def city(s):   # out of the street and over a city wired with light, to the sea
    import city as Y; W.sky(.030, 0, (-1, .25, .22), 26, rot=.6, gain=.62); Y.city(); Y.network(); b1 = W.bolt((-3000, 640, 1500), (-2800, 520, 0), 9, 5.0, 900); b2 = W.bolt((-4200, -500, 1700), (-4000, -380, 0), 19, 4.0, 500, 1); W.haze(3400, (.007, .010, .016), 1.6); f1, f2 = (lambda t: .30 * strike(t, .55)), (lambda t: .34 * strike(t, 2.35)); s.flash(lambda t: f1(t) + f2(t) + .06, [(b1, lambda t: f1(t) + (f2(t) if t > 2.6 else 0)), (b2, f2)]); st = dict(o=[])
    def traffic(t):
        for o in st["o"]: c = o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        m = glow("citypulse", (.55, .78, 1.0), 160); ms = glow("seapulse", (.22, .52, 1.0), 26); st["o"] = []
        for c in np.arange(1900 - (t * 620) % 260, -4200, -260):
            L_ = 70 if c > -150 else 120; st["o"].append(tube([(c - k * L_ / 6, Y.sea_y(c - k * L_ / 6), 3.2) for k in range(7)], 3.2 if c > -150 else 2.2, m if c > -150 else ms, smooth=False))
    sun = bpy.data.lights.new("rim", "SUN"); sun.energy = .07; sun.angle = .5; sun.color = (.62, .78, 1); so = bpy.data.objects.new("rim", sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = V((1, -.05, -.34)).to_track_quat("-Z", "Y").to_euler()   # low light from behind the horizon, so the waves show
    s.ups.append(traffic); go = lambda t: ez(ramp(t, -.9, 4.9)); s.camera(lambda t: (V((lerp(1230, -260, go(t)), 3 * (1 - go(t)), lerp(128, 235, go(t)))), lerp(V((420, 0, 34)), V((-2500, 0, -40)), go(t)), math.radians(5 * (1 - go(t)))), 23, None, None, .10); s.rain(n=(1200, 3000, 3000), speed=9, near=.8)


def spool(s):   # the line is only as long as the spool
    s.ups.append(lambda t: setattr(s.cam.data, "shift_y", .112 * (lambda x: x * x * (3 - 2 * x))(ramp(t, 1.2, 3.9))))   # the view drifts up, so the logo stays clear of the caption
    tunnel_base(dim=.30); h = lambda t: hov(t, 2, .35); f = lambda t: (V((-18 + .5 * t, 0, 1.62)) + h(t)[0], 2 + h(t)[1].z, 4 + h(t)[1].y, -3 + h(t)[1].x); d = s.craft("fiber", f, 3, 3200); w = d["wind"]; c0 = V((-.052, 0, -.056)); up0 = lambda t: lerp(1.0, .56, ramp(t, 0, 3.4))
    def sh(t): k = up0(t); w.scale = (1, k, k); w.location = V((0, 0, c0.z * (1 - k)))
    s.ups.append(sh); pts = lambda t: [d["tail"](t), d["tail"](t) + V((-.09, .006 * math.sin(30 * t), -.01 + .006 * math.cos(30 * t))), d["tail"](t) + V((-.45, .02, -.07)), d["tail"](t) + V((-1.6, .1, -.28)), (-26, .1, 1.1)]; s.strand(pts, .0005, 7); s.pulse(pts, .0010, 3.0, .5, .08, 34); lights_on(s, lambda t: f(t)[0], [((-1.0, -1.1, .5), 26, .4, (.80, .90, 1)), ((.7, -1.3, -.5), 12, .35, (.45, .70, 1)), ((-.6, 1.2, 1.2), 44, .5, (.62, .80, 1)), ((-.2, -.5, -.9), 6, .3, (.7, .85, 1))]); s.camera(lambda t: (f(t)[0] + V((-.26 + .05 * t, -.29 + .012 * t, -.085 + .006 * t)), f(t)[0] + V((-.060 + .008 * t, 0, -.040)), math.radians(-5 + 2 * t)), 30, 6.3, lambda t: f(t)[0] + V((-.055, -.034, -.05)), .0008)


def snag(s):   # and it can catch
    tunnel_base(dim=.45); X = -18.0; px = X + .5 * 3 - 0; r = .06; fx_ = min((44 - (i + .5) * 3.0 for i in range(43)), key=lambda q: abs(q + 18)); q0 = V((fx_ - .075, W.TW - .16 - .070, .95 + .052)); f = lambda t: (V((fx_ + 1.7 + .10 * math.sin(3 * t), .55, 1.62)) + hov(t * 2, 2, 1.2)[0], -6, -6 + 4 * math.sin(5 * t), 5 * math.sin(4 * t)); d = s.craft("fiber", f, 3, 1800); tw = lambda t: .0035 * exp(-((t * 2.2) % 1.0) * 3) * math.sin(70 * t); box((.012, .10, .085), dsteel(), q0 + V((.010, .055, -.036)), (0, 0, 0), .003); W.flange_detail(fx_)
    pts = lambda t: [d["tail"](t), lerp(d["tail"](t), q0, .5) + V((0, 0, tw(t))), q0 + V((.010, -.004, .012)), q0 + V((-.004, 0, .010)), q0 + V((-.03, -.012, -.06)), q0 + V((-.25, -.10, -.34)), q0 + V((-1.4, -.5, -.86))]; s.strand(pts, .0005, 7, 24); s.pulse(pts, .0010, 2.4, .5, .07, 30); W.light("AREA", q0 + V((.5, -.8, .7)), 3.2, q0, .3, (.75, .87, 1)); W.light("AREA", q0 + V((-.7, -.3, .5)), 2.6, q0, .25, (.4, .66, 1)); lights_on(s, lambda t: f(t)[0], KEY); s.camera(lambda t: (q0 + V((-.30 + .03 * t, -.30 + .02 * t, .16)), q0 + V((.10, -.02, .035)), math.radians(4)), 28, 4.5, lambda t: q0, .0012)


def duel(s, kind):   # the same storm, one and then the other
    storm(0, (-1, .16, .62), 20, .020); b = W.bolt((-420, 130, 600), (-330, 40, 40), 25, .20, 2600); la = lamps3((0, 0, 0)); mo = moon(.3); st = lambda t: .42 * strike(t, .72 if kind == "radio" else .55) + .08; s.flash(st, [(b, lambda t: st(t) - .08)], [(la[0], 210, 220), (la[1], 125, 100), (la[2], 24, 12), (mo, .10, .55)]); s.water(); s.rain()
    h = lambda t: hov(t, 5 if kind == "radio" else 1, .7)
    if kind == "radio": f = lambda t: (V((.35, .02, .02)) + h(t)[0], -14 + h(t)[1].z, 3 + h(t)[1].y, -3 + h(t)[1].x); s.craft("radio", f, 9, 2600, 1500); shells(s, lambda t: f(t)[0] + V((-.1, 0, .03)), 1.5, .62, 4, 1.5, 0, 2.2, 1.15); s.camera(lambda t: (V((1.98 - .10 * t, -.28 + .05 * t, -.16)), V((-.1, .02, .16)), math.radians(2)), 27, 5.6, lambda t: f(t)[0], .003)
    else: f = lambda t: (V((.30, .02, .04)) + h(t)[0], 158 + h(t)[1].z, 3 + h(t)[1].y, 3 + h(t)[1].x); d = s.craft("fiber", f, 3, 2600, 1500); pts = lambda t: [d["tail"](t), d["tail"](t) + V((.12, -.03, -.03)), d["tail"](t) + V((.42, -.10, -.22)), d["tail"](t) + V((.75, -.22, -.62)), d["tail"](t) + V((1.0, -.5, -1.6))]; s.strand(pts, .0007, 9, 30); s.pulse(pts, .0015, 2.2, .34, .07, 46, -1); s.camera(lambda t: (V((1.72 - .08 * t, .30 - .06 * t, .06)), V((-.1, -.02, .06)), math.radians(-2)), 27, 5.6, lambda t: f(t)[0], .003)
def say_waves(s): duel(s, "radio")
def say_light(s): duel(s, "fiber")


def final(s):   # out of the mist, the storm behind it
    storm(0, (-1, .10, .78), 24, .022); b1 = W.bolt((-330, 60, 620), (-300, 26, 40), 21, .20, 2600); b2 = W.bolt((-380, -120, 620), (-340, -70, 60), 15, .12, 1200, 2); z = -34; z0 = V((0, 0, z)); la = clear([Lm("AREA", z0 + V((-2.0, 1.2, 2.2)), 1, z0, 1.0, (.70, .83, 1)), Lm("AREA", z0 + V((-1.6, -2.0, .6)), 1, z0, .9, (.5, .72, 1)), Lm("AREA", z0 + V((1.6, -1.2, .7)), 9, z0, .8, (.7, .84, 1)), Lm("AREA", z0 + V((1.2, .5, -1.4)), 5, z0, .8, (.4, .66, 1))])
    f1, f2, f3 = (lambda t: .36 * strike(t, 1.05)), (lambda t: .34 * strike(t, 2.35)), (lambda t: .16 * strike(t, 3.9)); s.flash(lambda t: f1(t) + f2(t) + f3(t) + .032, [(b1, f1), (b2, f2)], [(la[0], 200, 240), (la[1], 120, 90), (moon(.3), .09, .50)]); rise = lambda t: -.62 * (1 - ez(ramp(t, -.35, 2.3))); h = lambda t: hov(t, 1, .6)
    f = lambda t: (z0 + V((0, 0, rise(t))) + h(t)[0], 6 + h(t)[1].z, -4 * ez(ramp(t, 1, 2.5)) + h(t)[1].y, 3 + h(t)[1].x); d = s.craft("fiber", f, 3, 3200, 1600); pts = lambda t: (lambda q: [q, q + V((-.2, 0, -.03)), q + V((-1.2, .25, -.6)), q + V((-3.5, .3, -2.4)), q + V((-8, -.4, -5))])(d["tail"](t)); s.strand(pts, .0006, 14); s.pulse(pts, .0013, 3.5, .6, .10, 50)
    s.camera(lambda t: (z0 + V((1.12 + .05 * t, .05 - .02 * t, -.34 + .02 * t)), z0 + V((-.6, 0, .20 + .02 * t)), 0), 23, 6.3, lambda t: f(t)[0], .0025); s.rain(); s.water()


STALE = dict(final=1798702454, dive=1798702522)   # shots changed at this time: older frames are rendered again


def run(out, w, spp, spec):
    name, *r = spec.split(":"); t0, t1 = SH[name]; f0, f1 = round(t0 * FPS), round(t1 * FPS); step = int(r[1]) if len(r) > 1 else 1; fr = range(f0, f1, step)
    if r and r[0]: a, b = r[0].split("-"); fr = range(max(f0, int(a)), min(f1, int(b) + 1), step)
    fr = [f for f in fr if len(r) > 2 or not os.path.exists(f"{out}/{f:04d}.png") or os.path.getmtime(f"{out}/{f:04d}.png") < STALE.get(name, 0)]   # a third field, "redo", renders over old frames
    if not fr: return print("SKIP", spec, flush=True)
    t_ = time.time(); kit.MC.clear(); W.H.clear(); kit.reset(w, w * 16 // 9, spp); S = kit.S; c = S.cycles; c.volume_biased = True; c.volume_max_steps = 256; c.volume_bounces = 1; c.transparent_max_bounces = 20; c.max_bounces = 10; c.transmission_bounces = 8; c.adaptive_threshold = .02; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; s = Shot(); globals()[name](s); S.view_settings.exposure = dict(radio=.5, waves=.5, pull=.5, crowd=.5, light=.55, strand=.5, spool=.6, snag=.45, fpv=.7, final=.12, reveal=.3, city=.5, glass=.3, dive=.45).get(name, .4)
    if s.only and s.roots:   # the drone's own lights touch only the drones: no lamp shapes on the walls or in the water
        cl = bpy.data.collections.new("craft"); [cl.objects.link(o) for r_ in s.roots for o in (r_, *r_.children_recursive)]
        for l in s.only: l.light_linking.receiver_collection = cl
    for o, k in s.keys:
        o.rotation_mode = "QUATERNION"; pq = None
        for f in range(min(fr) - 1, max(fr) + 2):
            p, q = k(f / FPS - t0)
            if pq and pq.dot(q) < 0: q = -q
            pq = q.copy(); o.location = p; o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    print("BUILD", name, "%.0fs" % (time.time() - t_), len(fr), flush=True)
    for f in fr:
        if os.path.exists(f"{out}/STOP"): return
        t2 = time.time(); S.frame_set(f); [u(f / FPS - t0) for u in s.ups]; S.render.filepath = f"{out}/{f:04d}.png.tmp.png"; bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, f"{out}/{f:04d}.png"); print("FR", name, f, "%.1fs" % (time.time() - t2), flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(a[0], exist_ok=True); [run(a[0], int(a[1]), int(a[2]), x) for x in a[3:]]
