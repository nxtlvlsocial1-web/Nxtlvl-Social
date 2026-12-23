"""Liquid Gold, 9 seconds at 30 fps. python film.py outdir w h samples frames...   (frames: 0 45 90, or 0-269:2)"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, "_lib")]
if "--" in sys.argv:  # run by Blender itself: blender -b --python film.py -- outdir ...
    sys.argv = sys.argv[sys.argv.index("--"):]
import numpy as np
import bpy, dunes, sdf; from common import *; from mathutils import Matrix
from scipy.ndimage import map_coordinates, gaussian_filter; from skimage import measure
FPS, DUR = 30, 9.0
CUT = dict(open=(0, 4.2), macro=(4.2, 5.3), duo=(5.3, 6.6), duo_macro=(6.6, 7.6), end=(7.6, 9.0))
HIT, RISE = .50, (.90, 2.55)
ss = lambda x, a=0., b=1.: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))  # noqa: E731
soft = lambda x, a, b: (lambda u: u ** 3 * (u * (6 * u - 15) + 10))(min(1, max(0, (x - a) / (b - a))))  # noqa: E731


def ringfield(piece):
    """The ring's distance field, sharp and melted, on its own grid (made once)."""
    p = os.path.join(sdf.HERE, "meshes", piece + "_field.npz")
    if not os.path.exists(p):
        import muse, duo; M = dict(sculpt_muse=(muse, muse.P0), duo_dore=(duo, duo.P0))[piece]; h = .014; ax, P = M[0].grid(h); d = np.pad(np.clip(M[0].field(P, M[1]), -.6, .6), 24, constant_values=.6)
        d = gaussian_filter(d, .6); np.savez_compressed(p, d=d.astype(np.float16), m=gaussian_filter(d, .13 / h).astype(np.float16), o=np.array([a[0] - 24 * h for a in ax]), h=h)
    z = np.load(p); return z["d"].astype(np.float32), z["m"].astype(np.float32), z["o"], float(z["h"])


def tear(q, z, A=.215, L=.80, m=1.35):
    """Signed distance to a real teardrop: round below, drawn out to a fine tail above, with no seam. z = 0 is the bead's centre."""
    a = np.linspace(0, math.pi, 240); pr, pz = A / .77 * np.sin(a) * np.sin(a / 2) ** m + .004 * np.cos(a / 2), L * (np.cos(a) + 1) / 2 - .215; g = .008
    Gq, Gz = np.meshgrid(np.arange(-.02, .62, g), np.arange(-.62, 1.0, g), indexing="ij"); e = np.full(Gq.shape, 9.)
    for j in range(len(a) - 1):
        ux, uz = pr[j + 1] - pr[j], pz[j + 1] - pz[j]; h = np.clip(((Gq - pr[j]) * ux + (Gz - pz[j]) * uz) / (ux * ux + uz * uz), 0, 1); e = np.minimum(e, np.hypot(Gq - pr[j] - h * ux, Gz - pz[j] - h * uz))
    e = np.where((Gq < np.interp(Gz, pz[::-1], pr[::-1], left=-1, right=-1)), -e, e)
    return map_coordinates(e, [(q + .02) / g, (z + .62) / g], order=1, mode="nearest").astype(np.float32)


