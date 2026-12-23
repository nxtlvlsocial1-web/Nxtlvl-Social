"""Fit a piece's camera and proportions to its product photo by silhouette. python fit.py seconds"""
import sys, os, time, json, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sdf; from skimage import measure; from PIL import Image; from scipy.ndimage import binary_closing, zoom
W, H = 192, 128
im = np.asarray(Image.open(sys.argv[2]).convert("RGB").resize((W * 4, H * 4)), float); sat = im.max(2) - im.min(2)
from scipy.ndimage import binary_opening, label
lum = im.mean(2); lb, _ = label(binary_closing((sat > 38) | (lum < 150), np.ones((5, 5)))); photo = (lb == np.bincount(lb.ravel())[1:].argmax() + 1).astype(float).reshape(H, 4, W, 4).mean((1, 3))
Image.fromarray((photo * 255).astype(np.uint8)).resize((W * 4, H * 4)).save(sys.argv[3] + "_mask.png")
ax, P = sdf.grid((-1.25, -1.6, -2.1), (1.25, 1.6, .6), .075); P = [p.astype(np.float32) for p in P]
K = ["az", "el", "roll", "sc", "cx", "cy", "ys", "bend", "cz", "R", "ht", "ph", "w0", "w1", "gap", "off", "gapr", "tk", "t1"]
lo = np.array([5, 15, -35, 30, 75, 40, .9, .0, -1.15, .75, .28, -25, .4, .15, -12, -.3, -12, .1, .05])
hi = np.array([45, 60, 25, 48, 115, 75, 1.6, .45, -.6, 1.1, .46, 25, .95, .34, 24, .3, 24, .3, .13])


def sil(v, f, q):
    a, e, r = map(math.radians, q[:3]); d = np.array([math.sin(a) * math.cos(e), -math.sin(e), math.cos(a) * math.cos(e)])
    x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
    X, Y = v @ x, v @ y; c, s = math.cos(r), math.sin(r); X, Y = c * X + s * Y, -s * X + c * Y
    px = q[4] + X * q[3]; py = q[5] - Y * q[3]
    t = f; m = np.zeros((H * 2, W * 2), bool)
    for w in ((1, 0, 0), (.33, .33, .34), (.5, .5, 0), (0, .5, .5), (.5, 0, .5)):
        a_ = (px[t] @ np.array(w) * 2).astype(int); b_ = (py[t] @ np.array(w) * 2).astype(int)
        ok = (a_ >= 0) & (a_ < W * 2) & (b_ >= 0) & (b_ < H * 2); m[b_[ok], a_[ok]] = True
    m = binary_closing(m, np.ones((3, 3)))
    return m.reshape(H, 2, W, 2).mean((1, 3))


def cost(q, ret=False):
    m = dict(sdf.MUSE); m.update({k: float(v) for k, v in zip(K[6:], q[6:])})
    try:
        v, f, _, _ = measure.marching_cubes(sdf.sculpt_muse_field(P, m), 0)
    except Exception:
        return 1.
    s = sil(v * .075 + np.array([a[0] for a in ax]), f, q)
    if ret:
        return s
    return 1 - np.minimum(s, photo).sum() / np.maximum(s, photo).sum()


def run(seed):
    """Evolution strategy with a shrinking step."""
    g = np.random.default_rng(seed); T = float(sys.argv[1]); t0 = time.time()
    x0 = np.array([23.4, 38, 3, 35.8, 86.5, 53.8, 1.148, .22, -.841, .973, .40, -11, .6, .197, 14, -.025, 0, .13, .08])
    pop = [x0] + [np.clip(x0 + g.normal(size=len(lo)) * (hi - lo) * .10, lo, hi) for _ in range(13)]; pop = sorted((cost(p), i, p) for i, p in enumerate(pop)); n = 99
    while time.time() - t0 < T:
        a, b, c = (pop[i][2] for i in g.choice(len(pop), 3, replace=False)); i = int(g.integers(len(pop)))
        u = np.where(g.random(len(lo)) < .7, pop[0][2] * .5 + a * .5 + .6 * (b - c), pop[i][2]); u = np.clip(u + g.normal(size=len(lo)) * (hi - lo) * .004, lo, hi)
        n += 1; k = cost(u)
        if k < pop[i][0]:
            pop[i] = (k, n, u); pop.sort(key=lambda z: z[:2])
    return pop[0][0], pop[0][2].tolist(), n


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p:
        R = sorted(p.map(run, range(4)))
    for r in R:
        print("IoU", round(1 - r[0], 4), "evals", r[2], {k: round(v, 3) for k, v in zip(K, r[1])})
    s = cost(np.array(R[0][1]), True); o = np.stack([photo, s, s], 2)
    Image.fromarray((o * 255).astype(np.uint8)).resize((W * 5, H * 5)).save(sys.argv[3] + ".png")
