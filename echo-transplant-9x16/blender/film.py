"""The Transplant, frame by frame.  blender -b --factory-startup --python film.py -- OUT W H SAMPLES FRAMES...   (0-1037, or 0 30 60)
Every shot has a set that stands still and a part that is rebuilt for each frame. Times are seconds on the voiceover."""
import bpy, math, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import theatre as T
from theatre import *
FPS, END = 30, 34.6
cl = lambda x: max(0.0, min(1.0, x)); sm = lambda a, b, x: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(cl((x - a) / (b - a))); out = lambda a, b, x: 1 - (1 - cl((x - a) / (b - a))) ** 3; inn = lambda a, b, x: cl((x - a) / (b - a)) ** 2.4; mix = lambda a, b, k: a + (b - a) * k
vm = lambda a, b, k: V(a).lerp(V(b), k)
def wob(t, s, a=1.0): return a * (math.sin(t * 1.7 + s) * .55 + math.sin(t * 2.9 + s * 2.3) * .3 + math.sin(t * 5.3 + s * 4.1) * .15)
def path(t, ks):   # smooth through (time, value) keys
    if t <= ks[0][0]: return V(ks[0][1])
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if t <= b: return vm(p, q, sm(a, b, t))
    return V(ks[-1][1])


# ------------------------------------------------------------------ moving things
def ring(name, col, power):
    n = MC["g_" + name].node_tree.nodes; n["lv"].inputs["To Min"].default_value = .52 * power * T.GL; n["lv"].inputs["To Max"].default_value = .95 * power * T.GL; e = n["rp"].color_ramp.elements; e[0].color = (*[k * .9 for k in col], 1); e[1].color = (*[min(1, k + .06 * (1 - k)) for k in col], 1)
def em(name, es, col=None):
    i = bsdf(MC[name]).inputs; i["Emission Strength"].default_value = es * T.GL
    if col: i["Emission Color"].default_value = (*col, 1)
def light(name): return bpy.data.objects[name].data


class Theatre:   # base set with handles
    def __init__(s, rim=(.25, .65, 1.0), lamp_at=(.35, 1.5, 4.55), drip=(-2.0, 3.0), energy=5200, front=150, sheet=True, lamp_on=True):
        room(); s.e = energy
        if sheet: table()
        n0 = set(bpy.data.objects)
        if lamp_on: lamp(lamp_at, V((0, 0, .5)) - V(lamp_at), 1.0, energy=energy)
        s.lamp = list(set(bpy.data.objects) - n0)
        s.r1 = area((-4.5, 4.5, 3.2), (0, 0, .5), 2.2, 260, rim); s.r2 = area((4.6, 3.8, 2.4), (0, 0, .6), 1.6, 170, rim); s.fr = area((2.6, -5.5, 3.2), (0, 0, .5), 2.6, front, (.72, .86, 1.0)); s.f0 = front
        if drip: stand(drip)
        n0 = set(bpy.data.objects); motes(60); s.dust = empty()
        for o in set(bpy.data.objects) - n0 - {s.dust}: o.parent = s.dust
        c = bpy.data.cameras.new("cam"); c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.dof.use_dof = True; s.cam = add(bpy.data.objects.new("cam", c)); s.cam.rotation_mode = "QUATERNION"; S_().camera = s.cam

    def key(s, k, front=None):
        light("lamp").energy = s.e * k; em("g_bulb", 100 * k); s.fr.data.energy = s.f0 * (k if front is None else front)

    def look(s, t, at, to, lens, focus, f=.8, roll=0.0, shake=1.0):
        a = .010 * shake; at, to = V(at) + V((wob(t, 1, a), wob(t, 2, a), wob(t, 3, a))), V(to) + V((wob(t, 4, a), wob(t, 5, a), wob(t, 6, a))); d = (to - at).normalized(); c = s.cam.data; s.cam.location = at; s.cam.rotation_quaternion = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll); c.lens = lens; c.dof.focus_distance = (V(focus) - at).dot(d); c.dof.aperture_fstop = f
        s.dust.location = (.05 * t, .03 * math.sin(t), .045 * t); s.dust.rotation_euler = (0, 0, .02 * t)
def S_(): return T.S


def quiet(*obs):   # keep these out of reflections, so a screen stays readable
    for o in obs: o.visible_glossy = False


def splines(name, lines, mat, smooth=True, res=3):   # many tapering strands in one object; lines: [(points, radii)]
    if not lines: return
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1; cu.bevel_resolution = 2; cu.resolution_u = res
    for pts, rad in lines:
        s = cu.splines.new("NURBS" if smooth and len(pts) > 3 else "POLY"); s.points.add(len(pts) - 1)
        for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = rad[i]
        if s.type == "NURBS": s.use_endpoint_u = True; s.order_u = 4
    cu.materials.append(mat); return add(bpy.data.objects.new(name, cu))


def fountain(t, on, off, at, d, rate, col=(1, .34, .06), seed=1, spread=.6, speed=3.2, life=.42, w=1.0, grav=5.0):
    """sparks thrown from `at` (a point, or a function of time) between on and off"""
    if t < on or t > off + life: return
    L1, L2 = [], []; g = splines
    rate *= 1.5
    for i in range(int((min(t, off) - on) * rate) + 1):
        b = on + i / rate; age = t - b; r = random.Random(seed * 9973 + i); lf = life * r.uniform(.35, 1)
        if age < 0 or age > lf: continue
        a = V(at(b) if callable(at) else at); u = (V(d).normalized() + V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * spread).normalized() * speed * r.uniform(.25, 1.1); pos = lambda q: a + u * q * (1 - .55 * q) - V((0, 0, .5 * grav * q * q)); q0 = max(0, age - .034); k = w * (.35 + .75 * r.random() ** 2.2) * (1 - .6 * age / lf); (L1 if age < lf * .5 else L2).append(([pos(q0), pos((q0 + age) / 2), pos(age)], [.0003, .0013 * k, .0024 * k]))
    g("sp1", L1, glow("sph" + str(seed), tuple(.75 * c + .25 for c in col), 80), False); g("sp2", L2, glow("spc" + str(seed), col, 34), False)


