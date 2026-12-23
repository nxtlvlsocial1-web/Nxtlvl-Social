"""Sculpt Muse Ring, rebuilt from the edges traced on its photo (muse_trace.py): two inflated teardrops on an oval
signet, the S-shaped opening between them, and an open band. python muse.py mesh .012 | python muse.py fit out.png"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sdf, muse_trace as mt
from scipy.interpolate import splprep, splev
from scipy.ndimage import map_coordinates, gaussian_filter
smin = sdf.smin
smax = lambda a, b, k: -smin(-a, -b, k)  # noqa: E731
P0 = dict(tb=.24, sh=2., wa=70., wm=.42, H=.25, m=.045, zc=-.03, taper=.25, bulge=.11, cz=-.93, rx=.98, rz=.82, t0=.13, t1=.07, w0=.62, w1=.165, gl=9., gr=9., kb=.2, az=20., el=41., roll=-.8, ke=.09, yb=.0)
if os.path.exists(os.path.join(sdf.HERE, "muse.json")):
    P0.update(json.load(open(os.path.join(sdf.HERE, "muse.json"))))


def cam(m):
    return dict(mt.CAM, az=m["az"], el=m["el"], roll=m["roll"])


def flat2d(step=.0125, C=None):
    """The teardrop's puffed height, and signed distances to the teardrops, the opening and the whole oval."""
    from scipy.optimize import minimize
    C = C or cam(P0); nb, na = 23, 19
    f = lambda q: mt.gap(mt.closed(mt.flat(mt.A, C, q[0]), 120), 2 * np.array(q[1:]) - mt.closed(mt.flat(mt.B, C, q[0]), 120))  # noqa: E731
    r = minimize(f, [0, 0, 0], method="Nelder-Mead", options=dict(maxiter=90)).x; c = np.array(r[1:])
    fb, fa = mt.flat(mt.B, C, r[0]) - c, -(mt.flat(mt.A, C, r[0]) - c)

    def run(p, n):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; tck, _ = splprep(p.T, u=s / s[-1], s=.0009, k=3); return np.stack(splev(np.linspace(0, 1, n), tck), 1)
    inner = (run(fb[:nb], 200) + run(fa[:na], 200)) / 2
    outer = (run(np.vstack([fb[nb - 1:], fb[:1]]), 200) + run(np.vstack([fa[na - 1:], fa[:1]]), 200)) / 2
    outer[0], outer[-1] = inner[-1], inner[0]
    T = np.vstack([inner, outer[1:-1]]); hole = np.vstack([inner, -inner]); oval = np.vstack([outer, -outer])
    X, Y = np.meshgrid(np.arange(-1.7, 1.7, step), np.arange(-1.7, 1.7, step), indexing="ij")

    def sd(poly):
        from matplotlib.path import Path
        d = np.full(X.shape, 9.); q = np.vstack([poly, poly[:1]])
        for a, b in zip(q[:-1], q[1:]):
            ab = b - a; l2 = ab @ ab
            if l2 < 1e-14:
                continue
            h = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / l2, 0, 1); d = np.minimum(d, np.hypot(X - a[0] - h * ab[0], Y - a[1] - h * ab[1]))
        ins = Path(q).contains_points(np.stack([X.ravel(), Y.ravel()], 1)).reshape(X.shape); return np.where(ins, -d, d)
    st, sh = sd(T), sd(hole)
    from scipy.spatial import ConvexHull
    ho = oval[ConvexHull(oval).vertices]; so = gaussian_filter(sd(ho), 2)
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    I = st < 0; idx = -np.ones(X.shape, int); idx[I] = np.arange(I.sum()); i, j = np.nonzero(I); n = len(i); R, C, V = [np.arange(n)], [np.arange(n)], [np.full(n, 4.)]
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        k = idx[i + di, j + dj]; ok = k >= 0; R.append(np.arange(n)[ok]); C.append(k[ok]); V.append(np.full(ok.sum(), -1.))
    u = np.zeros(X.shape); u[I] = sl.spsolve(sp.csr_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), shape=(n, n)), np.full(n, step ** 2))
    return dict(c=c, step=step, st=st, sh=sh, so=so, u=u / u.max())


