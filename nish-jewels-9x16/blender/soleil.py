"""The Soleil Radiance Hoop, traced from its product photo. python soleil.py [grid]  -> meshes/soleil_{hoop,sun,stones}.npz
Units: 1 = 150 photo pixels; the middle of the sun is the origin. x right, y up, z towards the viewer."""
import os, sys, numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import sdf; from gem import *
CX, CY, U = 383., 762., 150.
IN = [(343, 663), (430, 664), (493, 727), (490, 807), (430, 864), (340, 864), (277, 801), (279, 716)]
OUTR = [(313, 588), (455, 589), (563, 697), (560, 837), (458, 935), (304, 933), (202, 827), (212, 679)]
SPIKES = [(271, 641), (507, 643), (561, 770), (507, 887), (385, 937), (255, 885), (207, 760)]
unit = lambda p: np.array([(p[0] - CX) / U, (CY - p[1]) / U])  # noqa: E731


def main(h=.0105):
    ax, P = sdf.grid((-1.45, -1.42, -.24), (1.45, 1.42, .30), h); x, y, z = P; r = np.hypot(x, y); d = None
    rng = np.random.default_rng(3); seeds = rng.uniform(-1.4, 1.4, (560, 2)); ham = cKDTree(seeds).query(np.stack([x[:, :, 0].ravel(), y[:, :, 0].ravel()], 1), k=2)[0]; ham = gaussian_filter(1 - np.clip((ham[:, 1] - ham[:, 0]) / .06, 0, 1).reshape(x.shape[:2]), 1.9)[:, :, None]  # hammered dimples
    u = (r - .56) / .155; body = (np.sqrt((np.abs(u) ** 2.4 + np.abs(z / .115) ** 2.4) + 1e-9) ** (1 / 1.2) - 1) * .115; body = body - .020 * ham + .008; d = body
    for p in SPIKES + [(381, 632)]:
        t = unit(p); L = np.hypot(*t); e = t / L; a = x * e[0] + y * e[1]; b = -x * e[1] + y * e[0]; s = np.clip((a - .52) / (L - .52), 0, 1); w = .150 * (1 - s) ** .85 + .020; zz = .125 * (1 - s) ** .7 + .022; q = np.sqrt((b / w) ** 2 + (z / zz) ** 2 + 1e-9); k = np.abs(b) / w; f = (np.maximum(q, .0) + .16 * (1 - k).clip(0) - .16 - 1) * np.minimum(w, zz) * .8; f = np.sqrt(np.maximum(f, 0) ** 2 + np.maximum(a - L, 0) ** 2 + np.maximum(.52 - a, 0) ** 2) + np.minimum(f, 0); d = sdf.smin(d, f - .017 * ham * (1 - .6 * s) + .006, .025)
    bz = []
    for i, o in zip(IN, OUTR):
        A, B = unit(i), unit(o); ab = B - A; t = np.clip(((x - A[0]) * ab[0] + (y - A[1]) * ab[1]) / (ab @ ab), 0, 1); d = sdf.smin(d, np.sqrt((x - A[0] - t * ab[0]) ** 2 + (y - A[1] - t * ab[1]) ** 2 + (z - .01) ** 2) - .040, .015); bz += [(A, .166, .10), (B, .176, .06)]
    for c, R, zt in bz:  # a cup for every stone, with a rounded lip
        q = np.hypot(x - c[0], y - c[1]); cup = np.hypot(np.maximum(q - R + .035, 0), np.maximum(np.abs(z - zt + .07) - .075, 0)) - .035; d = sdf.smin(d, cup, .010); d = np.maximum(d, -np.maximum(q - .118, zt - .035 - z)); d = np.maximum(d, -np.maximum(q - .100, zt - .19 - z))
    d = np.maximum(d, .425 - r); sdf.mesh(d, ax, h, "soleil_sun", soft=.009)
    st = brilliant(.113, table=.55, crown=.30); stones = []
    for c, R, zt in bz:
        a = rng.uniform(0, 6.28); tx, ty = rng.normal(0, .04, 2); stones.append(move(st, (*c, zt - .015), np.array([[1, 0, tx], [0, 1, ty], [-tx, -ty, 1]]) @ np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])))
    save("soleil_stones", join(stones))
    # the hoop stands edge on, its lowest point inside the jump ring
    R0, W, T = 1.20, .185, .135; t = np.linspace(0, 2 * np.pi, 361)[:-1]; a = np.linspace(0, 2 * np.pi, 49)[:-1]; cx = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .95 * W; cr = np.sin(a) * T; c0 = np.array([-.005, 1.02 + R0, 0]); g = 1 - .06 * np.exp(-(((t - 2.05) / .012) ** 2)) - .06 * np.exp(-(((t - 4.3) / .012) ** 2))
    v = np.stack([np.outer(g, cx) + c0[0], c0[1] + (R0 + np.outer(g, cr)) * np.sin(t)[:, None], (R0 + np.outer(g, cr)) * np.cos(t)[:, None]], 2).reshape(-1, 3); f = quads(361, 48, True) % (360 * 48); n = np.stack([np.outer(np.ones(360), np.cos(a) / W), np.outer(np.sin(t), np.sin(a) / T), np.outer(np.cos(t), np.sin(a) / T)], 2).reshape(-1, 3); n /= np.linalg.norm(n, axis=1, keepdims=True); f = f if sdf.wind(v, f, n) else f[:, ::-1]
    t = np.linspace(0, 2 * np.pi, 120, endpoint=False); a = np.linspace(0, 2 * np.pi, 24, endpoint=False); c = np.array([-.013, 1.02, 0]); D = np.stack([np.cos(t), np.sin(t), 0 * t], 1); n2 = (D[:, None] * np.cos(a)[None, :, None] + np.array([0, 0, 1.])[None, None] * np.sin(a)[None, :, None]).reshape(-1, 3); v2 = (c + D[:, None] * .20 + n2.reshape(120, 24, 3) * .038).reshape(-1, 3); f2 = quads(121, 24, True) % (120 * 24); f2 = f2 if sdf.wind(v2, f2, n2) else f2[:, ::-1]
    save("soleil_hoop", (v, f, n)); save("soleil_ring", (v2, f2, n2))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else .0105)