def liquid(t, z0, R, T, size, F, h):
    """The puddle, the drop, its splash, and the ring coming up out of it, as one surface."""
    r_, y0 = 1.62, (-2.45 if t > RISE[0] else -1.72); X = np.meshgrid(np.arange(-r_ - .1, r_ + .1, h), np.arange(y0, r_ + .1, h), np.arange(z0 - .10, z0 + 3.1, h), indexing="ij"); X = [x.astype(np.float32) for x in X]
    x, y = X[0][:, :, 0], X[1][:, :, 0]; r = np.hypot(x, y); th = np.arctan2(y, x); k = t - HIT; dry = ss(t, 2.15, 3.5)
    edge = (1.5 + .05 * np.sin(3 * th + 1) + .035 * np.sin(5 * th)) * (1 - dry) + .02; lvl = .075 * np.clip(1 - (r / edge) ** 6, -3, 1) - .06 * dry
    calm = np.clip(1 - (r / edge) ** 4, 0, 1)
    if k > 0:
        front = 1.9 * k; lvl = lvl + calm * .055 * np.sin(17 * (r - front)) * np.exp(-((r - front * .72) / (.24 + .5 * k)) ** 2) * math.exp(-1.6 * k)  # ripples
        lvl = lvl + .30 * math.sin(min(1, k / .22) * math.pi) * np.exp(-((r - .16 - 1.5 * k) / .085) ** 2) * (1 + .22 * np.cos(9 * th))                # the crown
        u = (k - .16) / .52
        if 0 < u < 1:
            lvl = lvl + 1.05 * math.sin(u * math.pi) * np.exp(-(r / (.13 + .10 * (1 - u))) ** 2)                                                       # the rebound
    if 0 < dry < 1:
        lvl = lvl + calm * .008 * np.sin(12 * r - 9 * t)
    d = (X[2] - z0 - lvl[:, :, None]) * .75; d = np.maximum(d, (z0 - .08) - X[2])
    if k < .16:  # the falling drop, its tail still sinking in while the splash rises
        zc = z0 + .15 + (4.5 * -k * (.28 - k) if k < 0 else -1.26 * k - 38 * k * k); d = sdf.smin(d, tear(np.hypot(X[0], X[1]), X[2] - zc), .06)
    up = soft(t, *RISE)
    if up > 0:
        D, Mt, o, hs = F; sink = (1 - up) * 2.75; Ri = np.array(R).T; Q = [X[0] - T.x, X[1] - T.y, X[2] - T.z + sink]
        L = [(sum(Ri[i, j] * Q[j] for j in range(3)) / size - o[i]) / hs for i in range(3)]; melt = 1 - ss(t, 1.7, 3.0)
        g = map_coordinates(D * (1 - melt) + (Mt - .035) * melt, L, order=1, cval=.6) * size; d = sdf.smin(d, g, .015 + .22 * (1 - ss(t, 2.0, 3.2)))
    d = gaussian_filter(d, .8); v, f, _, _ = measure.marching_cubes(d, 0); n = np.stack([map_coordinates(c, v.T, order=1) for c in np.gradient(d)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    f = f if sdf.wind(v, f, n) else f[:, ::-1]; return v * h + np.array([-r_ - .1, y0, z0 - .10]), f, n


def put(o, v, f, n, mat):
    me = bpy.data.meshes.new("liq"); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(n.tolist()); me.materials.append(mat)
    if o is None:
        o = bpy.data.objects.new("liq", me); bpy.context.collection.objects.link(o); return o
    old = o.data; o.data = me; bpy.data.meshes.remove(old); return o


def frames(a):
    for x in a:
        if "-" in x:
            r, _, st = x.partition(":"); b, e = map(int, r.split("-")); yield from range(b, e + 1, int(st or 1))
        else:
            yield int(x)


def aim(C, loc, to, lens, focus, f):
    loc, to = Vector(loc), Vector(to); C.location = loc; C.rotation_euler = (to - loc).to_track_quat("-Z", "Y").to_euler(); C.data.lens = lens; C.data.dof.use_dof = True; C.data.dof.focus_distance = (Vector(focus) - loc).length; C.data.dof.aperture_fstop = f


shot_of = dict(open="hero", macro="macro", duo="duo", duo_macro="duo_macro").get


def main():
    out, w, h, n = sys.argv[1], *map(int, sys.argv[2:5]); os.makedirs(out, exist_ok=True); z0, sweep = dunes.world(w, h, n); s = bpy.context.scene; s.render.use_persistent_data = True; s.render.use_motion_blur = False
    G = gold(.055); C = cam((0, -9, 2), (0, 0, 1), 74); st = {k: dunes.stand(k, z0) for k in ("hero", "macro", "duo", "duo_macro")}; F = ringfield("sculpt_muse"); liq = None; rings = {}
    hm = .030 if h < 900 else .0145
    for p in ("sculpt_muse", "duo_dore"):
        rings[p] = load(p, G); rings[p].hide_render = True
    mix = lambda a, b, u: Vector(a).lerp(Vector(b), u)  # noqa: E731
    for i in frames(sys.argv[5:]):
        dst = os.path.join(out, f"{i:04d}.png")
        if os.path.exists(dst) and os.path.getsize(dst) > 20000:
            continue  # already rendered, so a stopped run carries on
        t = i / FPS; name = next(k for k, (a, b) in CUT.items() if a <= t < b); a, b = CUT[name]; p = (t - a) / (b - a); fy = 0; z = lambda v: (v[0], v[1] + fy, v[2] + z0)  # noqa: E731
        for r in rings.values():
            r.hide_render = True
        wet = name in ("open", "end") and not (name == "open" and t > 3.75)
        if shot_of(name):
            fy = .85 * st[shot_of(name)][1].y * (soft(t, .7, 3.3) if name == "open" else 1)  # frame the ring where it stands
        if wet:
            tl = t if name == "open" else -10; R, T, size = st["hero"]
            if name == "end":
                tl = t - DUR  # the next drop is already on its way, so the loop closes
            liq = put(liq, *liquid(max(tl, -.9), z0, R, T, size, F, hm), G)
        if liq:
            liq.hide_render = not wet
        shot = shot_of(name)
        if shot and not wet:
            R, T, size = st[shot]; o = rings[dunes.V[shot][0][0]]; o.hide_render = False; o.matrix_world = Matrix.Translation(T) @ R.to_4x4() @ Matrix.Scale(size, 4)
        if name == "open":
            u = soft(t, .7, 3.3); aim(C, z(mix((.5, -7.4, 1.9), (0, -11.5, 2.7), u) + Vector((.5 * (t - 3) * ss(t, 2.4, 4.2), .25 * ss(t, 3, 4.2), 0))), z(mix((0, 0, .75), (0, 0, 1.3), u)), 74, z(mix((0, -.1, .4), (0, -.35, 1), u)), 2.8); sweep(-.55 + .22 * t)
        elif name == "macro":
            aim(C, z(mix((-2.1, -4.7, 1.75), (-1.2, -4.75, 2.05), p)), z(mix((-.05, 0, 1.0), (.0, 0, 1.12), p)), 80, z((.25, -.45, 1.2)), 2.4); sweep(-.5 + 1.15 * p)
        elif name == "duo":
            aim(C, z(mix((1.5, -11.7, 2.7), (-.1, -11.1, 3.0), ss(p) * .5 + p * .5)), z((0, 0, 1.2)), 74, z((0, -.4, 1.2)), 2.8); sweep(-.6 + .75 * p)
        elif name == "duo_macro":
            aim(C, z(mix((1.9, -5.2, 2.35), (1.0, -5.1, 2.8), p)), z(mix((.10, 0, 1.4), (-.05, 0, 1.5), p)), 80, z((.1, -.45, 1.6)), 2.4); sweep(.55 - 1.15 * p)
        else:
            aim(C, z(mix((.5, -7.9, 2.0), (.5, -7.4, 1.9), ss(p))), z((0, 0, .75)), 74, z((0, -.1, .4)), 2.8); sweep(.25 - .80 * soft(p, 0, 1))
        s.render.filepath = dst + ".part.png"; bpy.ops.render.render(write_still=True); os.replace(dst + ".part.png", dst); print("FRAME", i, flush=True)


main()