F2 = None


def field(P, m):
    global F2
    if F2 is None:
        F2 = flat2d(C=cam(m))
    x, y = P[0][:, :, 0], P[1][:, :, 0]; z = P[2]; s = F2["step"]
    g = lambda f, sg=1: map_coordinates(f, [(sg * x + 1.7) / s, (sg * y + 1.7) / s], order=1, mode="nearest")[:, :, None].astype(np.float32)  # noqa: E731
    # height of the two teardrops over the face; just outside them it falls away
    h = F2["u"] ** .53 * m["H"]; h = gaussian_filter(np.where(F2["st"] < 0, h, -2.2 * F2["st"]), 1.3)
    gx, gy = np.gradient(h, s); hh, nn = g(h), g(1 / np.sqrt(1 + gx ** 2 + gy ** 2)); h2, n2 = g(h, -1), g(1 / np.sqrt(1 + gx ** 2 + gy ** 2), -1)
    dome = np.minimum((z - hh) * nn, (z - h2) * n2); dep = np.clip(-z, 0, 1)
    cup = smax(g(F2["so"]) - m["m"] - m["taper"] * dep + m["sh"] * dep ** 2, z - m["zc"], m["ke"])
    cup = smax(cup, -z - .55, .15)
    # finger opening: an ellipse in the xz plane
    ex, ez = P[0] / m["rx"], (z - m["cz"]) / m["rz"]; q = np.sqrt(ex ** 2 + ez ** 2) + 1e-6
    din = (q - 1) * q / np.sqrt((ex / m["rx"]) ** 2 + (ez / m["rz"]) ** 2 + 1e-9)
    sft = np.radians((m["gl"] - m["gr"]) / 2); a = np.arctan2(ex, ez) - sft; a = (a + np.pi) % (2 * np.pi) - np.pi  # the gap sits a little off the middle
    A = np.radians([0, 42, m["wa"], m["wa"] + 32, 150, 180]); b = None
    ab = np.abs(a); aa = np.clip(np.abs(a + sft * np.exp(-(ab / 2.4) ** 6)), 0, np.pi); w = curve(aa, A, [m["w0"] * 1.12, m["w0"], m["wm"], 1.25 * m["w1"], m["w1"], m["w1"]]); t = curve(aa, A, [.6 * m["tb"], m["tb"], m["t0"], .45 * m["t0"] + .55 * m["t1"], m["t1"], m["t1"]])
    w, t = (map_smooth(v) for v in (w, t)); end = np.pi - np.radians((m["gl"] + m["gr"]) / 2); tip = .24
    e = np.sqrt(np.clip(1 - np.clip((ab - (end - tip)) / tip, 0, 1) ** 2, .0025, 1)); w, tt = w * e, t * e ** .6
    n = 2.6; k = (np.abs((din - t) / tt) ** n + np.abs((P[1] - m["yb"] * np.tanh(3 * a)) / w) ** n + 1e-9) ** (1 / n); band = (k - 1) * np.minimum(w, tt)
    band = np.sqrt(np.maximum(band, 0) ** 2 + np.maximum(ab - end, 0) ** 2) + np.minimum(band, 0)
    body = smin(cup, band, m["kb"]); hh_ = float(P[0][1, 0, 0] - P[0][0, 0, 0])
    soft = np.exp(-(ab / 1.75) ** 8); body = body * (1 - soft) + gaussian_filter(np.clip(body, -.5, .8), .125 / hh_) * soft  # polished: the face flows into the band
    solid = smin(body, smax(dome, -z - .25, .02), .03)
    solid = smax(solid, -din, .04 + .13 * np.exp(-(ab / 1.3) ** 6))  # the finger opening
    # the opening between the teardrops, its walls swelling out below the rim
    hole = g(F2["sh"]) + m["bulge"] * (1 - np.exp(-dep / .10)); hole = smax(hole, m["cz"] + .25 - z, .05); return smax(solid, -hole, .02).astype(np.float32)