def monitor2(at, face, size, t, beats, col, rate, sig, tag, sweep=2.6, dead=99.0, card=None):   # a sweeping heart trace; beats: times on the voiceover
    r = empty(at); r.rotation_euler = (pi / 2, 0, math.atan2(V(face).x - V(at).x, -(V(face).y - V(at).y))); W, H = size; box((W + .22, H + .22, .16), dark(), (0, 0, -.09), bev=.05, parent=r); box((W, H, .01), P("screen", (.002, .004, .006), .12, coat=1, emit=(.004, .010, .014), es=1), (0, 0, -.003), bev=0, parent=r); key = "%d_%d" % (int(col[0] * 99), int(col[1] * 99)); g, dim, mid = glow("trace" + key, col, 9), glow("dim" + key, col, .22), glow("mid" + key, col, 3.4)
    lt = area((0, 0, 0), (0, 0, 1), W * .8, 30, col, H * .8); lt.parent = r; lt.location = (0, 0, .05); lt.rotation_euler = (pi, 0, 0)
    bsdf(MC["screen"]).inputs["Roughness"].default_value = .38; bsdf(MC["screen"]).inputs["Coat Weight"].default_value = .15
    if card: card(r, W, H, g, dim, mid, t); return r
    for i in range(1, 12): box((.004, H * .92, .001), dim, (-W / 2 + i * W / 12, 0, .004), bev=0, parent=r)
    for i in range(1, 8): box((W * .97, .004, .001), dim, (0, -H / 2 + i * H / 8, .004), bev=0, parent=r)
    x0, w, y0, h = -W * .465, W * .70, H * .06, H * .33; n = 760; head = (t / sweep) % 1.0
    for c, amp, lag, mm in ((y0, h, 0, g), (y0 - H * .33, h * .30, .15, mid)):
        for a, b in ((0.0, head), (head + .05, 1.0)):
            if b - a < .01: continue
            pts = []
            for i in range(int(a * n), int(b * n)):
                u = i / (n - 1); q = t - (head - u) * sweep if u <= head else t - (head + 1 - u) * sweep; e = sum(ecg((q - lag - bt) / 2.6, [0]) for bt in beats if abs(q - lag - bt) < .8); pts.append((x0 + w * u, c + amp * e + (.007 * math.sin(q * 41) if q < dead else 0)))
            if len(pts) < 3: continue
            v = []
            for i, (x, y) in enumerate(pts):
                (x1, y1), (x2, y2) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; dx, dy = x2 - x1, y2 - y1; l = math.hypot(dx, dy) or 1; th = .013 * (.45 + .55 * i / len(pts) if a == 0 else .40); v += [(x - dy / l * th, y + dx / l * th, .008), (x + dy / l * th, y - dx / l * th, .008)]
            mesh("ecg", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)], mm, r, smooth=False)
            if a == 0: lathe([(0, .012), (.035, .012)], glow("dot" + key, tuple(.5 + .5 * k for k in col), 25), (*pts[-1], 0), seg=20, parent=r)
    tx = W * .27; text("HR", H * .075, mid, (tx, H * .285, .01), (0, 0, 0), r); text(rate, H * .34, g, (tx - .02, H * .03, .01), (0, 0, 0), r); text("SIGNAL", H * .06, mid, (tx, -H * .10, .01), (0, 0, 0), r); text(sig, H * .16, g, (tx - .01, -H * .27, .01), (0, 0, 0), r); text("PATIENT 001   " + tag, H * .062, mid, (x0, H * .405, .01), (0, 0, 0), r); text("03:07 AM", H * .062, mid, (W * .465, H * .405, .01), (0, 0, 0), r, "RIGHT"); return r


class Brain:
    def __init__(s, key, col, power, rot=(0, 0, 0), scale=.74):
        s.key, s.col, s.power = key, col, power; s.root = empty(); s.rot = rot; n0 = set(bpy.data.objects); s.o = brain(key, col, power, (0, 0, 0), rot, scale, 0)
        for o in set(bpy.data.objects) - n0: o.parent = s.root
        s.base = V((0, 0, -.27 * scale / .6)); s.lt = [o for o in s.root.children if o.type == "LIGHT"][0]; n = MC["brain_" + key].node_tree.nodes; s.mp = n["pulse"].inputs["Vector"].links[0].from_node; s.pw = n["power"]; s.g = glow("nerve_" + key, tuple(.95 * c + .05 for c in col), 8); s.bead = glow("bead_" + key, tuple(.6 * c + .4 for c in col), 26)

    def at(s, t, p, k=1.0, tilt=(0, 0, 0)):
        s.root.location = p; s.root.rotation_euler = tilt; s.mp.inputs["Location"].default_value = (0, .5 * t, -.9 * t); s.pw.inputs[1].default_value = s.power * .55 * k; s.lt.data.energy = 9 * s.power * k; s.p = V(p)

    def nerves(s, t, n=14, sock=(0, 0, .63), snap=None, grow=1.0, seed=3):   # strands to the socket; snap: when they tear; grow: how far they have reached
        if grow <= 0: return
        r = random.Random(seed); A, B = [], []
        for i in range(n):
            q = i * 2 * pi / n; a = s.p + s.base + V((.13 * math.cos(q), .10 + .16 * math.sin(q), .02)); b = V(sock) + V((.40 * math.cos(q + .25), .40 * math.sin(q + .25), 0)); j = [V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * .035 for _ in range(12)]; sp = r.uniform(.7, 1.6); ph = r.random(); ts = (snap + r.uniform(0, .22)) if snap else 99; thin = max(.45, 1.15 - .35 * (a - b).length)
            def pt(u, amp=1.0): w = math.sin(pi * u); k = u * 11; i0 = min(10, int(k)); return a.lerp(b, u) + V((math.cos(q), math.sin(q), 0)) * .10 * w + (j[i0].lerp(j[i0 + 1], k - i0) + V((wob(t * 3, i + u * 4, .014), wob(t * 3, i + 9 + u * 4, .014), 0))) * w * amp
            def strand(u0, u1, m=14): P_ = [pt(u0 + (u1 - u0) * k / (m - 1)) for k in range(m)]; return P_, [(.016 - .008 * math.sin(pi * (u0 + (u1 - u0) * k / (m - 1)))) * thin for k in range(m)]
            if t < ts:
                e = min(1, grow * r.uniform(1.0, 1.25)) if grow < 1 else 1.0
                if e > .02: A.append(strand(0, e))
                if e >= 1:
                    for h in (0, .5): u = ((t * sp + ph + h) % 1.0); u = 1 - u; B.append(([pt(max(0, u - .035)), pt(u), pt(min(1, u + .035))], [.004, .015 * thin, .004]))
            else:
                k = out(0, .30, t - ts); c = .5 + .16 * math.sin(i * 2.4); u = c * (1 - .78 * k); X, R = strand(0, max(.04, u)); X = [p + V((math.cos(q + t * 9) * .05, math.sin(q + t * 9) * .05, .02)) * (k_ / 13) ** 2 * k * 2.2 for k_, p in enumerate(X)]; R[-1] = .002; A.append((X, R)); u = mix(c, .97, k)
                if k < .97: X, R = strand(u, 1.0); R[0] = .002; A.append((X, R))
                if t - ts < .07: fountain(t, ts, ts + .05, pt(c), (0, 0, .4), 260, tuple(.8 * c_ + .2 for c_ in s.col), 40 + i, 1.0, 1.7, .16, .8, 2)
        splines("nerves", A, s.g); splines("beads", B, s.bead)


