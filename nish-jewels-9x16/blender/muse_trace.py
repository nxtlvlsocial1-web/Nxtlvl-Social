"""The Sculpt Muse Ring's teardrops, traced on the product photo (pixels) and laid flat on the ring's face.
The ring is the same after half a turn, so the two traces check each other and are averaged."""
import math, numpy as np
B = [(850,222),(815,228),(790,240),(770,258),(755,285),(750,320),(755,350),(770,380),(790,405),(808,430),(820,460),(826,490),(826,515),(820,545),(805,578),(780,610),(750,633),(715,648),(675,652),(640,645),(600,633),(575,622),(555,618),
     (580,640),(610,658),(650,668),(690,671),(730,665),(770,648),(800,630),(830,602),(855,568),(880,528),(903,485),(921,440),(931,395),(934,350),(927,305),(912,270),(885,235)]
A = [(575,600),(600,592),(622,575),(635,550),(639,510),(632,480),(620,455),(600,430),(572,400),(557,370),(550,340),(555,305),(575,270),(610,235),(650,210),(700,197),(750,196),(800,206),(842,219),
     (810,202),(770,185),(720,181),(660,190),(615,207),(570,232),(535,265),(505,305),(480,350),(462,390),(450,430),(446,470),(452,510),(475,550),(510,580),(550,597)]
CAM = dict(az=24.35, el=40.95, roll=-.8, sc=286.4, cx=692., cy=427.2)


def axes(c):
    a, e, r = (math.radians(c[k]) for k in ("az", "el", "roll")); d = np.array([math.sin(a) * math.cos(e), -math.sin(e), math.cos(a) * math.cos(e)])
    x = np.cross([0, 1, 0], d); x /= np.linalg.norm(x); y = np.cross(d, x)
    return x * math.cos(r) + y * math.sin(r), y * math.cos(r) - x * math.sin(r), d


def flat(px, c, bend, z0=0.):
    """Photo pixels to (x, y) on the face z = z0 - bend x^2."""
    x, y, _ = axes(c); px = np.asarray(px, float); u, v = (px[:, 0] - c["cx"]) / c["sc"], (c["cy"] - px[:, 1]) / c["sc"]
    M = np.linalg.inv(np.array([x[:2], y[:2]])); X = np.zeros(len(u))
    for _ in range(40):
        z = z0 - bend * X ** 2; q = M @ np.stack([u - z * x[2], v - z * y[2]]); X = .5 * X + .5 * q[0]
    return q.T


def closed(p, n=400):
    p = np.vstack([p, p[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)


def gap(a, b):
    d = np.hypot(a[:, None, 0] - b[None, :, 0], a[:, None, 1] - b[None, :, 1]); return (d.min(0).mean() + d.min(1).mean()) / 2


if __name__ == "__main__":
    import sys, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from scipy.optimize import minimize

    def f(q):
        a, b = closed(flat(A, CAM, q[0]), 200), closed(flat(B, CAM, q[0]), 200); return gap(a, 2 * np.array(q[1:]) - b)
    r = min((minimize(f, [b0, 0, 0], method="Nelder-Mead", options=dict(maxiter=300)) for b0 in (0, .15, .3)), key=lambda r: r.fun); print("bend, centre", r.x, "mean gap", r.fun)
    a, b = closed(flat(A, CAM, r.x[0])) - r.x[1:], closed(flat(B, CAM, r.x[0])) - r.x[1:]
    print("extent B", b.min(0), b.max(0), "A", a.min(0), a.max(0)); plt.figure(figsize=(6, 7)); plt.plot(*a.T, "r"); plt.plot(*b.T, "b"); plt.plot(*(-b).T, "c--"); plt.plot(*(-a).T, "m--"); plt.axis("equal"); plt.grid(); plt.savefig(sys.argv[1])