def curve(a, A, V):
    from scipy.interpolate import PchipInterpolator as PI
    q = np.linspace(0, np.pi, 400); return np.interp(a, q, gaussian_filter(PI(A, V)(q), 10, mode="nearest"))


def map_smooth(v):
    return v.astype(np.float32)


def grid(h):
    return sdf.grid((-1.45, -1.5, -2.25), (1.45, 1.5, .4), h)


if __name__ == "__main__":
    if sys.argv[1] == "mesh":
        h = float(sys.argv[2]); ax, P = grid(h); sdf.mesh(field(P, P0), ax, h, "sculpt_muse", soft=.013)
    else:
        import math, time; from skimage import measure; from PIL import Image; import fit_sil as fs
        h = .06; ax, P = grid(h); P = [p.astype(np.float32) for p in P]; photo = fs.photo_mask(os.path.join(sdf.HERE, "../refs/sculpt-muse-ring.jpg")); o = np.array([a[0] for a in ax])
        K = ["m", "taper", "cz", "rx", "rz", "t0", "t1", "w0", "w1", "gl", "gr", "kb", "yb", "bulge", "sh", "wa", "wm", "tb"]
        lo = np.array([.0, .0, -1.25, .75, .5, .08, .05, .15, .10, -14, -14, .34, -.15, .05, .0, 50, .15, .14]); hi = np.array([.12, .6, -.75, 1.15, .95, .24, .13, .95, .32, 50, 50, .7, .15, .2, 7., 92, .62, .32])

        def cost(q, ret=False):
            m = dict(P0); m.update(zip(K, map(float, q))); v, f, _, _ = measure.marching_cubes(field(P, m), 0); C = cam(m); X = mt.axes(C)
            sil = fs.sil(v * h + o + np.r_[F2["c"], 0], f, X, C); return sil if ret else 1 - np.minimum(sil, photo).sum() / np.maximum(sil, photo).sum()

        def run(job):
            global F2
            az, el, T = job; P0.update(az=az, el=el); F2 = flat2d(.025, cam(P0)); g = np.random.default_rng(1); t0 = time.time(); x0 = np.array([P0[k] for k in K]); pop = [x0] + [np.clip(x0 + g.normal(size=len(lo)) * (hi - lo) * .10, lo, hi) for _ in range(11)]
            pop = sorted((cost(p), i, p) for i, p in enumerate(pop)); n = 99; s0 = pop[0][0]
            while time.time() - t0 < T:
                a, b, c = (pop[i][2] for i in g.choice(len(pop), 3, replace=False)); i = int(g.integers(len(pop))); u = np.where(g.random(len(lo)) < .7, pop[0][2] * .5 + a * .5 + .6 * (b - c), pop[i][2]); u = np.clip(u + g.normal(size=len(lo)) * (hi - lo) * .004, lo, hi); n += 1; k = cost(u)
                if k < pop[i][0]:
                    pop[i] = (k, n, u); pop.sort(key=lambda z: z[:2])
            return round(1 - pop[0][0], 4), az, el, {**dict(zip(K, pop[0][2].round(4).tolist())), "c": F2["c"].tolist()}, n, cost(pop[0][2], True)
        # python muse.py fit out.png seconds az,el az,el ...
        from multiprocessing import Pool
        with Pool(4) as p:
            R = sorted(p.map(run, [(*map(float, a.split(",")), float(sys.argv[3])) for a in sys.argv[4:]], chunksize=1), key=lambda r: -r[0])
        for r in R:
            print(*r[:5])
        b = R[0]; json.dump({**P0, **b[3], "az": b[1], "el": b[2]}, open(os.path.join(sdf.HERE, "muse.json"), "w")); Image.fromarray((np.stack([photo, b[5], b[5]], 2) * 255).astype(np.uint8)).resize((960, 640)).save(sys.argv[2])