def ribbon(lid, fz=.50):   # the cables between the body and its open lid
    if lid < .12: return
    q = Matrix.Rotation(-lid, 4, "X"); e = V((0, 1.0, .93)) + q @ V((0, -.42, -.01)); k = cl(lid / 1.6); up = lambda x, y, z: V((x, mix(.62, y, k), mix(.62, z, k))); tube([(.10, .55, fz + .03), up(.10, .80, .80), up(.10, e.y - .10, e.z - .05), (.10, e.y, e.z)], .02, copper())
    for x, c in ((-.02, (.6, .02, .02)), (.03, (.8, .6, .05)), (.08, (.05, .2, .6))): tube([(x + .16, .55, fz + .03), up(x + .18, .74, .92), up(x + .16, e.y - .16, e.z + .05), (x + .16, e.y, e.z + .02)], .012, P("wire%d" % int(x * 100), c, .4))


def waves(t, times, col, z=1.02, far=1.5, life=1.1, r0=1.02):   # rings of sound running out
    for i, b in enumerate(times):
        a = (t - b) / life
        if 0 < a < 1: r = r0 + far * out(0, 1, a); m = P("wv%d" % i, (0, 0, 0), .5, emit=col, es=1); m2 = bsdf(m).inputs; m2["Emission Strength"].default_value = 3.0 * (1 - a) ** 1.6; m2["Alpha"].default_value = (1 - a) ** .7; lathe([(r, 0), (r + .012, .005), (r + .024, 0)], m, (0, 0, z), seg=180)


