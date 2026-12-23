"""Duo Dore Ring, from its photo: a wrap band whose two ends open into flat rounded pads that pass each other.
Units: 1 = the ring's outer radius; the ring's centre is the origin, y runs along the finger, z out of the pads.
python duo.py mesh .012 | python duo.py fit out.png seconds az,el ..."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sdf, muse_trace as mt, muse
from scipy.ndimage import map_coordinates, gaussian_filter
smin, smax, curve = sdf.smin, muse.smax, muse.curve
FRONT = [(505,505),(515,465),(545,428),(590,398),(650,372),(730,350),(840,335),(960,327),(1030,332),(1075,355),(1098,392),(1103,420),(1095,455),(1062,490),(985,520),(850,543),(700,560),(600,568),(548,560),(515,540)]
BACK = [(600,280),(612,248),(645,217),(690,199),(740,188),(810,182),(850,190),(875,215),(883,240),(876,270),(845,297),(770,313),(690,320),(640,321),(612,308)]
P0 = dict(az=0., el=36., roll=0., cx=773., cy=560., sc=350., top=.93, R=.80, t1=.085, w1=.17, wf=.30, wb=.22, yf=-.32, yb=.36, y0=0., af=62., ab=58., kb=.16, bev=.036, thk=.20, skirt=.10, dg=.6)
if os.path.exists(os.path.join(sdf.HERE, "duo.json")):
    P0.update(json.load(open(os.path.join(sdf.HERE, "duo.json"))))
cam = lambda m: {k: m[k] for k in ("az", "el", "roll", "sc", "cx", "cy")}  # noqa: E731


def pads(m, step=.02):
    from matplotlib.path import Path
    from scipy.interpolate import splprep, splev
    X, Y = np.meshgrid(np.arange(-1.5, 1.5, step), np.arange(-1.5, 1.5, step), indexing="ij"); out = []
    for tr in (FRONT, BACK):
        p = mt.flat(np.array(tr), cam(m), 0., m["top"]); p = np.vstack([p, p[:1]]); tck, _ = splprep(p.T, s=.0012, per=True); q = np.stack(splev(np.linspace(0, 1, 160), tck), 1); d = np.full(X.shape, 9.)
        for a, b in zip(q[:-1], q[1:]):
            ab = b - a; h = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(X - a[0] - h * ab[0], Y - a[1] - h * ab[1]))
        out.append(np.where(Path(q).contains_points(np.stack([X.ravel(), Y.ravel()], 1)).reshape(X.shape), -d, d))
    return out, step


def field(P, m, pd=None):
    (sf, sb), s = pd or pads(m, .0125); x, y, z = P[0], P[1], P[2]
    g = lambda f: map_coordinates(f, [(x[:, :, 0] + 1.5) / s, (y[:, :, 0] + 1.5) / s], order=1, mode="nearest")[:, :, None].astype(np.float32)  # noqa: E731
    r = np.hypot(x, z) + 1e-6; din = r - m["R"]; a = np.arctan2(x, z) % (2 * np.pi)  # from the pads, clockwise: the front pad joins on the right
    dep = np.clip(m["top"] - z, 0, 2); out = []
    for f, sd in ((sf, 1), (sb, -1)):  # each pad deepens only towards the side where its band joins
        side = g(f) - m["skirt"] * (1 - np.exp(-dep / .10)); p = smax(side, z - m["top"], m["bev"]); out.append(smax(p, m["top"] - m["thk"] - m["dg"] * np.maximum(sd * x - .15, 0) - z, .16))
    A = np.array([0, np.radians(m["af"]), np.radians(m["af"]) + .7, np.pi, 2 * np.pi - np.radians(m["ab"]) - .7, 2 * np.pi - np.radians(m["ab"]), 2 * np.pi])

    def cv(V):
        from scipy.interpolate import PchipInterpolator as PI
        q = np.linspace(0, 2 * np.pi, 500); return np.interp(a, q, gaussian_filter(PI(A, V)(q), 9, mode="nearest")).astype(np.float32)
    w = cv([m["wf"], m["wf"], .35 * m["wf"] + .65 * m["w1"], m["w1"], .35 * m["wb"] + .65 * m["w1"], m["wb"], m["wb"]]); yc = cv([m["yf"], m["yf"], .55 * m["yf"] + .45 * m["y0"], m["y0"], .55 * m["yb"] + .45 * m["y0"], m["yb"], m["yb"]])
    t = cv([.11, .12, m["t1"] + .02, m["t1"], m["t1"] + .02, .12, .11]); n = 2.7
    k = (np.abs((din - t) / t) ** n + np.abs((y - yc) / w) ** n + 1e-9) ** (1 / n); band = (k - 1) * np.minimum(w, t)
    a0, a1 = np.radians(m["af"]) - .12, 2 * np.pi - np.radians(m["ab"]) + .12; band = np.sqrt(np.maximum(band, 0) ** 2 + (np.maximum(np.maximum(a0 - a, a - a1), 0) * r) ** 2) + np.minimum(band, 0)
    # each pad flows only into its own end of the band
    fr = 1 / (1 + np.exp(-(np.pi - a) * 14)); bf, bb = band + 3 * (1 - fr) * (np.abs(a - np.pi) > .3), band + 3 * fr * (np.abs(a - np.pi) > .3)
    solid = np.minimum(np.minimum(smin(out[0], bf, m["kb"]), smin(out[1], bb, m["kb"])), band)
    hh = float(x[1, 0, 0] - x[0, 0, 0]); u = np.clip((dep - .07) / .16, 0, 1); u = u * u * (3 - 2 * u)
    solid = solid * (1 - u) + gaussian_filter(np.clip(solid, -.4, .6), .055 / hh) * u  # polished joins, crisp tops
    return smax(solid, -din, .05).astype(np.float32)


def grid(h):
    return sdf.grid((-1.25, -1.05, -1.2), (1.25, 1.15, 1.15), h)


if __name__ == "__main__":
    if sys.argv[1] == "mesh":
        h = float(sys.argv[2]); ax, P = grid(h); sdf.mesh(field(P, P0), ax, h, "duo_dore", soft=.013)
    else:
        import time; from skimage import measure; from PIL import Image; import fit_sil as fs; from multiprocessing import Pool
        h = .055; ax, P = grid(h); P = [p.astype(np.float32) for p in P]; o = np.array([q[0] for q in ax]); photo = fs.photo_mask(os.path.join(sdf.HERE, "../refs/duo-dore-ring.jpg"))
        K = ["cx", "cy", "sc", "roll", "R", "top", "t1", "w1", "wf", "wb", "yf", "yb", "y0", "af", "ab", "kb", "thk", "skirt", "dg"]
        lo = np.array([740, 480, 300, -8, .68, .8, .05, .11, .15, .12, -.6, .1, -.2, 40, 20, .06, .08, .0, .1]); hi = np.array([810, 640, 390, 8, .90, 1.05, .13, .26, .45, .36, -.1, .6, .2, 85, 80, .32, .35, .18, 1.6])

        def cost(q, m0, ret=False):
            m = {**m0, **dict(zip(K, map(float, q)))}; v, f, _, _ = measure.marching_cubes(field(P, m, pads(m, .05)), 0); sil = fs.sil(v * h + o, f, mt.axes(cam(m)), cam(m))
            return sil if ret else 1 - np.minimum(sil, photo).sum() / np.maximum(sil, photo).sum()

        def run(job):
            az, el, T = job; m0 = {**P0, "az": az, "el": el}; g = np.random.default_rng(3); t0 = time.time(); x0 = np.array([P0[k] for k in K]); pop = [x0] + [np.clip(x0 + g.normal(size=len(lo)) * (hi - lo) * .12, lo, hi) for _ in range(12)]
            pop = sorted((cost(p, m0), i, p) for i, p in enumerate(pop)); n = 99; s0 = pop[0][0]
            while time.time() - t0 < T:
                a, b, c = (pop[i][2] for i in g.choice(len(pop), 3, replace=False)); i = int(g.integers(len(pop))); u = np.where(g.random(len(lo)) < .7, pop[0][2] * .5 + a * .5 + .6 * (b - c), pop[i][2]); u = np.clip(u + g.normal(size=len(lo)) * (hi - lo) * .004, lo, hi); n += 1; k = cost(u, m0)
                if k < pop[i][0]:
                    pop[i] = (k, n, u); pop.sort(key=lambda z: z[:2])
            return round(1 - pop[0][0], 4), az, el, dict(zip(K, pop[0][2].round(4).tolist())), round(1 - s0, 3), n, cost(pop[0][2], m0, True)
        with Pool(4) as p:
            R = sorted(p.map(run, [(*map(float, a.split(",")), float(sys.argv[3])) for a in sys.argv[4:]], chunksize=1), key=lambda r: -r[0])
        for r in R:
            print(*r[:6])
        b = R[0]; json.dump({**P0, **b[3], "az": b[1], "el": b[2]}, open(os.path.join(sdf.HERE, "duo.json"), "w")); Image.fromarray((np.stack([photo, b[6], b[6]], 2) * 255).astype(np.uint8)).resize((960, 640)).save(sys.argv[2])