def smoke(t, t0, at, seed=0):   # thin smoke cards that always face the camera
    a = t - t0
    if a <= 0: return
    cam = S_().camera
    for i in range(7):
        b = a - i * .16
        if b <= 0: continue
        nm = "smk%d" % i
        if nm not in MC:
            m = P(nm, (.35, .37, .40), 1, spec=0); uv = coords(m, "UV"); n = N(m, "TexNoise", Scale=2.6, Detail=6, Roughness=.6, Distortion=.9); n.noise_dimensions = "4D"; n.name = "n"; L(m, uv, n.inputs["Vector"]); d = N(m, "VectorMath", _operation="DISTANCE"); d.inputs[1].default_value = (.5, .5, 0); L(m, uv, d.inputs[0]); f = rng(m, d.outputs["Value"], .08, .5, 1, 0); k = N(m, "Math", _operation="MULTIPLY"); L(m, f, k.inputs[0]); L(m, rng(m, n.outputs["Fac"], .42, .72, 0, 1), k.inputs[1]); g = N(m, "Math", _operation="MULTIPLY"); g.name = "a"; L(m, k.outputs[0], g.inputs[0]); L(m, g.outputs[0], bsdf(m).inputs["Alpha"])
        m = MC[nm]; m.node_tree.nodes["n"].inputs["W"].default_value = i * 3.1 + b * .55; m.node_tree.nodes["a"].inputs[1].default_value = .62 * cl(b / .25) * cl(1.25 - b / 1.9); s = .22 + .55 * b; o = mesh("smk", [(-s, -s * 1.3, 0), (s, -s * 1.3, 0), (s, s * 1.3, 0), (-s, s * 1.3, 0)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = V(at) + V((.10 * math.sin(i * 2 + b), .02 * i, .25 + .85 * b)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = cam.rotation_quaternion; o.visible_shadow = False


beat = lambda t, ts, w=.16: max([math.exp(-((t - b) / w) ** 2) if t < b else math.exp(-(t - b) / (w * 1.5)) for b in ts] + [0])
B64 = [i * .94 + .35 for i in range(-3, 9)]


# ------------------------------------------------------------------ the shots: set-up returns the function that poses one frame
def s_hook():   # 3:07 AM. The patient is a speaker
    s = Theatre(); Speaker(BLUE, 16); tray((1.05, -1.95, .085), -.35).scale = (.72,) * 3
    def f(t):
        ring("ring", BLUE, 11 + 9 * beat(t, B64)); k = sm(0, 3.0, t); arm(path(t, [(0, (-1.05, -.45, 2.15)), (1.7, (-.95, -.35, 1.80)), (3.1, (-.80, -.3, 1.45))]) + V((wob(t, 7, .012), 0, 0)), (.55, .15, -1), "grip", (-5.0, 2.5, 4.6), mix(1.1, .5, k), .4, reach=1.25); arm(path(t, [(0, (1.05, .1, 2.25)), (1.4, (.86, .18, 1.78)), (3.1, (.62, .0, 1.38))]) + V((0, wob(t, 3, .012), 0)), (-.45, -.1, -1), "scalpel", (5.0, 2.0, 5.0), roll=2.6 + .5 * k, reach=1.3); monitor2((1.52, 3.6, 2.45), (0, -7, 2.5), (2.4, 1.8), t + 1.9, [b + 1.9 for b in [-4 * .94 + .35] + B64], (.15, .75, 1.0), "64", "98%", "ALEXA")
        s.look(t, path(t, [(-1.2, (-.75, -8.0, 2.35)), (3.4, (-.25, -6.1, 2.05))]), path(t, [(-1.2, (.10, 0, 1.98)), (3.4, (.05, 0, 1.70))]), 43, (0, -.9, .8), .8)
    return f


def s_phone():   # and it won't stop phoning home
    s = Theatre(front=60, drip=(2.7, 3.2)); Speaker(BLUE, 16); g = P("sig", (0, 0, 0), .5, emit=BLUE, es=1.0); h = glow("pk", (.22, .55, 1.0), 26)
    def f(t):
        u = t - 3.0; s.key(.32, .5); ring("ring", BLUE, 13 + 7 * abs(math.sin(u * 9))); A, B = [], []
        for i in range(30):
            q = i * 2 * pi / 30 + .1; r = random.Random(i); R0 = .97; tw = .9 * (1 if i % 2 else -1); top = 4.6; e = cl((u - .02 - .25 * r.random()) / .5)
            def pt(w): a = q + tw * w * w; R = R0 * (1 - .74 * sm(0, 1, w)) + .02 * math.sin(9 * w + i); return V((R * math.cos(a), R * math.sin(a) + .3 * w, 1.0 + top * w))
            if e <= 0: continue
            A.append(([pt(e * k / 17) for k in range(18)], [.0042] * 18))
            for m in range(4):
                w = (u * r.uniform(.8, 1.3) + m / 4 + r.random()) % 1
                if w < e: B.append(([pt(max(0, w - q)) for q in (.050, .034, .018, .007, .002, .0)], [.0006, .0030, .0062, .0088, .0066, .0008]))
        splines("thr", A, g, True, 2); splines("pk", B, h, False); monitor2((-1.75, 3.6, 2.55), (0, -7, 2.5), (2.4, 1.8), t + 1.9, [b + 1.9 for b in B64], (.15, .75, 1.0), "64", "98%", "ALEXA"); s.look(t, path(t, [(2.9, (1.7, -5.2, 1.35)), (5.5, (.7, -5.0, 1.05))]), path(t, [(2.9, (0, 0, 1.45)), (5.5, (0, 0, 2.15))]), 36, (0, -.7, 1.1), .8, .03)
    return f


def s_scalpel():   # Scalpel
    s = Theatre(front=130); sp = Speaker(BLUE, 12, .01); l1 = area((0, 0, .80), (0, 0, 2), .8, 0, (.03, .30, 1)); l2 = bpy.data.lights.new("weld", "POINT"); l2.color = (1, .62, .30); l2.shadow_soft_size = .03; lo = add(bpy.data.objects.new("weld", l2)); lo.visible_camera = lo.visible_glossy = False
    l1.data.type = "AREA"
    def f(t):
        u = t - 5.35; s.key(.55); cut = out(.32, 1.25, u); a = mix(-2.35, -1.22, cut); tip = lambda b: V((math.cos(mix(-2.35, -1.22, out(.32, 1.25, b - 5.35))) * 1.02, math.sin(mix(-2.35, -1.22, out(.32, 1.25, b - 5.35))) * 1.02, .945)); p = tip(t); ap = 1 - out(0, .32, u); sp.hinge.rotation_euler = (-mix(.0, .055, cut), 0, 0); l1.data.energy = 60 * cut; ring("ring", BLUE, 12 * (1 if u < .32 else .75 + .35 * abs(math.sin(u * 47) * math.sin(u * 31)))); arm(p + V((-.45, -.35, .55)) * ap + V((wob(t * 9, 1, .003), 0, 0)), (.50, .42, -.62), "scalpel", (-5, -1, 5.5), roll=2.2); fountain(t, 5.67, 6.62, tip, (-.9, -.5, .75), 520, seed=1, spread=.55, speed=3.0, life=.40, w=1.0)
        on = u > .32; l2.energy = (1.6 * (.6 + .4 * math.sin(u * 131)) if on else 0); lo.location = p + V((-.04, -.12, .06)); s.look(t, V((-1.15, -3.9, 2.25)) + V((.35 * u, 0, -.12 * u)), V((mix(-.42, .22, sm(.2, 1.25, u)), -.75, .97)), 72 + 5 * u, p, 1.1, shake=1.5)
    return f


def s_lift():   # Out comes Alexa
    s = Theatre(front=150); sp = Speaker(BLUE, 9, 1.75, cable=False); b = Brain("blue", BLUE, 3.4, (.10, .05, .30), .74); ribbon(1.75)
    def f(t):
        u = t - 6.62; z = path(u, [(-.3, (0, -.04, .98)), (.95, (0, -.04, 1.70)), (1.95, (0, -.04, 2.12))]); s.key(.45); flick = 1 - .55 * cl((u - 1.15) / .3) * (math.sin(u * 60) > .1); b.at(t, z + V((wob(t, 2, .012), 0, 0)), flick * mix(1, .55, sm(1.2, 1.95, u)), (.05 * math.sin(u * 3), .04 * math.sin(u * 2.2), .10 * u)); b.nerves(t, snap=6.62 + 1.12); ring("ring", BLUE, 9 * mix(1, .12, sm(1.1, 1.5, u))); sq = .012 * math.sin(u * 5)
        for x in (-1, 1): arm(z + V((x * (.36 + sq), .02, .02)), (-x * .95, .05, -.35), "grip", (x * 5.2, 2.0, 4.3), 1.0, .2, reach=.95)
        monitor2((1.92, 5.2, 3.2), (0, -7, 2.5), (2.3, 1.7), t, [6.0 + i * .48 for i in range(5)], (.15, .75, 1.0), "121", "41%", "ALEXA"); s.look(t, path(u, [(-.4, (-1.5, -6.0, 2.75)), (2.2, (-.35, -6.1, 3.05))]), path(u, [(-.4, (.02, 0, 1.45)), (2.2, (.0, 0, 1.92))]), 47, z + V((0, -.4, 0)), .6)
    return f


def s_flat():   # No pulse. No cloud. Nobody listening
    s = Theatre(front=150, lamp_at=(.35, 1.5, 6.6)); Speaker((.01, .01, .012), 0, 2.02); a1 = area((-2.5, -1, 4), (0, 0, .8), 1.5, 170, (1, .05, .03)); a2 = area((3.5, -4.0, 3), (0, 0, .5), 2, 22, (.45, .75, 1)); die = 8.62
    def f(t):
        u = t - 8.55; p = .55 + .45 * math.sin(u * 2 * pi / .62) if t > die + .1 else .2; s.key(.05, .05); s.r1.data.energy = 90; s.r2.data.energy = 60; a1.data.energy = 60 + 170 * max(0, p); c = RED if t > die + .1 else (.15, .75, 1.0); monitor2((.12, 2.6, 3.62), (0, -7, 2.6), (3.35, 2.35), t, [7.2, 7.55, 7.9, 8.2, 8.5], c, "0" if t > die + .1 else "31", "0%" if t > die + .1 else "3%", "NO SIGNAL" if t > die + .1 else "ALEXA", 1.15, die); s.look(t, path(u, [(-.2, (-.55, -7.2, 2.35)), (2.2, (.05, -5.55, 2.65))]), path(u, [(-.2, (.06, 0, 2.15)), (2.2, (.10, 0, 2.62))]), 45, (.3, 2.3, 3.4), .9)
    return f


def s_donor():   # the new one, waiting
    s = Theatre((1.0, .45, .18), front=150); c = jar((0, 0, .50)); b = Brain("orange", ORANGE, 2.8, (.05, .02, .45), .72)
    def f(t):
        u = t - 10.72; s.key(.35); b.at(t, c + V((0, 0, .03 * math.sin(u * 3))), .9 + .5 * beat(u, [.12, .30, .62]), (0, 0, .5 * u)); arm(path(u, [(-.1, (-.10, -.05, 3.35)), (.75, (-.02, -.02, 2.72))]), (.05, .05, -1), "grip", (-4.0, 2, 5.6), mix(1.3, .55, sm(.35, .75, u)), .5, reach=1.0); s.look(t, path(u, [(-.2, (1.55, -6.2, 2.0)), (.9, (.85, -4.6, 1.85))]), (0, 0, 1.45), 52, (0, -.6, 1.4), .6)
    return f


def s_in():   # In goes Claude
    s = Theatre((1.0, .50, .22), front=150); Speaker(ORANGE, 11, 1.75, cable=False); b = Brain("orange", ORANGE, 3.0, (.06, -.03, -.28), .72); ribbon(1.75); fl = area((0, -.3, 2.6), (0, 0, .5), .8, 0, (1, .55, .22)); hit = 12.30
    def f(t):
        u = t - 11.42; z = path(t, [(11.2, (0, -.04, 2.25)), (12.05, (0, -.04, 1.40)), (hit, (0, -.04, .98))]); s.key(.45); k = beat(t, [hit], .06); b.at(t, z + V((wob(t, 2, .01), 0, 0)), 1 + 1.5 * k, (.04 * math.sin(u * 3), .04 * math.sin(u * 2.3), -.25 + .25 * u)); g = cl((t - 11.55) / .45); b.nerves(t, grow=g if g < 1 else 1.0); ring("ring", ORANGE, 1.2 + 14 * k + 8 * sm(hit, hit + .25, t)); fl.data.energy = 330 * k; op = out(hit + .02, hit + .35, t)
        for x in (-1, 1): arm(z + V((x * (.35 + .55 * op), .02, .04 + .75 * op)), (-x * .90, .05, -.50), "grip", (x * 5.2, 2.0, 4.3), 1.0 + .3 * op, .2, reach=.95, led=(1, .5, .15))
        fountain(t, hit, hit + .12, (0, 0, .72), (0, 0, 1), 900, (1, .42, .08), 3, .75, 3.6, .5, 1.1); s.look(t, path(u, [(-.2, (1.35, -5.2, 3.35)), (1.6, (.55, -4.4, 3.05))]), path(u, [(-.2, (0, 0, 1.45)), (1.0, (0, 0, 1.0))]), 48, path(u, [(-.2, (0, -.4, 1.9)), (1.0, (0, -.5, 1.0))]), .6, shake=1 + 6 * k)
    return f


def s_wake():   # (one heartbeat) Same ears. New brain
    s = Theatre((1.0, .52, .24), drip=(2.1, 3.2)); Speaker(ORANGE, 18); h = 13.02
    def f(t):
        up = sm(13.60, 13.95, t); s.key(mix(.05, .75, up), mix(.12, 1, up)); p = beat(t, [h, h + .24], .05); ring("ring", ORANGE, .15 + 9 * p * (t < 13.6) + up * (14 + 9 * beat(t, [13.72, 14.95, 15.3], .10))); s.r1.data.energy = mix(60, 260, up) + 260 * p; s.r2.data.energy = mix(40, 170, up); bt = [h] + [13.9 + i * .83 for i in range(4)]; monitor2((-.98, 3.6, 2.75), (0, -7, 2.5), (2.5, 1.85), t, bt, (1, .27, .03), "72" if up > .3 else "--", "98%" if up > .3 else "1%", "CLAUDE" if up > .3 else "...", 2.9); waves(t, [13.70, 13.98, 14.92, 15.16], ORANGE)
        for x, y in ((1, .0),): arm(path(t, [(13.5, (.98, .2, 1.75)), (15.6, (1.10, .4, 2.75))]), (-.45, -.2, -1), "grip", (5.2, 2, 5.0), .5, .4, reach=1.2, led=(1, .5, .15))
        s.look(t, path(t, [(12.7, (.35, -5.2, 1.75)), (13.6, (.40, -5.35, 1.85)), (16.4, (.95, -6.4, 2.45))]), path(t, [(12.7, (0, 0, 1.15)), (13.6, (0, 0, 1.2)), (16.4, (-.05, 0, 1.50))]), 48, (0, -.9, .9), .8)
    return f


def filecard(r, W, H, g, dim, mid, t):
    u = t - 16.95; x0 = -W * .44; text("CASE FILE 001", H * .060, mid, (x0, H * .385, .01), (0, 0, 0), r); text("OPEN SOURCE", H * .060, mid, (W * .44, H * .385, .01), (0, 0, 0), r, "RIGHT"); box((W * .88, .008, .002), dim, (0, H * .335, .006), bev=0, parent=r); nm = "echo-dot-assist"; n = int(cl((t - 18.45) / 1.1) * len(nm)) if t > 18.45 else 0; ks = [("COST", "FREE", 17.72), ("LICENCE", "MIT", 18.10)]
    text(nm[:n] + ("_" if int(t * 5) % 2 or n < len(nm) else ""), H * .118, g, (x0, H * .13, .01), (0, 0, 0), r); text("PROJECT", H * .050, mid, (x0, H * .255, .01), (0, 0, 0), r)
    for i, (a, b, at) in enumerate(ks): x = x0 + i * W * .46; text(a, H * .050, mid, (x, -H * .03, .01), (0, 0, 0), r); text(b if t > at else "", H * .175, g, (x, -H * .20, .01), (0, 0, 0), r)
    text("BY GAMER92000 ON GITHUB", H * .058, mid, (x0, -H * .38, .01), (0, 0, 0), r)


def s_real():   # And this one's real. It's a free project called Echo Dot Assist
    s = Theatre((1.0, .52, .24), lamp_at=(.35, 1.2, 6.8), drip=None, front=130); Speaker(ORANGE, 14); quiet(*s.lamp, s.fr, s.r1, s.r2)
    def f(t):
        s.key(.25, .8); ring("ring", ORANGE, 11 + 6 * beat(t, [16.9, 17.72, 18.9], .12)); k = sm(16.7, 17.6, t); monitor2((0, 2.3, 3.55), (0, -7, 2.7), (3.5, 2.45), t, [], (1, .27, .03), "", "", "", card=filecard); arm(path(t, [(16.0, (1.5, .9, 1.5)), (17.6, (1.35, 1.9, 2.0)), (17.78, (.62, 2.18, 2.98)), (18.3, (1.2, 1.9, 2.35)), (20.3, (1.45, 1.4, 1.9))]), (-.45, .8, .55), "grip", (5.0, -1.0, 3.2), .25, .4, reach=1.1, led=(1, .5, .15)); s.look(t, path(t, [(15.8, (-1.1, -6.6, 2.3)), (20.4, (.15, -5.3, 2.75))]), path(t, [(15.8, (.0, 0, 2.05)), (20.4, (0, 0, 2.62))]), 44, (0, 2.2, 3.4), .9)
    return f


def house(at, sc=1.0):   # a small smart home on the sheet
    r = empty(at); r.scale = (sc,) * 3; r.rotation_euler = (0, 0, -.42); w = shell(); win = glow("win", (1, .50, .16), 0); box((1.0, .8, .62), w, (0, 0, .31), bev=.02, parent=r); mesh("roof", [(-.58, -.48, .60), (.58, -.48, .60), (.58, .48, .60), (-.58, .48, .60), (-.58, 0, 1.02), (.58, 0, 1.02), (-.58, -.48, .66), (.58, -.48, .66)], [(0, 1, 7, 6), (6, 7, 5, 4), (3, 4, 5, 2), (0, 6, 4, 3), (1, 2, 5, 7), (0, 3, 2, 1)], dsteel(), r, smooth=False); box((.10, .10, .34), dsteel(), (.30, .16, .92), bev=.01, parent=r)
    for x, z in ((-.30, .38), (0.30, .38)): box((.24, .02, .24), win, (x, -.405, z), bev=.008, parent=r); box((.012, .03, .24), w, (x, -.41, z), bev=0, parent=r); box((.24, .03, .012), w, (x, -.41, z), bev=0, parent=r)
    box((.16, .02, .36), P("door", (.25, .07, .02), .4), (0, -.405, .18), bev=.006, parent=r); box((.02, .22, .22), win, (-.505, 0, .36), bev=.008, parent=r); box((.02, .22, .22), win, (.505, 0, .36), bev=.008, parent=r); box((1.3, 1.1, .03), dsteel(), (0, 0, .0), bev=.012, parent=r); return r


def s_home():   # It runs through Home Assistant, and it never talks to Amazon again
    s = Theatre((1.0, .52, .24), drip=None); Speaker(ORANGE, 16); house((1.32, -1.18, .10), .80); hl = bpy.data.lights.new("hl", "POINT"); hl.color = (1, .5, .2); hl.shadow_soft_size = .1; h = add(bpy.data.objects.new("hl", hl)); h.location = (1.15, -1.75, .45); h.visible_camera = False; cut = 22.98; cab = P("cloudcable", (.01, .04, .12), .35, coat=.5, emit=BLUE, es=.5)
    def cable(u): a, b = V((-1.02, -.25, .42)), V((-3.4, -1.5, 1.9)); return a.lerp(b, u) + V((0, 0, -.42 * math.sin(pi * u))) + V((-.05, -.35, 0)) * math.sin(pi * u)
    mid = cable(.42)
    def f(t):
        s.key(.55); w = [20.42, 20.70, 21.0]; waves(t, w, ORANGE, .98, 1.6, .9); on = out(20.95, 21.35, t); ring("ring", ORANGE, 12 + 7 * beat(t, w, .1)); em("g_win", 11 * on); hl.energy = 2.6 * on; live = t < cut; fk = 1 if live else 0; bsdf(cab).inputs["Emission Strength"].default_value = .55 * fk
        if live: splines("cc", [([cable(k / 15) for k in range(16)], [.050] * 16)], cab); splines("cp", [([cable(max(0, u - .03)), cable(u), cable(min(1, u + .03))], [.02, .062, .02]) for u in [((t * 1.1 + i / 5) % 1) for i in range(5)]], glow("cpk", (.3, .6, 1), 30), False)
        else:
            d = out(0, .55, t - cut); fall = lambda p, k: p + V((.10 * math.sin(9 * (t - cut)) * k * (1 - d), 0, -.55 * d * k)); splines("cc", [([(lambda q: V((q.x, q.y, max(.13, q.z))))(fall(cable(.40 * k / 9), k / 9)) for k in range(10)], [.050] * 10), ([fall(cable(.44 + .56 * k / 9), 1 - k / 9) + V((-.18 * d * (1 - k / 9), 0, 0)) for k in range(10)], [.050] * 10)], cab)
        cl_ = sm(cut - .16, cut, t); jaw = mix(1.25, .05, cl_) if t < cut + .25 else .3; arm(path(t, [(21.7, mid + V((-.9, -.9, 1.5))), (22.65, mid + V((0, 0, .02))), (cut + .2, mid + V((0, 0, .02))), (24.1, mid + V((-.5, -.5, 1.3)))]), (.35, .30, -1), "grip", (-5.0, -1.2, 5.2), jaw, .95, reach=1.1, led=(1, .5, .15)); fountain(t, cut, cut + .22, mid, (0, -.3, .6), 700, (.30, .60, 1), 5, .9, 2.6, .40, .9)
        s.look(t, path(t, [(20.1, (2.1, -5.9, 2.35)), (21.6, (1.6, -5.9, 2.35)), (22.7, (-1.7, -5.7, 2.25)), (24.2, (-1.95, -5.4, 2.15))]), path(t, [(20.1, (.78, -.4, .95)), (21.5, (.74, -.4, .95)), (22.65, (-1.55, -.5, 1.10)), (24.2, (-1.60, -.5, 1.05))]), 46, path(t, [(21.5, (.8, -1.1, .7)), (22.7, tuple(mid))]), .8)
    return f


def s_old():   # Side effects? Only some old Echos survive
    s = Theatre((.35, .65, 1.0), sheet=False, drip=None, lamp_at=(.2, 1.2, 5.6), front=110); sl = P("slab", (.33, .35, .37), .30, 1); br = N(sl, "TexNoise", Scale=9, Detail=3); L(sl, coords(sl, scale=(22, .35, 1)), br.inputs["Vector"]); L(sl, rng(sl, br.outputs["Fac"], .3, .7, .24, .36), bsdf(sl).inputs["Roughness"]); bump(sl, br.outputs["Fac"], .04, .004); box((2.6, 15, .22), sl, (0, 4.0, -.13), bev=.05); box((2.3, 14.8, .5), dsteel(), (0, 4.0, -.5), bev=.05); n = 6; keep = (1, 3); ks = [.62, 1.0, .55, .80, 1.25, .9]; T0 = [25.20, 25.42, 25.64, 25.86, 26.02, 26.14]; pos = [(-.42 if i % 2 else .42, -2.1 + 1.95 * i, 0) for i in range(n)]
    for i in range(n): sp = Speaker(ORANGE, 10, name="ring%d" % i, inside=False); sp.root.location = pos[i]; sp.root.scale = (.62, .62, .62 * ks[i] * 1.2)
    lt = [bpy.data.lights.new("rl%d" % i, "POINT") for i in range(n)]
    for i, l in enumerate(lt): l.shadow_soft_size = .3; o = add(bpy.data.objects.new("rl%d" % i, l)); o.location = V(pos[i]) + V((0, -.1, .62 * ks[i] * 1.2 + .55)); o.visible_camera = o.visible_glossy = False
    def f(t):
        s.key(.62)
        for i in range(n):
            a = t - T0[i]; nm = "ring%d" % i
            if a < 0: c, p = (.55, .75, 1), 3.0 + 1.0 * math.sin(t * 5 + i)
            elif i in keep: c, p = ORANGE, 16 * out(0, .25, a) + 8 * beat(a, [.05], .1)
            else: c, p = RED, 15 * (a < .42) * (1 if math.sin(a * 75) > -.2 else .15) * (1 - .5 * a) + .02
            ring(nm, c, p); lt[i].color = c; lt[i].energy = p * .55
            if a > 0 and i not in keep: fountain(t, T0[i], T0[i] + .10, V(pos[i]) + V((0, -.5, .62 * ks[i] * 1.2)), (0, -.3, 1), 300, (1, .25, .05), 20 + i, .8, 1.8, .35, .8)
        s.look(t, path(t, [(23.9, (-1.5, -6.6, 2.75)), (27.2, (-.75, -4.9, 2.45))]), path(t, [(23.9, (0, .4, .55)), (27.2, (.05, 1.4, .55))]), 44, path(t, [(23.9, (0, -2.0, .6)), (27.2, (0, .4, .6))]), .9)
    return f


def s_kill():   # One mistake can kill yours for good
    s = Theatre((1.0, .35, .15), front=120, drip=None); sp = Speaker(ORANGE, 14, .03); bad = 27.82; l = bpy.data.lights.new("arc", "POINT"); l.shadow_soft_size = .05; l.color = (1, .55, .25); o = add(bpy.data.objects.new("arc", l)); o.visible_camera = o.visible_glossy = False; pt = V((.42, -.93, .95)); o.location = pt + V((.1, -.25, .15))
    def f(t):
        d = t - bad; dead = sm(.10, .75, d); s.key(mix(.50, .10, dead), mix(1, .30, dead)); fl = (math.sin(t * 83) > .0) if 0 < d < .75 else 1; ring("ring", ORANGE if d < 0 else RED, (14 if d < 0 else 17 * fl * (1 - dead)) + .01); l.energy = (14 * (math.sin(t * 97) > -.2) * (1 - cl(d / .55))) if d > 0 else 0; arm(path(t, [(27.0, pt + V((.55, -.5, .75))), (27.62, pt + V((.05, -.05, .12))), (bad, pt), (bad + .12, pt + V((.25, -.2, .30))), (29.4, pt + V((.75, -.4, 1.2)))]), (-.45, .42, -.75), "scalpel", (4.6, -1.6, 5.0), roll=.8, reach=1.1); fountain(t, bad, bad + .45, pt, (.5, -.7, .8), 620, (1, .34, .06), 7, .65, 3.4, .5, 1.1); smoke(t, bad + .25, pt + V((-.05, .1, 0)))
        monitor2((-1.0, 3.6, 2.62), (0, -7, 2.5), (2.3, 1.7), t, [25.5 + i * .72 for i in range(4)], RED if d > .15 else (1, .27, .03), "0" if d > .15 else "72", "0%" if d > .15 else "98%", "LOST" if d > .15 else "002", 2.0, bad + .1); s.look(t, path(t, [(26.9, (1.05, -4.9, 2.15)), (29.6, (.35, -5.6, 2.3))]), path(t, [(26.9, (.10, -.3, 1.32)), (29.6, (-.05, 0, 1.50))]), 48, pt, .8, shake=1 + 7 * beat(t, [bad], .08))
    return f


def s_pov():   # Would you let it operate?   (what the patient sees)
    room(); s = Theatre.__new__(Theatre); s.e = 5200; L_ = (0, .1, 4.7); lamp(L_, (0, 0, -1), 1.0, energy=130); [box((.16, 7, .05), glow("ceil", (.30, .72, 1), 5), (x, 0, 9.5), bev=0) for x in (-2.6, 2.6)]; s.f0 = 0; s.fr = area((0, -1.5, 1.4), (0, 0, 3), 1.2, 40, (.65, .82, 1.0)); s.r1 = area((-3.5, 0, 1.0), (0, 0, 3.2), 1.6, 130, (.25, .65, 1)); s.r2 = area((3.5, .5, 1.0), (0, 0, 3.2), 1.6, 110, (1, .50, .22)); s.e = 130; s.dust = empty(); c = bpy.data.cameras.new("cam"); c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.dof.use_dof = True; s.cam = add(bpy.data.objects.new("cam", c)); s.cam.rotation_mode = "QUATERNION"; S_().camera = s.cam
    lathe([(1.02, .0), (.96, .02), (.93, .06), (.92, -.9)], P("well", (.004, .005, .006), .7, spec=.08), (0, 0, 1.12), seg=160); lathe([(.945, .030), (.985, .012), (1.0, .02), (.95, .045)], glow("rimr", ORANGE, 9), (0, 0, 1.12), seg=160)
    def f(t):
        u = t - 29.32; s.key(.45, 0); light("lamp").energy = 130; s.fr.data.energy = 26; k = sm(0, 1.9, u); arm(path(u, [(-.2, (-.95, .50, 2.6)), (1.5, (.16, -.10, 1.02)), (1.95, (.03, -.07, .12))]) + V((wob(t, 1, .01), wob(t, 2, .01), 0)), (.80, -.55, -.42), "scalpel", (-4.6, 3.0, 3.6), roll=.35 + .25 * u, reach=1.15, led=(1, .5, .15)); arm(path(u, [(-.2, (.95, -.55, 2.5)), (1.9, (.20, -.52, 1.25))]) + V((wob(t, 4, .01), wob(t, 5, .01), 0)), (-.80, .20, -.45), "grip", (4.6, -1.8, 3.8), mix(.3, 1.3, .5 + .5 * math.sin(u * 7)), .3 + .4 * u, reach=1.2, led=(1, .5, .15))
        s.look(t, (0, -.02, -.35), (0, .02, 4), 25, path(u, [(-.2, (0, 0, 2.5)), (1.5, (.10, -.06, 1.0)), (1.9, (0, 0, .35))]), .55, .10 * u, shake=.8)
    return f


def ctacard(r, W, H, g, dim, mid, t):
    b = 1 + .05 * beat(t, [31.72, 32.55, 33.38, 34.2], .10); text("COMMENT", H * .135, mid, (0, H * .22, .01), (0, 0, 0), r, "CENTER"); n = int(cl((t - 31.60) / .30) * 4 + .001); o = text("ECHO"[:n], H * .47 * b, g, (0, -H * .20, .01), (0, 0, 0), r, "CENTER"); text("FOR THE FREE GUIDE" if t > 32.75 else "", H * .085, mid, (0, -H * .385, .01), (0, 0, 0), r, "CENTER")


def s_cta():   # Comment Echo, and I'll send you the guide
    s = Theatre((1.0, .52, .24), lamp_at=(.35, 1.2, 6.8), drip=(-2.3, 3.2)); Speaker(ORANGE, 16); quiet(*s.lamp, s.fr, s.r1, s.r2); w = [31.70, 32.53, 33.36, 34.19]
    def f(t):
        s.key(.42, 1); ring("ring", ORANGE, 12 + 9 * beat(t, w, .1)); waves(t, w, ORANGE, 1.02, 1.5, 1.0); monitor2((0, 2.4, 3.60), (0, -7, 2.7), (3.4, 2.4), t, [], (1, .27, .03), "", "", "", card=ctacard)
        for x in (-1, 1): arm(path(t, [(31.0, (x * 1.25, -.1, 1.5)), (34.6, (x * 1.45, .1, 2.0))]) + V((0, 0, wob(t, x, .02))), (-x * .55, .1, -1), "grip", (x * 5.0, 1.5, 4.4), .6, .4, reach=1.1, led=(1, .5, .15))
        s.look(t, path(t, [(30.8, (.35, -5.6, 2.35)), (34.6, (-.10, -6.5, 2.45))]), path(t, [(30.8, (0, 0, 2.15)), (34.6, (.0, 0, 2.20))]), 44, (0, 1.2, 2.8), 1.1)
    return f


SHOTS = [(0.0, s_hook), (3.05, s_phone), (5.35, s_scalpel), (6.62, s_lift), (8.55, s_flat), (10.98, s_donor), (11.42, s_in), (12.72, s_wake), (16.10, s_real), (20.15, s_home), (23.95, s_old), (27.02, s_kill), (29.32, s_pov), (31.22, s_cta)]
STARTS = [round(a * FPS) for a, _ in SHOTS]; TOTAL = round(END * FPS)


def main():
    A = sys.argv[sys.argv.index("--") + 1:]; O, W, H, SPP = os.path.abspath(A[0]), *map(int, A[1:4]); os.makedirs(O, exist_ok=True); FR = [i for x in A[4:] for i in (range(int(x.split("-")[0]), int(x.split("-")[1]) + 1) if "-" in x else [int(x)])]; cur, pose, dyn = None, None, []
    for fr in FR:
        p = os.path.join(O, "%04d.png" % fr)
        if os.path.exists(p): continue
        k = max(i for i, a in enumerate(STARTS) if a <= fr); t0 = time.time()
        if k != cur: T.DYN = None; MC.clear(); rnd.seed(7); reset(W, H, SPP); T.S.cycles.seed = 0; pose = SHOTS[k][1](); cur = k; dyn = []
        for o in dyn:
            d = o.data; bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0: getattr(bpy.data, {"Mesh": "meshes", "Curve": "curves", "TextCurve": "curves"}.get(type(d).__name__, "lights")).remove(d)
        T.DYN = dyn = []; pose(fr / FPS); T.S.cycles.seed = fr; T.S.frame_set(fr); T.S.render.filepath = p + ".part.png"; t1 = time.time(); bpy.ops.render.render(write_still=True); os.replace(p + ".part.png", p); print("FRAME %d %s build %.1f render %.1f" % (fr, SHOTS[k][1].__name__, t1 - t0, time.time() - t1), flush=True)


if __name__ == "__main__": main()
